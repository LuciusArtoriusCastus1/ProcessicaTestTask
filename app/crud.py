from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Address
from app.schemas import AddressCreate, AddressUpdate


async def create_address(db: AsyncSession, address: AddressCreate) -> Address:
    db_address = Address(**address.model_dump())
    db.add(db_address)
    await db.commit()
    await db.refresh(db_address)
    return db_address


async def get_address(db: AsyncSession, address_id: UUID) -> Address | None:
    result = await db.execute(select(Address).where(Address.id == address_id))
    return result.scalar_one_or_none()


async def get_addresses(db: AsyncSession, skip: int = 0, limit: int = 100) -> list[Address]:
    result = await db.execute(select(Address).offset(skip).limit(limit))
    return list(result.scalars().all())


async def update_address(db: AsyncSession, address_id: UUID, address: AddressUpdate) -> Address | None:
    db_address = await get_address(db, address_id)
    if not db_address:
        return None
    update_data = address.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_address, field, value)
    await db.commit()
    await db.refresh(db_address)
    return db_address


async def delete_address(db: AsyncSession, address_id: UUID) -> bool:
    db_address = await get_address(db, address_id)
    if not db_address:
        return False
    await db.delete(db_address)
    await db.commit()
    return True


async def mark_validated(db: AsyncSession, address_id: UUID) -> Address | None:
    db_address = await get_address(db, address_id)
    if not db_address:
        return None
    db_address.is_validated = True
    await db.commit()
    await db.refresh(db_address)
    return db_address
