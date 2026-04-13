from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import carpools as carpool_service, user as user_service
from app.schemas.carpools import CarpoolCreate, CarpoolUpdate, CarpoolOut

router = APIRouter(prefix="/carpools", tags=["carpools"])


@router.get("", response_model=list[CarpoolOut])
async def list_carpools(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=50),
    db: AsyncSession = Depends(get_db),
):
    return await carpool_service.list_carpools(db, skip, limit)


@router.post("", response_model=CarpoolOut, status_code=201)
async def create_carpool(payload: CarpoolCreate, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await carpool_service.create(payload, user, db)


@router.patch("/{carpool_id}", response_model=CarpoolOut)
async def update_carpool(carpool_id: UUID, payload: CarpoolUpdate, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await carpool_service.update(carpool_id, payload, user, db)
