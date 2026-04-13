from pydantic import BaseModel, EmailStr
from uuid import UUID
from app.models.user import Role, VerificationStatus


class UserCreate(BaseModel):
    clerk_id: str
    email: EmailStr
    first_name: str = "Utilisateur"
    last_name: str = ""
    avatar: str | None = None


class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    bio: str | None = None
    university: str | None = None
    field: str | None = None
    level: str | None = None
    avatar: str | None = None
    matching_preferences: dict | None = None
    push_token: str | None = None


class UserRoleUpdate(BaseModel):
    role: Role


class UserOut(BaseModel):
    id: UUID
    clerk_id: str
    email: str
    first_name: str
    last_name: str
    role: Role
    verification_status: VerificationStatus
    profile_score: float
    avatar: str | None
    phone: str | None
    bio: str | None
    university: str | None
    field: str | None
    level: str | None
    is_admin: bool
    matching_preferences: dict | None

    model_config = {"from_attributes": True}
