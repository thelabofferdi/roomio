from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.models.carpools import CarpoolStatus


class CarpoolCreate(BaseModel):
    departure: str
    destination: str
    departure_date: datetime
    seats_available: int
    price: float
    description: str | None = None


class CarpoolUpdate(BaseModel):
    seats_available: int | None = None
    status: CarpoolStatus | None = None
    description: str | None = None


class DriverOut(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    avatar: str | None

    model_config = {"from_attributes": True}


class CarpoolOut(BaseModel):
    id: UUID
    departure: str
    destination: str
    departure_date: datetime
    seats_available: int
    price: float
    description: str | None
    status: CarpoolStatus
    created_at: datetime
    driver: DriverOut

    model_config = {"from_attributes": True}
