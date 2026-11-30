"""OAuth discovery metadata: authorization server (RFC 8414) and PRM (RFC 9728).

Both endpoints must answer ``200 application/json`` for any ``Accept`` value —
``*/*``, ``application/json`` and ``text/html`` alike (BDD-16/17).  ``text/html``
matters because the SPA catch-all would otherwise serve ``index.html`` for these
paths; the router has to be mounted before ``_setup_static_files`` (BDD-19).

``registration_endpoint`` is only advertised when dynamic client registration is
actually enabled (``config.oauth.client_registration == "dynamic"``); BDD-16/17
asserts its absence for the default ``disabled`` mode.
"""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from peekview.oauth.store import derive_issuer

AUTHORIZATION_SERVER_PATH = "/.well-known/oauth-authorization-server"
PROTECTED_RESOURCE_PATH = "/.well-known/oauth-protected-resource"

DEFAULT_AUTHORIZATION_SERVER_PATH = "/oauth/authorize"
DEFAULT_TOKEN_PATH = "/oauth/token"
DEFAULT_REVOCATION_PATH = "/oauth/revoke"

RESPONSE_TYPES_SUPPORTED = ["code"]
CODE_CHALLENGE_METHODS_SUPPORTED = ["S256"]
GRANT_TYPES_SUPPORTED = ["authorization_code", "refresh_token"]
TOKEN_ENDPOINT_AUTH_METHODS_SUPPORTED = ["none", "client_secret_basic", "client_secret_post"]
BEARER_METHODS_SUPPORTED = ["header"]

DEFAULT_SCOPES_SUPPORTED = ["read", "write"]

wellknown_router = APIRouter(tags=["oauth"])


def _oauth_config(request: Request):
    config = getattr(request.app.state, "config", None)
    return getattr(config, "oauth", None)


def _base_url(request: Request) -> str:
    config = getattr(request.app.state, "config", None)
    return derive_issuer(config, request).rstrip("/")


def _scopes_supported(request: Request) -> list[str]:
    oauth_cfg = _oauth_config(request)
    scopes = getattr(oauth_cfg, "allowed_scopes", None)
    if not scopes:
        return list(DEFAULT_SCOPES_SUPPORTED)
    return [str(scope) for scope in scopes]


def _json(payload: dict) -> JSONResponse:
    return JSONResponse(content=payload, media_type="application/json")


def build_authorization_server_metadata(request: Request) -> dict:
    base = _base_url(request)
    metadata: dict = {
        "issuer": base,
        "authorization_endpoint": f"{base}{DEFAULT_AUTHORIZATION_SERVER_PATH}",
        "token_endpoint": f"{base}{DEFAULT_TOKEN_PATH}",
        "revocation_endpoint": f"{base}{DEFAULT_REVOCATION_PATH}",
        "response_types_supported": list(RESPONSE_TYPES_SUPPORTED),
        "response_modes_supported": ["query"],
        "grant_types_supported": list(GRANT_TYPES_SUPPORTED),
        "code_challenge_methods_supported": list(CODE_CHALLENGE_METHODS_SUPPORTED),
        "token_endpoint_auth_methods_supported": list(TOKEN_ENDPOINT_AUTH_METHODS_SUPPORTED),
        "scopes_supported": _scopes_supported(request),
    }
    # RFC 7591 dynamic client registration is NOT implemented in this release, so
    # the AS metadata must never advertise a `registration_endpoint` — doing so
    # would make standards-compliant clients (RFC 8414 discovery) call a route that
    # returns 405. `client_registration="dynamic"` therefore only relaxes the
    # *registration policy* surface; registering clients stays admin-only via
    # `POST /api/v1/admin/oauth/clients`. See docs/process/oauth-deployment.md §1.1.
    return metadata


def build_protected_resource_metadata(request: Request) -> dict:
    base = _base_url(request)
    return {
        "resource": base,
        "authorization_servers": [base],
        "bearer_methods_supported": list(BEARER_METHODS_SUPPORTED),
        "scopes_supported": _scopes_supported(request),
    }


@wellknown_router.get(AUTHORIZATION_SERVER_PATH, include_in_schema=False)
async def oauth_authorization_server_metadata(request: Request) -> JSONResponse:
    return _json(build_authorization_server_metadata(request))


@wellknown_router.get(PROTECTED_RESOURCE_PATH, include_in_schema=False)
async def oauth_protected_resource_metadata(request: Request) -> JSONResponse:
    return _json(build_protected_resource_metadata(request))
