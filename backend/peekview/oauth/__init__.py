"""Built-in OAuth 2.1 Authorization Server core for PeekView."""

from peekview.oauth.grants import (
    PeekAuthorizationCodeGrant,
    PeekRefreshTokenGrant,
    PeekRevocationEndpoint,
    StrictS256CodeChallenge,
    register_grants,
)
from peekview.oauth.starlette_adapter import (
    StarletteAuthorizationServer,
    StarletteJsonRequest,
    StarletteOAuth2Request,
)
from peekview.oauth.store import (
    OAuthClientWrapper,
    OAuthGrantAdapter,
    OAuthStore,
    derive_issuer,
    register_oauth_token_resolver,
    resolve_access_token,
)

__all__ = [
    "OAuthClientWrapper",
    "OAuthGrantAdapter",
    "OAuthStore",
    "PeekAuthorizationCodeGrant",
    "PeekRefreshTokenGrant",
    "PeekRevocationEndpoint",
    "StarletteAuthorizationServer",
    "StarletteJsonRequest",
    "StarletteOAuth2Request",
    "StrictS256CodeChallenge",
    "derive_issuer",
    "register_grants",
    "register_oauth_token_resolver",
    "resolve_access_token",
]
