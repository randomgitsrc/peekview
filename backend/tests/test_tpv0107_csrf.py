"""TPV0107 P3 TDD tests — OAuth Consent CSRF Protection & Single-Use Token (b8).

Covers BDD-42 (backend consent approve/deny) and BDD-45 (server-side CSRF
synchronizer token + Origin/Referer verification, with explicit victim cookies
and reverse positive controls proving the defense is not SameSite alone).

[PROD_NOT_TOUCHED] — isolated tmp_path create_app instances only.
"""

from __future__ import annotations

import base64
import hashlib
import importlib
import importlib.util
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from httpx import ASGITransport, AsyncClient
from sqlmodel import Session, select

from peekview.main import create_app


def _find_spec_safe(module_path: str):
    parts = module_path.split(".")
    for idx in range(1, len(parts)):
        if importlib.util.find_spec(".".join(parts[:idx])) is None:
            return None
    return importlib.util.find_spec(module_path)


def _require_attr(module_path: str, attr: str):
    spec = _find_spec_safe(module_path)
    assert spec is not None, f"missing module: {module_path}"
    mod = importlib.import_module(module_path)
    assert hasattr(mod, attr), f"missing symbol: {module_path}.{attr}"
    return getattr(mod, attr)


def _create_isolated_app(tmp_path: Path):
    from peekview.config import PeekAuth, PeekConfig, PeekServer, PeekStorage

    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = tmp_path / "test.db"
    peek_oauth_cls = _require_attr("peekview.config", "PeekOAuth")
    config = PeekConfig(
        storage=PeekStorage(data_dir=data_dir, db_path=db_path),
        server=PeekServer(rate_limit_enabled=False, cors_origins=["http://test"]),
        auth=PeekAuth(captcha_enabled=False),
        oauth=peek_oauth_cls(enabled=True, allow_public_clients=True),
    )
    return create_app(data_dir=data_dir, db_path=db_path, config=config)


async def _setup_user_and_client(ac: AsyncClient, username: str) -> tuple[str, int]:
    reg = await ac.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "testpass123"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    uid = reg.json()["user"]["id"]

    c_resp = await ac.post(
        "/api/v1/admin/oauth/clients",
        json={
            "client_id": "mcp-csrf",
            "client_name": "CSRF Test Client",
            "redirect_uris": ["http://127.0.0.1:8889/callback"],
            "grant_types": ["authorization_code", "refresh_token"],
            "token_endpoint_auth_method": "none",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert c_resp.status_code in (200, 201)
    return token, uid


async def _fetch_consent_context(ac: AsyncClient, cookie_jwt: str, state: str = "s1") -> dict:
    verifier = "csrf-pkce-verifier-012345678901234567890123456789"
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest())
        .rstrip(b"=")
        .decode("ascii")
    )
    resp = await ac.get(
        "/api/v1/oauth/consent-context",
        params={
            "client_id": "mcp-csrf",
            "redirect_uri": "http://127.0.0.1:8889/callback",
            "response_type": "code",
            "scope": "read write",
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        },
        cookies={"peekview_token": cookie_jwt},
    )
    assert resp.status_code == 200, f"consent-context failed: {resp.status_code} {resp.text}"
    return resp.json()


# =====================================================================
# BDD-42: Consent deny creates 0 grants/tokens; approve creates grant + code
# =====================================================================


@pytest.mark.asyncio
async def test_bdd_42_consent_context_and_deny_creates_no_grant(tmp_path: Path):
    """BDD-42: GET consent-context returns csrf_token; POST deny returns error=access_denied with 0 grants."""
    _require_attr("peekview.oauth.csrf", "verify_consent_csrf")
    oauth_grant_cls = _require_attr("peekview.models", "OAuthGrant")
    oauth_token_cls = _require_attr("peekview.models", "OAuthToken")

    app = _create_isolated_app(tmp_path)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        user_jwt, _ = await _setup_user_and_client(ac, "bdd42deny")
        ac.cookies.clear()

        ctx = await _fetch_consent_context(ac, user_jwt, state="deny-state")
        assert "csrf_token" in ctx and len(ctx["csrf_token"]) >= 16
        assert ctx["client_id"] == "mcp-csrf"
        assert "scopes" in ctx

        deny_resp = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "deny", "client_id": "mcp-csrf", "state": "deny-state"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "http://test"},
        )
        assert deny_resp.status_code == 200
        redirect_to = deny_resp.json()["redirect_to"]
        qs = parse_qs(urlparse(redirect_to).query)
        assert qs.get("error") == ["access_denied"]

        with Session(app.state.engine) as session:
            assert session.exec(select(oauth_grant_cls)).all() == []
            assert session.exec(select(oauth_token_cls)).all() == []


