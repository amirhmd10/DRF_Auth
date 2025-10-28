from django.shortcuts import get_object_or_404
from rest_framework import generics , status , permissions
from rest_framework.response import Response
from rest_framework.views import APIView


from .models import User, Profile
from .serializers import (
    RegisterSerializer, LoginSerializer ,TwoFactorSerializer,ResetPasswordSerializer,ChangePasswordSerializer,
    VerifyOTPSerializer ,ProfileSerializer
)
from .authentication.jwt import get_token_for_user
from .authentication.otp import send_otp_via_email
from .authentication.email_verification import send_verification_email
from .authentication.redis_helper import clear_otp
from .authentication.jwt_utils import get_jti_from_token
from .authentication.redis_helper import blacklist_jti,get_resend_count,can_resend_verification





