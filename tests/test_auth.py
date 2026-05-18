from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.auth import clerk
from app.core.settings import Settings


@pytest.mark.asyncio
async def test_clerk_dependency_rejects_missing_token() -> None:
    request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace(settings=Settings())))

    with pytest.raises(HTTPException) as exc:
        await clerk.get_current_user(request=request, credentials=None)  # type: ignore[arg-type]

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_clerk_dependency_accepts_mocked_verified_token(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = SimpleNamespace(
        app=SimpleNamespace(
            state=SimpleNamespace(
                settings=Settings(clerk_enabled=True, clerk_secret_key="test-secret")
            )
        )
    )
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token")

    async def fake_fetch_jwks(settings: Settings) -> dict[str, Any]:
        return {"keys": [{"kid": "kid-1", "kty": "RSA"}]}

    monkeypatch.setattr(clerk, "fetch_jwks", fake_fetch_jwks)
    monkeypatch.setattr(clerk.jwt, "get_unverified_header", lambda token: {"kid": "kid-1"})
    monkeypatch.setattr(clerk.jwt, "decode", lambda token, key, algorithms: {"sub": "user_123"})

    user = await clerk.get_current_user(request=request, credentials=credentials)  # type: ignore[arg-type]

    assert user.user_id == "user_123"
    assert user.claims == {"sub": "user_123"}
