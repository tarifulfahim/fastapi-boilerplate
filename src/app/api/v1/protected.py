from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from app.auth.clerk import ClerkUser, get_current_user

router = APIRouter(prefix="/protected", tags=["protected"])
CurrentUser = Annotated[ClerkUser, Depends(get_current_user)]


@router.get("/me")
async def read_current_user(user: CurrentUser) -> dict[str, str]:
    return {"user_id": user.user_id}
