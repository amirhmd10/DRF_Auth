import random
from django.core.mail import EmailMessage
from .redis_helper import can_send_otp, set_otp, clear_otp


def generate_otp():
    return f"{random.randint(0, 999999):06d}"

def send_otp_via_email(user, purpose="login"):
    if not can_send_otp(user.email):
        return {"ok": False, "reason": "rate_limit"}
    otp = generate_otp()
    set_otp(user.email, otp)
    subject = f"کد تأیید ({purpose})"
    body = f"کد شما: {otp}\nاین کد {purpose} به مدت ۵ دقیقه معتبر است."
    email = EmailMessage(subject, body, to=[user.email])
    try:
        email.send(fail_silently=False)
    except Exception as e:
        clear_otp(user.email)
        return {"ok": False, "reason": "send_fail", "error": str(e)}
    return {"ok": True}
