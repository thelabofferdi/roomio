from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import notifications as notif_service, user as user_service
from app.schemas.notifications import NotificationOut

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
async def get_notifications(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await notif_service.get_notifications(user, db)


@router.patch("/{notif_id}/read", response_model=NotificationOut)
async def mark_read(notif_id: UUID, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await notif_service.mark_read(notif_id, user, db)


@router.patch("/read-all", status_code=204)
async def mark_all_read(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    await notif_service.mark_all_read(user, db)
