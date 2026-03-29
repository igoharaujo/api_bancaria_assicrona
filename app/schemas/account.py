from datetime import datetime

from pydantic import BaseModel


class AccountResponse(BaseModel):
    id: int
    account_number: str
    balance: float
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
