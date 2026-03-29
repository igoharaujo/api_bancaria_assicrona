from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.account import Account
from app.models.transaction import Transaction, TransactionType
from app.schemas.transaction import StatementResponse, TransactionCreate, TransactionResponse


async def deposit(
    db: AsyncSession, account: Account, data: TransactionCreate
) -> Transaction:
    """Registra um depósito na conta e atualiza o saldo."""
    account.balance = round(account.balance + data.amount, 2)

    transaction = Transaction(
        account_id=account.id,
        type=TransactionType.DEPOSIT,
        amount=data.amount,
        description=data.description,
        balance_after=account.balance,
    )
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def withdrawal(
    db: AsyncSession, account: Account, data: TransactionCreate
) -> Transaction:
    """Registra um saque na conta, validando saldo suficiente."""
    if account.balance < data.amount:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Saldo insuficiente. Saldo atual: R$ {account.balance:.2f}, "
                f"valor solicitado: R$ {data.amount:.2f}"
            ),
        )

    account.balance = round(account.balance - data.amount, 2)

    transaction = Transaction(
        account_id=account.id,
        type=TransactionType.WITHDRAWAL,
        amount=data.amount,
        description=data.description,
        balance_after=account.balance,
    )
    db.add(transaction)
    await db.commit()
    await db.refresh(transaction)
    return transaction


async def get_statement(db: AsyncSession, account: Account) -> StatementResponse:
    """Retorna o extrato completo da conta com todas as transações."""
    result = await db.execute(
        select(Transaction)
        .where(Transaction.account_id == account.id)
        .order_by(Transaction.created_at.desc())
    )
    transactions = list(result.scalars().all())

    return StatementResponse(
        account_number=account.account_number,
        current_balance=account.balance,
        total_transactions=len(transactions),
        transactions=[TransactionResponse.model_validate(t) for t in transactions],
    )
