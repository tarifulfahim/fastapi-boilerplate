from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import create_async_engine

from app.db.base import Base
from app.models.example_item import ExampleItem
from app.repositories.example_items import ExampleItemRepository


@pytest.mark.asyncio
async def test_example_item_repository_uses_async_session() -> None:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    from sqlalchemy.ext.asyncio import async_sessionmaker

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        repository = ExampleItemRepository(session)
        created = await repository.create(name="Demo", description="Optional DB example")
        await session.commit()

    async with session_factory() as session:
        items = await ExampleItemRepository(session).list()

    assert created.id == 1
    assert [item.name for item in items] == ["Demo"]
    assert isinstance(items[0], ExampleItem)

    await engine.dispose()
