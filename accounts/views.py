from gc import enable

from django.shortcuts import get_object_or_404
from rest_framework import generics , status , permissions
from rest_framework.response import Response
from rest_framework.views import APIView


from .models import User, Profile
from .serializers import (
    RegisterSerializer, LoginSerializer , ResetPasswordSerializer,ChangePasswordSerializer,
    VerifyOTPSerializer ,ProfileSerializer , TwoFactorSerializer
)


from .authentication.jwt import get_token_for_user
from .authentication.otp import send_otp_via_email
from .authentication.email_verification import send_verification_email
from .authentication.redis_helper import clear_otp
from .authentication.jwt_utils import get_jti_from_token
from .authentication.redis_helper import blacklist_jti,get_resend_count,can_resend_verification



class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        user.is_verified = False
        user.save()
        send_verification_email(user)

class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        if not user.is_verified:
            return Response({"error": "Email is not verified. Please verify your email."}, status=403)
        if user.two_factor_enabled:
            send_otp_via_email(user , purpose='2FA')
            return Response({"detail": "OTP sent to email for 2FA verification."}, status=200)

        token = get_token_for_user(user)
        return Response(token, status=200)

class VerifyOTPLoginView(generics.GenericAPIView):
    serializer_class = VerifyOTPSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email']

        user = get_object_or_404(User, email=email)
        clear_otp(user)
        tokens = get_token_for_user(user)
        return Response(tokens, status=200)

class ForgotPasswordView(APIView):
    def post(self, request):
        email = request.data.get('email')
        user = User.objects.filter(email=email).first()

        if not user:
            return Response({"error": "User not found"}, status=404)
        resp = send_otp_via_email(user , purpose='password reset')

        if not resp.get('ok'):
            if resp.get('reason') == 'rate_limit' :
                return Response({"error": "Rate limit reached"}, status=429)
            return Response({"error": "Failed to send OTP."}, status=500)
        return Response({"message": "OTP sent to your email."}, status=200)

class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "OTP sent to your email."}, status=200)


class VerifyEmailView(APIView):
    def get(self, request):
        token = request.query_params.get('token')
        if not token:
            return Response({"error": "Token not found"}, status=404)

        from .authentication.redis_helper import get_email_by_token , clear_email_verification_token
        email = get_email_by_token(token)
        if not email:
            return Response({"error": "Invalid token"}, status=404)
        user = get_object_or_404(User, email=email)
        user.is_verified = True
        user.save()
        clear_email_verification_token(token)

        return Response({"message": "OTP sent to your email."}, status=200)


class ResendVerificationView(APIView):
    def post(self, request):
        email = request.data.get('email')
        user = User.objects.filter(email=email).first()

        if not user:
            return Response({"error": "User not found"}, status=404)

        if user.is_verified:
            return Response({"message": "Email aleady verifid"}, status=400)

        if not can_resend_verification(user):
            return Response({"error": " too many attempts"}, status=429)

        resp = send_verification_email(user)

        if not resp.get('ok'):
            return Response({"error": "Failed to send Verification email."}, status=500)


        return Response({"message": "OTP sent to your email."}, status=200)


class LogoutView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        token_str = request.data.get('refresh')

        if not token_str:
            return Response({"error": "Token not found"}, status=404)

        try :
            jti , exp = get_jti_from_token(token_str)
        except Exception :
            return Response({"error": "Invalid token"}, status=404)
        if not jti:
            return Response({"error": "Invalid token"}, status=404)

        blacklist_jti(jti , exp_timestamp=exp)

        return Response({"message": "LogOut Successfully"}, status=200)


class ProfileView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ProfileSerializer

    def get_object(self):
        return self.request.user.profile


class ChangePasswordView(generics.GenericAPIView):
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Password changed successfully."}, status=200)


class TwoFactorToggleView(generics.GenericAPIView):
    serializer_class = TwoFactorSerializer
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        enable = serializer.validated_data["enable"]
        user = request.user
        user.two_factor_enabled = enable
        user.save()
        state = "enabled" if enable else "disabled"
        return Response({"message": f"Two-factor auth {state}."}, status=200)













