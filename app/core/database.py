from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    """Dependency que fornece uma sessão de banco de dados por requisição."""
    async with AsyncSessionLocal() as session:
        yield session


async def create_tables() -> None:
    """Cria todas as tabelas no banco de dados na inicialização da aplicação."""
    # Importações necessárias para o metadata reconhecer os modelos
    from app.models import account, transaction, user  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
