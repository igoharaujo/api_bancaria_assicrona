# API Bancária Assíncrona: Desafio DIO

API RESTful assíncrona construída com **FastAPI** para gerenciamento de contas correntes e transações bancárias, com autenticação via **JWT**.

---

## Visão Geral

Este projeto implementa um sistema bancário simplificado com as seguintes funcionalidades:

- Cadastro e autenticação de usuários com JWT
- Abertura de contas correntes
- Depósitos e saques com validação de saldo
- Extrato completo de transações por conta

---

## Documentação da API (Swagger UI)

### Endpoints disponíveis

![Swagger UI - Endpoints](docs/images/swagger-endpoints.png)

### Schemas

![Swagger UI - Schemas](docs/images/swagger-schemas.png)

> A documentação interativa completa está disponível em `http://localhost:8000/docs` após iniciar o servidor.

---

## Estrutura do Projeto

```
desafio_dio/
├── app/
│   ├── main.py               # Entry point — instância FastAPI, lifespan, middlewares
│   ├── core/
│   │   ├── config.py         # Configurações via pydantic-settings (.env)
│   │   ├── database.py       # Engine assíncrono, sessão, Base ORM
│   │   └── security.py       # Hashing de senha (bcrypt) e JWT
│   ├── models/
│   │   ├── user.py           # Tabela users
│   │   ├── account.py        # Tabela accounts
│   │   └── transaction.py    # Tabela transactions + enum de tipos
│   ├── schemas/
│   │   ├── auth.py           # Token de resposta
│   │   ├── user.py           # UserCreate, UserResponse
│   │   ├── account.py        # AccountResponse
│   │   └── transaction.py    # TransactionCreate, TransactionResponse, StatementResponse
│   ├── services/
│   │   ├── auth.py           # Lógica de autenticação e dependency get_current_user
│   │   ├── account.py        # Criação, busca e listagem de contas
│   │   └── transaction.py    # Depósito, saque e extrato
│   └── routers/
│       ├── auth.py           # POST /auth/register  POST /auth/login
│       ├── accounts.py       # GET/POST /accounts/  GET /accounts/{id}
│       └── transactions.py   # POST /deposit  POST /withdrawal  GET /statement
├── docs/
│   └── images/
├── requirements.txt
└── README.md
```

---

## Pré-requisitos

- Python 3.11+
- pip

---

## Instalação e Execução

```bash
# 1. Clone o repositório
git clone <url-do-repositorio>
cd desafio_dio

# 2. Instale as dependências
pip install -r requirements.txt

# 3. (Opcional) Configure variáveis de ambiente
cp .env.example .env
# Edite .env com sua SECRET_KEY

# 4. Inicie o servidor
uvicorn app.main:app --reload
```

O banco de dados SQLite (`banco.db`) é criado automaticamente na primeira execução.

---

## Variáveis de Ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | `sqlite+aiosqlite:///./banco.db` | URL de conexão com o banco |
| `SECRET_KEY` | *(valor padrão inseguro)* | Chave para assinar os tokens JWT |
| `ALGORITHM` | `HS256` | Algoritmo JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Tempo de expiração do token em minutos |

> **Em produção**, substitua `SECRET_KEY` por um valor gerado com:
> ```bash
> openssl rand -hex 32
> ```

---

## Endpoints

### Autenticação

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| `POST` | `/auth/register` | Cadastrar novo usuário | Não |
| `POST` | `/auth/login` | Obter token JWT | Não |

### Contas Correntes

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| `POST` | `/accounts/` | Abrir nova conta corrente | Sim |
| `GET` | `/accounts/` | Listar minhas contas | Sim |
| `GET` | `/accounts/{account_id}` | Consultar conta por ID | Sim |

### Transações

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| `POST` | `/accounts/{account_id}/transactions/deposit` | Realizar depósito | Sim |
| `POST` | `/accounts/{account_id}/transactions/withdrawal` | Realizar saque | Sim |
| `GET` | `/accounts/{account_id}/transactions/statement` | Consultar extrato | Sim |

---

## Exemplos de Uso

### 1. Cadastrar usuário

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "joao", "email": "joao@email.com", "password": "senha123"}'
```

```json
{
  "id": 1,
  "username": "joao",
  "email": "joao@email.com",
  "created_at": "2026-03-29T21:00:00"
}
```

### 2. Fazer login e obter token

```bash
curl -X POST http://localhost:8000/auth/login \
  -d "username=joao&password=senha123"
```

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Abrir conta corrente

```bash
curl -X POST http://localhost:8000/accounts/ \
  -H "Authorization: Bearer <token>"
```

```json
{
  "id": 1,
  "account_number": "09208-2",
  "balance": 0.0,
  "user_id": 1,
  "created_at": "2026-03-29T21:00:00"
}
```

### 4. Realizar depósito

```bash
curl -X POST http://localhost:8000/accounts/1/transactions/deposit \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 500.00, "description": "Salário"}'
```

```json
{
  "id": 1,
  "account_id": 1,
  "type": "deposit",
  "amount": 500.0,
  "description": "Salário",
  "balance_after": 500.0,
  "created_at": "2026-03-29T21:00:00"
}
```

### 5. Realizar saque

```bash
curl -X POST http://localhost:8000/accounts/1/transactions/withdrawal \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 150.00, "description": "Aluguel"}'
```

### 6. Consultar extrato

```bash
curl http://localhost:8000/accounts/1/transactions/statement \
  -H "Authorization: Bearer <token>"
```

```json
{
  "account_number": "09208-2",
  "current_balance": 350.0,
  "total_transactions": 2,
  "transactions": [
    {
      "id": 2,
      "type": "withdrawal",
      "amount": 150.0,
      "description": "Aluguel",
      "balance_after": 350.0,
      "created_at": "2026-03-29T21:00:00"
    },
    {
      "id": 1,
      "type": "deposit",
      "amount": 500.0,
      "description": "Salário",
      "balance_after": 500.0,
      "created_at": "2026-03-29T21:00:00"
    }
  ]
}
```

---

## Regras de Negócio e Validações

| Regra | Comportamento |
|---|---|
| Valor de depósito/saque ≤ 0 | `422 Unprocessable Entity` |
| Saque com saldo insuficiente | `422` com mensagem detalhada do saldo disponível |
| Token JWT ausente ou expirado | `401 Unauthorized` |
| Acesso a conta de outro usuário | `404 Not Found` |
| Username ou email já cadastrado | `400 Bad Request` |
| Username com menos de 3 caracteres | `422 Unprocessable Entity` |
| Senha com menos de 6 caracteres | `422 Unprocessable Entity` |

---

## Stack Tecnológica

| Tecnologia | Uso |
|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | Framework web assíncrono |
| [SQLAlchemy 2.x](https://docs.sqlalchemy.org/) | ORM com suporte async |
| [aiosqlite](https://github.com/omnilib/aiosqlite) | Driver SQLite assíncrono |
| [Pydantic v2](https://docs.pydantic.dev/) | Validação e serialização de dados |
| [python-jose](https://github.com/mpdavis/python-jose) | Geração e validação de tokens JWT |
| [passlib + bcrypt](https://passlib.readthedocs.io/) | Hash seguro de senhas |
| [Uvicorn](https://www.uvicorn.org/) | Servidor ASGI |

---

## Desenvolvido para

Desafio **API Bancária Assíncrona com FastAPI** — [DIO](https://www.dio.me/)
