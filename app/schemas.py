from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class AddressCreate(BaseModel):
    name: str | None = None
    company: str | None = None
    phone: str | None = None
    address_line1: str = Field(..., max_length=200)
    address_line2: str | None = None
    city_locality: str = Field(..., max_length=100)
    state_province: str = Field(..., max_length=100)
    postal_code: str = Field(..., max_length=20)
    country_code: str = Field(..., min_length=2, max_length=2)
    is_residential: bool | None = None


class AddressUpdate(BaseModel):
    name: str | None = None
    company: str | None = None
    phone: str | None = None
    address_line1: str | None = None
    address_line2: str | None = None
    city_locality: str | None = None
    state_province: str | None = None
    postal_code: str | None = None
    country_code: str | None = None
    is_residential: bool | None = None


class AddressResponse(BaseModel):
    id: UUID
    name: str | None
    company: str | None
    phone: str | None
    address_line1: str
    address_line2: str | None
    city_locality: str
    state_province: str
    postal_code: str
    country_code: str
    is_residential: bool | None
    is_validated: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
