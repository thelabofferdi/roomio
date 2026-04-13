from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import housing as housing_service, user as user_service
from app.schemas.housing import HousingCreate, HousingUpdate, HousingOut

router = APIRouter(prefix="/housing", tags=["housing"])


@router.get("", response_model=list[HousingOut])
async def list_housing(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=50),
    type: str | None = Query(None),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    furnished: bool | None = Query(None),
    location: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await housing_service.list_housing(db, skip, limit, type, min_price, max_price, furnished, location)


@router.get("/{housing_id}", response_model=HousingOut)
async def get_housing(housing_id: UUID, db: AsyncSession = Depends(get_db)):
    return await housing_service.get_by_id(housing_id, db)


@router.post("", response_model=HousingOut, status_code=201)
async def create_housing(
    payload: HousingCreate,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await housing_service.create(payload, user, db)


@router.patch("/{housing_id}", response_model=HousingOut)
async def update_housing(
    housing_id: UUID,
    payload: HousingUpdate,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await housing_service.update(housing_id, payload, user, db)


@router.delete("/{housing_id}", status_code=204)
async def delete_housing(
    housing_id: UUID,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    await housing_service.delete(housing_id, user, db)
