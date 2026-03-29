from datetime import datetime

from pydantic import BaseModel, field_validator

from app.models.transaction import TransactionType


class TransactionCreate(BaseModel):
    amount: float
    description: str | None = None

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("O valor da transação deve ser positivo")
        return round(v, 2)


class TransactionResponse(BaseModel):
    id: int
    account_id: int
    type: TransactionType
    amount: float
    description: str | None
    balance_after: float
    created_at: datetime

    model_config = {"from_attributes": True}


class StatementResponse(BaseModel):
    account_number: str
    current_balance: float
    total_transactions: int
    transactions: list[TransactionResponse]
