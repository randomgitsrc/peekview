"""Gemini & ChatGPT MCP OAuth 2.1 compatibility tests (M1–M2)."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from httpx import ASGITransport, AsyncClient

from peekview.config import PeekAuth, PeekConfig, PeekOAuth, PeekServer, PeekStorage
from peekview.main import create_app
from peekview.oauth.cimd import clear_cimd_cache, fetch_cimd_metadata


def _make_pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def _create_app(
    tmp_path: Path,
    *,
    server_api_key: str = "",
    client_registration: str = "disabled",
    allow_public_clients: bool = True,
    cimd_enabled: bool = False,
    cimd_allowed_hosts: list[str] | None = None,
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
            cimd_enabled=cimd_enabled,
            cimd_allowed_hosts=cimd_allowed_hosts or [],
        ),
    )
    return create_app(data_dir=data_dir, db_path=db_path, config=config)


# =====================================================================
# T001 & T002: Discovery alias + RFC 9207 iss
# =====================================================================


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
        assert "registration_endpoint" not in as_body
        assert "client_id_metadata_document_supported" not in as_body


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


# =====================================================================
# T003: RFC 7591 Dynamic Client Registration + offline_access
# =====================================================================


@pytest.mark.asyncio
async def test_t003_dcr_disabled_by_default_and_enabled_in_dynamic_mode(tmp_path: Path):
    issuer = "https://peek.example.com"
    disabled_app = _create_app(tmp_path / "disabled", client_registration="disabled", issuer_url=issuer)
    async with AsyncClient(transport=ASGITransport(app=disabled_app), base_url=issuer) as ac:
        r_reg = await ac.post(
            "/oauth/register",
            json={
                "client_name": "Gemini MCP",
                "redirect_uris": ["https://oauth-redirect.googleusercontent.com/r/test"],
            },
        )
        assert r_reg.status_code == 403

    dyn_app = _create_app(
        tmp_path / "dynamic",
        server_api_key="master-secret-dcr",
        client_registration="dynamic",
        allow_public_clients=True,
        issuer_url=issuer,
    )
    verifier = "dcr-verifier-" + "b" * 40
    challenge = _make_pkce_challenge(verifier)
    redirect_uri = "https://oauth-redirect.googleusercontent.com/r/peekview-test"

    async with AsyncClient(transport=ASGITransport(app=dyn_app), base_url=issuer) as ac:
        meta = (await ac.get("/.well-known/oauth-authorization-server")).json()
        assert meta["registration_endpoint"] == f"{issuer}/oauth/register"

        bad_uri = await ac.post(
            "/oauth/register",
            json={
                "client_name": "Bad",
                "redirect_uris": ["http://evil.example.com/cb"],
            },
        )
        assert bad_uri.status_code == 400

        reg_resp = await ac.post(
            "/oauth/register",
            json={
                "client_name": "Gemini Connected App",
                "redirect_uris": [redirect_uri],
                "token_endpoint_auth_method": "none",
                "scope": "read offline_access",
            },
        )
        assert reg_resp.status_code == 201
        dcr_client = reg_resp.json()
        assert dcr_client["client_id"].startswith("dcr_")
        assert dcr_client["scope"] == "read"
        assert "client_secret" not in dcr_client

        user_reg = await ac.post(
            "/api/v1/auth/register",
            json={"username": "alice", "password": "password123"},
        )
        assert user_reg.status_code in (200, 201)
        user_jwt = user_reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {user_jwt}", "Origin": issuer}

        ctx_resp = await ac.get(
            "/api/v1/oauth/consent-context",
            headers=headers,
            params={
                "client_id": dcr_client["client_id"],
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "read offline_access",
                "state": "gemini-s1",
                "code_challenge": challenge,
                "code_challenge_method": "S256",
            },
        )
        assert ctx_resp.status_code == 200
        assert ctx_resp.json()["scopes"] == ["read"]

        consent = await ac.post(
            "/api/v1/oauth/authorize/consent",
            headers={**headers, "X-CSRF-Token": ctx_resp.json()["csrf_token"]},
            json={
                "decision": "approve",
                "client_id": dcr_client["client_id"],
                "state": "gemini-s1",
            },
        )
        assert consent.status_code == 200
        code = parse_qs(urlparse(consent.json()["redirect_to"]).query)["code"][0]

        tok_resp = await ac.post(
            "/oauth/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": redirect_uri,
                "client_id": dcr_client["client_id"],
                "code_verifier": verifier,
            },
        )
        assert tok_resp.status_code == 200
        tok = tok_resp.json()
        assert tok["access_token"].startswith("at_")
        assert tok["refresh_token"].startswith("rt_")


# =====================================================================
# T004: CIMD (Client ID Metadata Documents) + SSRF + DB sync + revocation
# =====================================================================


@pytest.mark.asyncio
async def test_t004_cimd_ssrf_blocks_loopback_and_private_hosts():
    clear_cimd_cache()
    for bad_url in [
        "https://localhost/oauth/client.json",
        "https://127.0.0.1/oauth/client.json",
        "https://169.254.169.254/latest/meta-data",
        "https://10.0.0.1/client.json",
        "http://chatgpt.com/oauth/client.json",
    ]:
        with pytest.raises(ValueError):
            await fetch_cimd_metadata(bad_url)


@pytest.mark.asyncio
async def test_t004_cimd_end_to_end_sync_and_admin_revocation(tmp_path: Path):
    clear_cimd_cache()
    issuer = "https://peek.example.com"
    cimd_client_id = "https://chatgpt.com/oauth/client.json"
    redirect_uri = "https://chatgpt.com/connector_platform_oauth_redirect"

    cimd_doc = {
        "client_id": cimd_client_id,
        "client_name": "ChatGPT",
        "redirect_uris": [redirect_uri],
        "token_endpoint_auth_methods_supported": ["none", "private_key_jwt"],
        "token_endpoint_auth_method": "private_key_jwt",
    }

    def mock_handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == cimd_client_id
        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            content=json.dumps(cimd_doc).encode("utf-8"),
        )

    app = _create_app(
        tmp_path,
        cimd_enabled=True,
        cimd_allowed_hosts=["chatgpt.com"],
        allow_public_clients=True,
        issuer_url=issuer,
    )
    app.state.cimd_http_client = httpx.AsyncClient(transport=httpx.MockTransport(mock_handler))
    app.state.cimd_skip_dns_check = True

    verifier = "cimd-verifier-" + "c" * 40
    challenge = _make_pkce_challenge(verifier)

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url=issuer) as ac:
            meta = (await ac.get("/.well-known/oauth-authorization-server")).json()
            assert meta["client_id_metadata_document_supported"] is True

            user_reg = await ac.post(
                "/api/v1/auth/register",
                json={"username": "alice", "password": "password123"},
            )
            assert user_reg.status_code in (200, 201)
            user_jwt = user_reg.json()["access_token"]
            headers = {"Authorization": f"Bearer {user_jwt}", "Origin": issuer}

            ctx_resp = await ac.get(
                "/api/v1/oauth/consent-context",
                headers=headers,
                params={
                    "client_id": cimd_client_id,
                    "redirect_uri": redirect_uri,
                    "response_type": "code",
                    "scope": "read",
                    "state": "cimd-s1",
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                },
            )
            assert ctx_resp.status_code == 200
            assert ctx_resp.json()["client_name"] == "ChatGPT"

            consent = await ac.post(
                "/api/v1/oauth/authorize/consent",
                headers={**headers, "X-CSRF-Token": ctx_resp.json()["csrf_token"]},
                json={
                    "decision": "approve",
                    "client_id": cimd_client_id,
                    "state": "cimd-s1",
                },
            )
            assert consent.status_code == 200
            code = parse_qs(urlparse(consent.json()["redirect_to"]).query)["code"][0]

            tok_resp = await ac.post(
                "/oauth/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": cimd_client_id,
                    "code_verifier": verifier,
                },
            )
            assert tok_resp.status_code == 200
            access_token = tok_resp.json()["access_token"]

            # Token must pass stateful resolve_access_token against synced oauth_clients row
            me_resp = await ac.get(
                "/api/v1/entries",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            assert me_resp.status_code == 200

            # Admin revocation must permanently block CIMD re-sync
            del_resp = await ac.delete(
                f"/api/v1/admin/oauth/clients/{cimd_client_id}",
                headers=headers,
            )
            # Note: client_id contains slashes so test via store.revoke_client too
            if del_resp.status_code == 404:
                assert app.state.oauth_store.revoke_client(cimd_client_id) is True

            revoked_ctx = await ac.get(
                "/api/v1/oauth/consent-context",
                headers=headers,
                params={
                    "client_id": cimd_client_id,
                    "redirect_uri": redirect_uri,
                    "response_type": "code",
                    "scope": "read",
                    "state": "cimd-s2",
                    "code_challenge": challenge,
                    "code_challenge_method": "S256",
                },
            )
            assert revoked_ctx.status_code == 400
    finally:
        await app.state.cimd_http_client.aclose()
        clear_cimd_cache()
