from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status
from uuid import UUID
from app.models.carpools import Carpool, CarpoolStatus
from app.models.user import User
from app.schemas.carpools import CarpoolCreate, CarpoolUpdate


async def list_carpools(db: AsyncSession, skip: int = 0, limit: int = 10) -> list[Carpool]:
    result = await db.execute(
        select(Carpool).options(selectinload(Carpool.driver))
        .where(Carpool.status == CarpoolStatus.ACTIVE)
        .order_by(Carpool.departure_date.asc())
        .offset(skip).limit(limit)
    )
    return result.scalars().all()


async def create(payload: CarpoolCreate, driver: User, db: AsyncSession) -> Carpool:
    carpool = Carpool(driver_id=driver.id, **payload.model_dump())
    db.add(carpool)
    await db.commit()
    result = await db.execute(
        select(Carpool).options(selectinload(Carpool.driver)).where(Carpool.id == carpool.id)
    )
    return result.scalar_one()


async def update(carpool_id: UUID, payload: CarpoolUpdate, user: User, db: AsyncSession) -> Carpool:
    result = await db.execute(select(Carpool).where(Carpool.id == carpool_id))
    carpool = result.scalar_one_or_none()
    if not carpool:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Carpool not found")
    if carpool.driver_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your carpool")
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(carpool, field, value)
    await db.commit()
    result = await db.execute(
        select(Carpool).options(selectinload(Carpool.driver)).where(Carpool.id == carpool_id)
    )
    return result.scalar_one()
