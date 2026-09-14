# API Service Guidelines - Clean Architecture

This document establishes the architecture standards, project structure, and coding guidelines for the `api` service. All AI agents and developers working on this codebase MUST follow these principles.

---

## 🏛️ Architectural Overview: Clean Architecture

The application is structured into concentric layers based on **Clean Architecture** principles. The core rule is the **Dependency Rule**: *Dependencies must only point inward toward the Domain layer.*

```
       +---------------------------------------------------+
       |                 PRESENTATION                      |
       |             (FastAPI Routers, HTTP)               |
       |   +-------------------------------------------+   |
       |   |               INFRASTRUCTURE              |   |
       |   |      (Database, Repositories, Config)     |   |
       |   |   +-----------------------------------+   |   |
       |   |   |            APPLICATION            |   |   |
       |   |   |        (Use Cases, DTOs)          |   |   |
       |   |   |   +---------------------------+   |   |   |
       |   |   |   |          DOMAIN           |   |   |   |
       |   |   |   |   (Entities, Interfaces)  |   |   |   |
       |   |   |   +---------------------------+   |   |   |
       |   +---|---------------------------------------+   |
       +-------|-------------------------------------------+
```

---

## 📁 Directory Structure

```text
api/
├── AGENTS.md                  # Architecture & Agent Rules (This file)
├── pyproject.toml             # Python dependencies & configuration
├── uv.lock                    # Dependency lock file
├── src/                       # Source code root
│   ├── main.py                # FastAPI app initialization & route assembly
│   │
│   ├── domain/                # Layer 1: Core Domain (Pure Business Logic & Entities)
│   │   ├── models/            # Domain entities and value objects
│   │   ├── exceptions.py      # Domain-specific exceptions
│   │   └── repositories/      # Abstract Repository Interfaces (ABCs / Protocols)
│   │
│   ├── application/           # Layer 2: Application Use Cases
│   │   ├── use_cases/         # Application workflows and business actions
│   │   └── dtos/              # Data Transfer Objects (Pydantic request/response schemas)
│   │
│   ├── infrastructure/        # Layer 3: Frameworks, DB & External Adapters
│   │   ├── database/          # Database connection, ORM models, sessions
│   │   ├── repositories/      # Concrete implementations of Domain Repositories
│   │   └── config.py          # Environment settings (pydantic-settings)
│   │
│   └── presentation/          # Layer 4: Web & Delivery Mechanism
│       ├── api/               # API routers & endpoints (v1, v2, etc.)
│       │   └── v1/            # API Version 1 routes
│       ├── dependencies.py    # FastAPI Dependency Injection provider functions
│       └── middleware/        # Middlewares, CORS, and Exception Handlers
│
└── tests/                     # Unit & Integration Tests
    ├── unit/                  # Unit tests for Domain and Use Cases
    └── integration/           # Integration tests for API routes & Infrastructure
```

---

## 📜 Layer Responsibilities & Rules

### 1. Domain Layer (`src/domain`)
- **Responsibility**: Contains enterprise logic, business entities, and abstract interfaces.
- **Strict Rules**:
  - **Zero External Dependencies**: Must NOT import FastAPI, SQLAlchemy, HTTPX, or any web/database framework.
  - Use pure Python classes, `dataclasses`, or framework-agnostic Pydantic models.
  - Define data access contracts as Abstract Base Classes (`abc.ABC`) or `typing.Protocol` inside `domain/repositories/`.
  - Define custom domain exceptions in `domain/exceptions.py`.

### 2. Application Layer (`src/application`)
- **Responsibility**: Orchestrates domain objects to execute specific application use cases.
- **Strict Rules**:
  - Contains **Use Cases** (interactors) and **DTOs** (Data Transfer Objects).
  - Depends ONLY on the **Domain Layer**.
  - Receives repository interfaces via Dependency Injection in Use Case constructors.
  - Does NOT handle HTTP requests, status codes, or database sessions.

### 3. Infrastructure Layer (`src/infrastructure`)
- **Responsibility**: Implements repository interfaces, manages DB connections, ORM models, and external APIs.
- **Strict Rules**:
  - Implements abstract interfaces declared in `domain/repositories/`.
  - Maps database ORM models / external data to Domain Entities.
  - Handles configuration loading using `pydantic-settings`.

### 4. Presentation Layer (`src/presentation`)
- **Responsibility**: Delivery layer handling HTTP requests, routing, serialization, and status codes.
- **Strict Rules**:
  - FastAPI routers (`src/presentation/api/`) call Application Use Cases.
  - Uses `src/presentation/dependencies.py` to instantiate and inject infrastructure implementations into use cases.
  - Catches domain exceptions and maps them to standard HTTP status codes (e.g., `404 Not Found`, `400 Bad Request`).

---

## 🛠️ Development Commands

```bash
# Run development server
uv run fastapi dev src/main.py

# Add a runtime package
uv add <package-name>

# Add a development package
uv add --dev <package-name>

# Run tests
uv run pytest
```

---

## 🎯 Code Example Workflow

### 1. Domain Repository Interface (`src/domain/repositories/product.py`)
```python
from abc import ABC, abstractmethod
from src.domain.models.product import Product

class ProductRepositoryInterface(ABC):
    @abstractmethod
    async def get_by_id(self, product_id: str) -> Product | None:
        pass
```

### 2. Use Case (`src/application/use_cases/get_product.py`)
```python
from src.domain.repositories.product import ProductRepositoryInterface
from src.domain.exceptions import ProductNotFoundException

class GetProductUseCase:
    def __init__(self, repository: ProductRepositoryInterface):
        self.repository = repository

    async def execute(self, product_id: str):
        product = await self.repository.get_by_id(product_id)
        if not product:
            raise ProductNotFoundException(f"Product {product_id} not found")
        return product
```

### 3. Presentation Route (`src/presentation/api/v1/products.py`)
```python
from fastapi import APIRouter, Depends, HTTPException
from src.presentation.dependencies import get_product_use_case
from src.application.use_cases.get_product import GetProductUseCase
from src.domain.exceptions import ProductNotFoundException

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/{product_id}")
async def get_product(
    product_id: str,
    use_case: GetProductUseCase = Depends(get_product_use_case)
):
    try:
        return await use_case.execute(product_id)
    except ProductNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))
```
