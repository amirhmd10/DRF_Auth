from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import TokenError , InvalidToken

def get_jti_from_token(token_str):
    try :
        token = UntypedToken(token_str)
        jti = token.get('jti')
        exp=token.get('exp')
        return jti,exp
    except TokenError as e:
        raise InvalidToken(str(e))






