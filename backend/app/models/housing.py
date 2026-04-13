import uuid
from sqlalchemy import String, Enum, Float, Boolean, Text, Integer, ForeignKey, ARRAY, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy import DateTime
from app.core.database import Base
import enum
import uuid


class HousingType(str, enum.Enum):
    ROOM = "ROOM"
    STUDIO = "STUDIO"
    APARTMENT = "APARTMENT"
    COLOCATION = "COLOCATION"


class Housing(Base):
    __tablename__ = "housings"
    __table_args__ = (
        Index("ix_housings_price", "price"),
        Index("ix_housings_type", "type"),
        Index("ix_housings_location", "location"),
        Index("ix_housings_is_available", "is_available"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    title: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(Text)
    price: Mapped[float] = mapped_column(Float)
    type: Mapped[HousingType] = mapped_column(Enum(HousingType))
    location: Mapped[str] = mapped_column(String)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    photos: Mapped[list] = mapped_column(ARRAY(String), default=[])
    amenities: Mapped[list] = mapped_column(ARRAY(String), default=[])
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)
    furnished: Mapped[bool] = mapped_column(Boolean, default=False)
    rooms: Mapped[int] = mapped_column(Integer, default=1)
    charges_included: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    owner: Mapped["User"] = relationship("User", back_populates="housings")  # noqa
    favorites: Mapped[list["Favorite"]] = relationship("Favorite", back_populates="housing", lazy="select")  # noqa
