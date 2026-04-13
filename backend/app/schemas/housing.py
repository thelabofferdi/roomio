from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.models.housing import HousingType


class HousingCreate(BaseModel):
    title: str
    description: str
    price: float
    type: HousingType
    location: str
    latitude: float
    longitude: float
    photos: list[str] = []
    amenities: list[str] = []
    furnished: bool = False
    rooms: int = 1
    charges_included: bool = False


class HousingUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    price: float | None = None
    location: str | None = None
    photos: list[str] | None = None
    amenities: list[str] | None = None
    is_available: bool | None = None
    furnished: bool | None = None
    rooms: int | None = None
    charges_included: bool | None = None


class OwnerOut(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    avatar: str | None

    model_config = {"from_attributes": True}


class HousingOut(BaseModel):
    id: UUID
    title: str
    description: str
    price: float
    type: HousingType
    location: str
    latitude: float
    longitude: float
    photos: list[str]
    amenities: list[str]
    is_available: bool
    furnished: bool
    rooms: int
    charges_included: bool
    created_at: datetime
    owner: OwnerOut

    model_config = {"from_attributes": True}
