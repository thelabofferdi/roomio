from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class NotificationOut(BaseModel):
    id: UUID
    user_id: UUID
    title: str
    body: str
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}
