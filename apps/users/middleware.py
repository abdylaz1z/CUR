from urllib.parse import parse_qs
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware

User = get_user_model()


@database_sync_to_async
def get_user_from_token(token):
    try:
        validated = UntypedToken(token)
        # use JWTAuthentication to get user
        auth = JWTAuthentication()
        validated_data = auth.get_validated_token(token)
        user = auth.get_user(validated_data)
        return user
    except Exception:
        return AnonymousUser()


class TokenAuthMiddleware(BaseMiddleware):
    """Custom middleware that takes token from query string and authenticates user for Channels"""
    async def __call__(self, scope, receive, send):
        qs = scope.get('query_string', b'').decode()
        params = parse_qs(qs)
        token = None
        if 'token' in params:
            token = params.get('token')[0]
        user = await get_user_from_token(token) if token else AnonymousUser()
        scope['user'] = user
        return await super().__call__(scope, receive, send)
