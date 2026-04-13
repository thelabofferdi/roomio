from pydantic import BaseModel
from uuid import UUID


class FavoriteOut(BaseModel):
    id: UUID
    user_id: UUID
    housing_id: UUID

    model_config = {"from_attributes": True}
