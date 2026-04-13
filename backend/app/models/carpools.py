import uuid
from sqlalchemy import String, Text, Float, Integer, Enum, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class CarpoolStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    FULL = "FULL"
    CANCELLED = "CANCELLED"


class Carpool(Base):
    __tablename__ = "carpools"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    driver_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    departure: Mapped[str] = mapped_column(String)
    destination: Mapped[str] = mapped_column(String)
    departure_date: Mapped[DateTime] = mapped_column(DateTime(timezone=True))
    seats_available: Mapped[int] = mapped_column(Integer)
    price: Mapped[float] = mapped_column(Float)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[CarpoolStatus] = mapped_column(Enum(CarpoolStatus), default=CarpoolStatus.ACTIVE)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    driver: Mapped["User"] = relationship("User", lazy="select")  # noqa
