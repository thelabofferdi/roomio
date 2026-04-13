from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from uuid import UUID
from app.models.favorites import Favorite
from app.models.user import User


async def get_favorites(user: User, db: AsyncSession) -> list[Favorite]:
    result = await db.execute(select(Favorite).where(Favorite.user_id == user.id))
    return result.scalars().all()


async def add(housing_id: UUID, user: User, db: AsyncSession) -> Favorite:
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user.id, Favorite.housing_id == housing_id)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already in favorites")
    fav = Favorite(user_id=user.id, housing_id=housing_id)
    db.add(fav)
    await db.commit()
    await db.refresh(fav)
    return fav


async def remove(housing_id: UUID, user: User, db: AsyncSession) -> None:
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user.id, Favorite.housing_id == housing_id)
    )
    fav = result.scalar_one_or_none()
    if not fav:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Favorite not found")
    await db.delete(fav)
    await db.commit()
