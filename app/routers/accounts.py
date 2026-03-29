from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User
from app.schemas.account import AccountResponse
from app.services import account as account_service
from app.services.auth import get_current_user

router = APIRouter(prefix="/accounts", tags=["Contas Correntes"])


@router.post(
    "/",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Abrir nova conta corrente",
    description="Cria uma nova conta corrente vinculada ao usuário autenticado, com saldo inicial zerado.",
)
async def create_account(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await account_service.create_account(db, current_user)


@router.get(
    "/",
    response_model=list[AccountResponse],
    summary="Listar minhas contas",
    description="Retorna todas as contas correntes do usuário autenticado.",
)
async def list_accounts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await account_service.list_user_accounts(db, current_user)


@router.get(
    "/{account_id}",
    response_model=AccountResponse,
    summary="Consultar conta por ID",
    description="Retorna os dados de uma conta específica. Apenas o dono da conta pode consultá-la.",
)
async def get_account(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await account_service.get_account(db, account_id, current_user)
