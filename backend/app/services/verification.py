from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from datetime import datetime, timezone
from uuid import UUID
from app.models.verification import Verification, VerificationStatusEnum
from app.models.user import User, VerificationStatus
from app.schemas.verification import VerificationCreate, VerificationReview


async def submit(payload: VerificationCreate, user: User, db: AsyncSession) -> Verification:
    verification = Verification(user_id=user.id, **payload.model_dump())
    db.add(verification)
    user.verification_status = VerificationStatus.PENDING
    await db.commit()
    await db.refresh(verification)
    return verification


async def get_mine(user: User, db: AsyncSession) -> list[Verification]:
    result = await db.execute(
        select(Verification).where(Verification.user_id == user.id)
        .order_by(Verification.created_at.desc())
    )
    return result.scalars().all()


async def get_pending(user: User, db: AsyncSession) -> list[Verification]:
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    result = await db.execute(
        select(Verification).where(Verification.status == VerificationStatusEnum.PENDING)
        .order_by(Verification.created_at.asc())
    )
    return result.scalars().all()


async def review(verification_id: UUID, payload: VerificationReview, admin: User, db: AsyncSession) -> Verification:
    if not admin.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    result = await db.execute(select(Verification).where(Verification.id == verification_id))
    verification = result.scalar_one_or_none()
    if not verification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Verification not found")
    verification.status = payload.status
    verification.rejection_reason = payload.rejection_reason
    verification.reviewed_at = datetime.now(timezone.utc)
    owner_result = await db.execute(select(User).where(User.id == verification.user_id))
    owner = owner_result.scalar_one_or_none()
    if owner:
        owner.verification_status = (
            VerificationStatus.VERIFIED if payload.status == VerificationStatusEnum.APPROVED
            else VerificationStatus.REJECTED
        )
    await db.commit()
    await db.refresh(verification)
    return verification
