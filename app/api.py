from uuid import UUID

from arq import ArqRedis
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.database import get_db
from app.schemas import AddressCreate, AddressUpdate, AddressResponse
from app.worker import get_arq_pool

router = APIRouter(prefix="/addresses", tags=["addresses"])


@router.post("/", response_model=AddressResponse, status_code=201)
async def create_address(
    address: AddressCreate,
    db: AsyncSession = Depends(get_db),
    arq: ArqRedis = Depends(get_arq_pool),
):
    db_address = await crud.create_address(db, address)
    await arq.enqueue_job("validate_address_task", str(db_address.id))
    return db_address


@router.get("/", response_model=list[AddressResponse])
async def list_addresses(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    return await crud.get_addresses(db, skip=skip, limit=limit)


@router.get("/{address_id}", response_model=AddressResponse)
async def get_address(address_id: UUID, db: AsyncSession = Depends(get_db)):
    db_address = await crud.get_address(db, address_id)
    if not db_address:
        raise HTTPException(status_code=404, detail="Address not found")
    return db_address


@router.put("/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: UUID,
    address: AddressUpdate,
    db: AsyncSession = Depends(get_db),
):
    db_address = await crud.update_address(db, address_id, address)
    if not db_address:
        raise HTTPException(status_code=404, detail="Address not found")
    return db_address


@router.delete("/{address_id}", status_code=204)
async def delete_address(address_id: UUID, db: AsyncSession = Depends(get_db)):
    deleted = await crud.delete_address(db, address_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Address not found")
