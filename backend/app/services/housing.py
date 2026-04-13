from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status
from uuid import UUID
from app.models.housing import Housing
from app.models.user import User
from app.schemas.housing import HousingCreate, HousingUpdate


async def list_housing(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 10,
    type: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    furnished: bool | None = None,
    location: str | None = None,
) -> list[Housing]:
    query = select(Housing).options(selectinload(Housing.owner)).where(Housing.is_available == True)
    if type:
        query = query.where(Housing.type == type)
    if min_price is not None:
        query = query.where(Housing.price >= min_price)
    if max_price is not None:
        query = query.where(Housing.price <= max_price)
    if furnished is not None:
        query = query.where(Housing.furnished == furnished)
    if location:
        query = query.where(Housing.location.ilike(f"%{location}%"))
    result = await db.execute(query.order_by(Housing.created_at.desc()).offset(skip).limit(limit))
    return result.scalars().all()


async def get_by_id(housing_id: UUID, db: AsyncSession) -> Housing:
    result = await db.execute(
        select(Housing).options(selectinload(Housing.owner)).where(Housing.id == housing_id)
    )
    housing = result.scalar_one_or_none()
    if not housing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Housing not found")
    return housing


async def create(payload: HousingCreate, owner: User, db: AsyncSession) -> Housing:
    housing = Housing(owner_id=owner.id, **payload.model_dump())
    db.add(housing)
    await db.commit()
    result = await db.execute(
        select(Housing).options(selectinload(Housing.owner)).where(Housing.id == housing.id)
    )
    return result.scalar_one()


async def update(housing_id: UUID, payload: HousingUpdate, user: User, db: AsyncSession) -> Housing:
    result = await db.execute(select(Housing).where(Housing.id == housing_id))
    housing = result.scalar_one_or_none()
    if not housing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Housing not found")
    if housing.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your listing")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(housing, field, value)
    await db.commit()
    result = await db.execute(
        select(Housing).options(selectinload(Housing.owner)).where(Housing.id == housing_id)
    )
    return result.scalar_one()


async def delete(housing_id: UUID, user: User, db: AsyncSession) -> None:
    result = await db.execute(select(Housing).where(Housing.id == housing_id))
    housing = result.scalar_one_or_none()
    if not housing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Housing not found")
    if housing.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your listing")
    await db.delete(housing)
    await db.commit()
