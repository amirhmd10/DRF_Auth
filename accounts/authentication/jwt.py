from rest_framework_simplejwt.tokens import RefreshToken

def get_token_for_user(user):
    refresh = RefreshToken.for_user(user)
    access = refresh.access_token

    return{
        'access' : str (access),
        'refresh' : str(refresh),
    }