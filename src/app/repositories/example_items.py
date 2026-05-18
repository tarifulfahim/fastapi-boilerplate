from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.example_item import ExampleItem


class ExampleItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self) -> list[ExampleItem]:
        result = await self.session.scalars(select(ExampleItem).order_by(ExampleItem.id))
        return list(result)

    async def create(self, *, name: str, description: str | None = None) -> ExampleItem:
        item = ExampleItem(name=name, description=description)
        self.session.add(item)
        await self.session.flush()
        await self.session.refresh(item)
        return item
