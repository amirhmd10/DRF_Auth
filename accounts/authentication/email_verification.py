import uuid
from django.core.mail import EmailMessage
from django.conf import settings
from .redis_helper import store_email_verification_token, can_resend_verification, EMAIL_VERIF_TTL

def generate_verification_token():
    return uuid.uuid4().hex

def send_verification_email(user):
    if not can_resend_verification(user.email):
        return {"ok": False , 'reason':'resend_rate_limit'}
    token = generate_verification_token()
    store_email_verification_token (token, user.email , ttl=EMAIL_VERIF_TTL)
    verify_link = f'{settings.SITE_URL}/api/account/verify_email?token={token}'
    subject = 'Verify your email address'
    body = f'Verify your email address: {verify_link}'
    email = EmailMessage(subject, body, to=[user.email])
    try:
        email.send(fail_silently=False)
    except Exception as e:
        return {"ok": False, 'reason': str(e)}
    return {"ok": True, 'email': email}


