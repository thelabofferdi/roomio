from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.auth import get_clerk_id
from app.services import user as user_service
from app.schemas.user import UserCreate, UserUpdate, UserRoleUpdate, UserOut

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/sync", response_model=UserOut)
async def sync_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    return await user_service.sync(payload, db)


@router.get("/me", response_model=UserOut)
async def get_me(clerk_id: str = Depends(get_clerk_id), db: AsyncSession = Depends(get_db)):
    return await user_service.get_by_clerk_id(clerk_id, db)


@router.patch("/me", response_model=UserOut)
async def update_me(
    payload: UserUpdate,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await user_service.update(user, payload, db)


@router.patch("/me/role", response_model=UserOut)
async def update_role(
    payload: UserRoleUpdate,
    clerk_id: str = Depends(get_clerk_id),
    db: AsyncSession = Depends(get_db),
):
    user = await user_service.get_by_clerk_id(clerk_id, db)
    return await user_service.update_role(user, payload, db)
