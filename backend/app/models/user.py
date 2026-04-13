import uuid
from sqlalchemy import String, Enum, Float, Boolean, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base
import enum


class Role(str, enum.Enum):
    PRE_ONBOARDING = "PRE_ONBOARDING"
    STUDENT = "STUDENT"
    REAL_ESTATE = "REAL_ESTATE"
    ADMIN = "ADMIN"


class VerificationStatus(str, enum.Enum):
    UNVERIFIED = "UNVERIFIED"
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    clerk_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    first_name: Mapped[str] = mapped_column(String, default="Utilisateur")
    last_name: Mapped[str] = mapped_column(String, default="")
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.PRE_ONBOARDING)
    verification_status: Mapped[VerificationStatus] = mapped_column(Enum(VerificationStatus), default=VerificationStatus.UNVERIFIED)
    profile_score: Mapped[float] = mapped_column(Float, default=0.0)
    avatar: Mapped[str | None] = mapped_column(String, nullable=True)
    phone: Mapped[str | None] = mapped_column(String, nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    university: Mapped[str | None] = mapped_column(String, nullable=True)
    field: Mapped[str | None] = mapped_column(String, nullable=True)
    level: Mapped[str | None] = mapped_column(String, nullable=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    matching_preferences: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    push_token: Mapped[str | None] = mapped_column(String, nullable=True)

    housings: Mapped[list["Housing"]] = relationship("Housing", back_populates="owner", lazy="select")  # noqa
    favorites: Mapped[list["Favorite"]] = relationship("Favorite", back_populates="user", lazy="select")  # noqa
