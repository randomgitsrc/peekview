"""Gemini & ChatGPT MCP OAuth 2.1 compatibility tests (M1+)."""

from __future__ import annotations

import base64
import hashlib
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from httpx import ASGITransport, AsyncClient

from peekview.config import PeekAuth, PeekConfig, PeekOAuth, PeekServer, PeekStorage
from peekview.main import create_app


def _make_pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def _create_app(
    tmp_path: Path,
    *,
    server_api_key: str = "",
    client_registration: str = "disabled",
    allow_public_clients: bool = True,
    issuer_url: str = "https://peek.example.com",
):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = tmp_path / "test.db"
    config = PeekConfig(
        storage=PeekStorage(data_dir=data_dir, db_path=db_path),
        server=PeekServer(
            api_key=server_api_key,
            rate_limit_enabled=False,
            base_url=issuer_url,
        ),
        auth=PeekAuth(captcha_enabled=False),
        oauth=PeekOAuth(
            enabled=True,
            issuer_url=issuer_url,
            client_registration=client_registration,
            allow_public_clients=allow_public_clients,
        ),
    )
    return create_app(data_dir=data_dir, db_path=db_path, config=config)


@pytest.mark.asyncio
@pytest.mark.parametrize("master_key", ["", "master-secret-oidc"])
@pytest.mark.parametrize("accept_header", ["*/*", "application/json", "text/html"])
async def test_t001_openid_configuration_and_rfc9207_metadata(
    tmp_path: Path, master_key: str, accept_header: str
):
    app = _create_app(tmp_path, server_api_key=master_key)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="https://peek.example.com") as ac:
        r_as = await ac.get(
            "/.well-known/oauth-authorization-server",
            headers={"Accept": accept_header},
        )
        r_oidc = await ac.get(
            "/.well-known/openid-configuration",
            headers={"Accept": accept_header},
        )
        assert r_as.status_code == 200
        assert r_oidc.status_code == 200
        assert "application/json" in r_oidc.headers.get("content-type", "")

        as_body = r_as.json()
        oidc_body = r_oidc.json()
        assert as_body == oidc_body
        assert as_body["issuer"] == "https://peek.example.com"
        assert as_body["authorization_response_iss_parameter_supported"] is True


@pytest.mark.asyncio
async def test_t001_openid_configuration_mounted_before_spa_catchall(tmp_path: Path):
    app = _create_app(tmp_path)
    route_paths = [getattr(r, "path", None) for r in app.routes]
    route_names = [getattr(r, "name", None) for r in app.routes]
    assert "/.well-known/openid-configuration" in route_paths
    assert "serve_spa_catchall" in route_names
    assert route_paths.index("/.well-known/openid-configuration") < route_names.index(
        "serve_spa_catchall"
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("decision", ["approve", "deny"])
async def test_t002_authorization_response_includes_exact_iss(tmp_path: Path, decision: str):
    issuer = "https://peek.example.com"
    app = _create_app(tmp_path, issuer_url=issuer)
    redirect_uri = "https://chatgpt.com/connector_platform_oauth_redirect"
    challenge = _make_pkce_challenge("verifier-" + "a" * 40)

    async with AsyncClient(transport=ASGITransport(app=app), base_url=issuer) as ac:
        reg = await ac.post(
            "/api/v1/auth/register",
            json={"username": "alice", "password": "password123"},
        )
        assert reg.status_code in (200, 201)
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}", "Origin": issuer}

        client_resp = await ac.post(
            "/api/v1/admin/oauth/clients",
            headers=headers,
            json={
                "client_id": "chatgpt-client",
                "client_name": "ChatGPT MCP",
                "redirect_uris": [redirect_uri],
                "token_endpoint_auth_method": "none",
            },
        )
        assert client_resp.status_code == 201

        ctx_resp = await ac.get(
            "/api/v1/oauth/consent-context",
            headers=headers,
            params={
                "client_id": "chatgpt-client",
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "read",
                "state": "xyz-state",
                "code_challenge": challenge,
                "code_challenge_method": "S256",
            },
        )
        assert ctx_resp.status_code == 200
        csrf_token = ctx_resp.json()["csrf_token"]

        consent_resp = await ac.post(
            "/api/v1/oauth/authorize/consent",
            headers={**headers, "X-CSRF-Token": csrf_token},
            json={
                "decision": decision,
                "client_id": "chatgpt-client",
                "state": "xyz-state",
            },
        )
        assert consent_resp.status_code == 200
        redirect_to = consent_resp.json()["redirect_to"]
        parsed = urlparse(redirect_to)
        qs = parse_qs(parsed.query)

        assert qs.get("iss") == [issuer]
        assert qs.get("state") == ["xyz-state"]
        if decision == "approve":
            assert "code" in qs
        else:
            assert qs.get("error") == ["access_denied"]
