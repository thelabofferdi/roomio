from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from app.models.verification import VerificationType, VerificationStatusEnum


class VerificationCreate(BaseModel):
    type: VerificationType
    student_card_url: str | None = None
    selfie_url: str | None = None
    id_card_url: str | None = None


class VerificationReview(BaseModel):
    status: VerificationStatusEnum
    rejection_reason: str | None = None


class VerificationOut(BaseModel):
    id: UUID
    user_id: UUID
    type: VerificationType
    status: VerificationStatusEnum
    student_card_url: str | None
    selfie_url: str | None
    id_card_url: str | None
    rejection_reason: str | None
    reviewed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}
