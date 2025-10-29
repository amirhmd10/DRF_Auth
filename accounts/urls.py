from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("verify-email/", views.VerifyEmailView.as_view(), name="verify-email"),
    path("resend-verification/", views.ResendVerificationView.as_view(), name="resend-verification"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("verify-otp-login/", views.VerifyOTPLoginView.as_view(), name="verify-otp-login"),
    path("forgot-password/", views.ForgotPasswordView.as_view(), name="forgot-password"),
    path("reset-password/", views.ResetPasswordView.as_view(), name="reset-password"),
    path("logout/", views.LogoutView.as_view(), name="logout"),

    # profile
    path("profile/", views.ProfileView.as_view(), name="user-profile"),
    path("change-password/", views.ChangePasswordView.as_view(), name="change-password"),
    path("toggle-2fa/", views.TwoFactorToggleView.as_view(), name="toggle-2fa"),
]