@pytest.mark.asyncio
async def test_bdd_42_consent_approve_creates_grant_and_consumes_csrf_once(tmp_path: Path):
    """BDD-42: POST approve creates OAuthGrant + code and consumes pending csrf_token single-use."""
    _require_attr("peekview.oauth.csrf", "verify_consent_csrf")
    oauth_grant_cls = _require_attr("peekview.models", "OAuthGrant")

    app = _create_isolated_app(tmp_path)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        user_jwt, uid = await _setup_user_and_client(ac, "bdd42ok")
        ac.cookies.clear()

        ctx = await _fetch_consent_context(ac, user_jwt, state="ok-state")
        ok_resp = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "ok-state"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "http://test"},
        )
        assert ok_resp.status_code == 200
        qs = parse_qs(urlparse(ok_resp.json()["redirect_to"]).query)
        assert "code" in qs and qs.get("state") == ["ok-state"]

        with Session(app.state.engine) as session:
            grants = session.exec(
                select(oauth_grant_cls).where(oauth_grant_cls.user_id == uid)
            ).all()
            assert len(grants) == 1

        # Replaying the same pending csrf_token must be rejected
        replay = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "ok-state"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "http://test"},
        )
        assert replay.status_code == 403


# =====================================================================
# BDD-45: Missing/tampered X-CSRF-Token & cross-origin Origin rejected (403)
# =====================================================================


@pytest.mark.asyncio
async def test_bdd_45_rejects_missing_or_tampered_csrf_token_with_reverse_control(tmp_path: Path):
    """BDD-45: Missing/wrong X-CSRF-Token returns 403 with 0 grants even with valid cookie; valid token succeeds."""
    _require_attr("peekview.oauth.csrf", "verify_consent_csrf")
    oauth_grant_cls = _require_attr("peekview.models", "OAuthGrant")

    app = _create_isolated_app(tmp_path)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        user_jwt, _ = await _setup_user_and_client(ac, "bdd45tok")
        ac.cookies.clear()

        ctx = await _fetch_consent_context(ac, user_jwt, state="s45-a")

        # 1. Missing X-CSRF-Token (explicitly carrying victim's peekview_token cookie)
        r_missing = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-a"},
            cookies={"peekview_token": user_jwt},
            headers={"Origin": "http://test"},
        )
        assert r_missing.status_code == 403

        # 2. Tampered X-CSRF-Token
        r_wrong = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-a"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": "tampered-csrf-value", "Origin": "http://test"},
        )
        assert r_wrong.status_code == 403

        with Session(app.state.engine) as session:
            assert session.exec(select(oauth_grant_cls)).all() == []

        # 3. Reverse control: same cookie + same payload + valid X-CSRF-Token succeeds (200)
        r_ctrl = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-a"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "http://test"},
        )
        assert r_ctrl.status_code == 200


@pytest.mark.asyncio
async def test_bdd_45_rejects_cross_origin_and_cross_referer_even_with_cookie_and_token(
    tmp_path: Path,
):
    """BDD-45: Cross-origin Origin/Referer returns 403 with 0 grants even when cookie + csrf_token present."""
    _require_attr("peekview.oauth.csrf", "verify_consent_csrf")
    oauth_grant_cls = _require_attr("peekview.models", "OAuthGrant")

    app = _create_isolated_app(tmp_path)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        user_jwt, _ = await _setup_user_and_client(ac, "bdd45orig")
        ac.cookies.clear()

        ctx = await _fetch_consent_context(ac, user_jwt, state="s45-b")

        r_evil_origin = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-b"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "https://evil.example"},
        )
        assert r_evil_origin.status_code == 403

        r_evil_referer = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-b"},
            cookies={"peekview_token": user_jwt},
            headers={
                "X-CSRF-Token": ctx["csrf_token"],
                "Referer": "https://evil.example/form.html",
            },
        )
        assert r_evil_referer.status_code == 403

        with Session(app.state.engine) as session:
            assert session.exec(select(oauth_grant_cls)).all() == []

        # Reverse control: same-origin Origin succeeds (200)
        r_same_origin = await ac.post(
            "/api/v1/oauth/authorize/consent",
            json={"decision": "approve", "client_id": "mcp-csrf", "state": "s45-b"},
            cookies={"peekview_token": user_jwt},
            headers={"X-CSRF-Token": ctx["csrf_token"], "Origin": "http://test"},
        )
        assert r_same_origin.status_code == 200
