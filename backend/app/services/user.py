from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserRoleUpdate


async def get_by_clerk_id(clerk_id: str, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.clerk_id == clerk_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


async def get_or_create(clerk_id: str, email: str, first_name: str, last_name: str, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.clerk_id == clerk_id))
    user = result.scalar_one_or_none()
    if not user:
        user = User(clerk_id=clerk_id, email=email, first_name=first_name, last_name=last_name)
        db.add(user)
        await db.commit()
        await db.refresh(user)
    return user


async def sync(payload: UserCreate, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.clerk_id == payload.clerk_id))
    user = result.scalar_one_or_none()
    if user:
        return user
    user = User(**payload.model_dump())
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def update(user: User, payload: UserUpdate, db: AsyncSession) -> User:
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return user


async def update_role(user: User, payload: UserRoleUpdate, db: AsyncSession) -> User:
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    return user
