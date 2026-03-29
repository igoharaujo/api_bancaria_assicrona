from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.schemas.transaction import StatementResponse, TransactionCreate, TransactionResponse
from app.services import account as account_service
from app.services import transaction as transaction_service
from app.services.auth import get_current_user

router = APIRouter(
    prefix="/accounts/{account_id}/transactions",
    tags=["Transações"],
)


@router.post(
    "/deposit",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar depósito",
    description="Deposita um valor positivo na conta especificada. Atualiza o saldo imediatamente.",
)
async def deposit(
    account_id: int,
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    account = await account_service.get_account(db, account_id, current_user)
    return await transaction_service.deposit(db, account, data)


@router.post(
    "/withdrawal",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Realizar saque",
    description=(
        "Saca um valor da conta. Retorna erro 422 se o saldo for insuficiente. "
        "Apenas valores positivos são aceitos."
    ),
)
async def withdrawal(
    account_id: int,
    data: TransactionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    account = await account_service.get_account(db, account_id, current_user)
    return await transaction_service.withdrawal(db, account, data)


@router.get(
    "/statement",
    response_model=StatementResponse,
    summary="Consultar extrato",
    description=(
        "Retorna o extrato completo da conta com todas as transações em ordem "
        "cronológica decrescente, além do saldo atual."
    ),
)
async def get_statement(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    account = await account_service.get_account(db, account_id, current_user)
    return await transaction_service.get_statement(db, account)
