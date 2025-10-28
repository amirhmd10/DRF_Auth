from django.core.cache import cache
from datetime import datetime, timezone

# OTP
OTP_KEY = "otp_{email}"
OTP_RATE_KEY = "otp_rate_{email}"
OTP_TTL = 300  # seconds
MAX_OTP_PER_HOUR = 5

# Email verification
EMAIL_VERIF_KEY = "email_verif_{token}"       # value: email
EMAIL_VERIF_EMAIL_KEY = "email_verif_email_{email}"  # counter for resends
EMAIL_VERIF_TTL = 60 * 60 * 24  # 24 hours
EMAIL_VERIF_RESEND_LIMIT = 3     # max resends in TTL

# Token blacklist (by jti)
BLACKLIST_KEY = "blacklist_jti_{jti}"

def can_send_otp(email):
    key = OTP_RATE_KEY.format(email=email)
    count = cache.get(key)
    if count is None:
        cache.set(key, 1, timeout=3600)
        return True
    if count >= MAX_OTP_PER_HOUR:
        return False
    cache.incr(key)
    return True

def set_otp(email, otp):
    cache.set(OTP_KEY.format(email=email), otp, timeout=OTP_TTL)

def get_otp(email):
    return cache.get(OTP_KEY.format(email=email))

def clear_otp(email):
    cache.delete(OTP_KEY.format(email=email))

# email verification
def store_email_verification_token(token, email, ttl=EMAIL_VERIF_TTL):
    cache.set(EMAIL_VERIF_KEY.format(token=token), email, timeout=ttl)
    # increment or set resend counter
    k = EMAIL_VERIF_EMAIL_KEY.format(email=email)
    if cache.get(k) is None:
        cache.set(k, 1, timeout=ttl)
    else:
        cache.incr(k)

def get_email_by_token(token):
    return cache.get(EMAIL_VERIF_KEY.format(token=token))

def clear_email_verification_token(token):
    email = cache.get(EMAIL_VERIF_KEY.format(token=token))
    cache.delete(EMAIL_VERIF_KEY.format(token=token))
    return email

def get_resend_count(email):
    return cache.get(EMAIL_VERIF_EMAIL_KEY.format(email=email)) or 0

def can_resend_verification(email, limit=EMAIL_VERIF_RESEND_LIMIT):
    return get_resend_count(email) < limit

# blacklist
def blacklist_jti(jti, exp_timestamp=None):
    key = BLACKLIST_KEY.format(jti=jti)
    if exp_timestamp:
        now = datetime.now(timezone.utc).timestamp()
        ttl = int(exp_timestamp - now)
        if ttl <= 0:
            ttl = 1
    else:
        ttl = 7 * 24 * 3600
    cache.set(key, True, timeout=ttl)

def is_jti_blacklisted(jti):
    return cache.get(BLACKLIST_KEY.format(jti=jti)) is not None






