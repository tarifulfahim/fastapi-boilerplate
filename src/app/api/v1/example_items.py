from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.repositories.example_items import ExampleItemRepository
from app.schemas.example_item import ExampleItemCreate, ExampleItemRead

router = APIRouter(prefix="/example-items", tags=["example-items"])
DatabaseSession = Annotated[AsyncSession, Depends(get_db_session)]


@router.get("", response_model=list[ExampleItemRead])
async def list_example_items(
    session: DatabaseSession,
) -> list[ExampleItemRead]:
    repository = ExampleItemRepository(session)
    return [ExampleItemRead.model_validate(item) for item in await repository.list()]


@router.post("", response_model=ExampleItemRead, status_code=status.HTTP_201_CREATED)
async def create_example_item(
    body: ExampleItemCreate,
    session: DatabaseSession,
) -> ExampleItemRead:
    repository = ExampleItemRepository(session)
    item = await repository.create(name=body.name, description=body.description)
    await session.commit()
    return ExampleItemRead.model_validate(item)
