import random
import string

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account
from app.models.user import User


def _generate_account_number() -> str:
    """Gera um número de conta com formato XXXXX-X."""
    digits = "".join(random.choices(string.digits, k=5))
    check = random.choice(string.digits)
    return f"{digits}-{check}"


async def create_account(db: AsyncSession, user: User) -> Account:
    """Cria uma nova conta corrente para o usuário."""
    # Garante unicidade do número de conta
    while True:
        account_number = _generate_account_number()
        result = await db.execute(
            select(Account).where(Account.account_number == account_number)
        )
        if result.scalar_one_or_none() is None:
            break

    account = Account(account_number=account_number, user_id=user.id, balance=0.0)
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


async def get_account(db: AsyncSession, account_id: int, user: User) -> Account:
    """Busca uma conta pelo ID, validando que pertence ao usuário autenticado."""
    result = await db.execute(
        select(Account).where(Account.id == account_id, Account.user_id == user.id)
    )
    account = result.scalar_one_or_none()
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Conta {account_id} não encontrada",
        )
    return account


async def list_user_accounts(db: AsyncSession, user: User) -> list[Account]:
    """Retorna todas as contas do usuário autenticado."""
    result = await db.execute(select(Account).where(Account.user_id == user.id))
    return list(result.scalars().all())
