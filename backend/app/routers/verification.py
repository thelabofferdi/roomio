from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import verification as verif_service, user as user_service
from app.schemas.verification import VerificationCreate, VerificationReview, VerificationOut

router = APIRouter(prefix="/verifications", tags=["verifications"])


@router.post("", response_model=VerificationOut, status_code=201)
async def submit(payload: VerificationCreate, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await verif_service.submit(payload, user, db)


@router.get("/me", response_model=list[VerificationOut])
async def get_mine(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await verif_service.get_mine(user, db)


@router.get("/pending", response_model=list[VerificationOut])
async def get_pending(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await verif_service.get_pending(user, db)


@router.patch("/{verification_id}/review", response_model=VerificationOut)
async def review(verification_id: UUID, payload: VerificationReview, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await verif_service.review(verification_id, payload, user, db)
