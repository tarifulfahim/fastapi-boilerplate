from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated, Any, cast

import httpx
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.settings import Settings

bearer_scheme = HTTPBearer(auto_error=False)
BearerCredentials = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]


@dataclass(frozen=True)
class ClerkUser:
    user_id: str
    claims: dict[str, object]


async def fetch_jwks(settings: Settings) -> dict[str, object]:
    if not settings.clerk_secret_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Clerk is enabled but CLERK_SECRET_KEY is not configured.",
        )

    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            settings.clerk_jwks_url,
            headers={"Authorization": f"Bearer {settings.clerk_secret_key}"},
        )
        response.raise_for_status()
        return cast(dict[str, object], response.json())


async def get_current_user(
    request: Request,
    credentials: BearerCredentials,
) -> ClerkUser:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
        )

    settings: Settings = request.app.state.settings
    try:
        jwks = await fetch_jwks(settings)
        header = jwt.get_unverified_header(credentials.credentials)
        keys = jwks.get("keys", [])
        if not isinstance(keys, list):
            keys = []
        key = next(
            (
                candidate
                for candidate in keys
                if isinstance(candidate, dict) and candidate.get("kid") == header.get("kid")
            ),
            None,
        )
        if key is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token signing key was not found.",
            )

        claims = cast(
            dict[str, Any], jwt.decode(credentials.credentials, key, algorithms=["RS256"])
        )
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token subject is missing.",
            )
        return ClerkUser(user_id=subject, claims=claims)
    except HTTPException:
        raise
    except (JWTError, httpx.HTTPError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        ) from exc
