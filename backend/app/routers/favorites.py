from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import favorites as fav_service, user as user_service
from app.schemas.favorites import FavoriteOut

router = APIRouter(prefix="/favorites", tags=["favorites"])


@router.get("", response_model=list[FavoriteOut])
async def get_favorites(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await fav_service.get_favorites(user, db)


@router.post("/{housing_id}", response_model=FavoriteOut, status_code=201)
async def add_favorite(housing_id: UUID, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await fav_service.add(housing_id, user, db)


@router.delete("/{housing_id}", status_code=204)
async def remove_favorite(housing_id: UUID, clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    await fav_service.remove(housing_id, user, db)
