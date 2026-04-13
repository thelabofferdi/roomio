import uuid
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.core.database import Base


class Favorite(Base):
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "housing_id"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    housing_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("housings.id", ondelete="CASCADE"))

    user: Mapped["User"] = relationship("User", back_populates="favorites")  # noqa
    housing: Mapped["Housing"] = relationship("Housing", back_populates="favorites")  # noqa
