# Day 12 – FastAPI Project Structure & Clean Architecture

## Goal

Organize your existing FastAPI + MySQL + SQLAlchemy CRUD application into separate layers:

- **Router:** handles HTTP requests and responses.
- **Service:** contains application and business logic.
- **Repository:** performs database operations.
- **Model:** represents database tables using SQLAlchemy.
- **Schema:** validates request data and defines response data using Pydantic.
- **Database:** configures SQLAlchemy and provides database sessions.

> This lesson does not use Docker. Continue with your existing working MySQL connection settings.

## 1. Project structure

Create this structure inside `D:\Python-Learning`:

```text
Python-Learning/
└── app/
    ├── __init__.py
    ├── main.py
    ├── core/
    │   ├── __init__.py
    │   └── config.py
    ├── database/
    │   ├── __init__.py
    │   └── database.py
    ├── models/
    │   ├── __init__.py
    │   └── product.py
    ├── schemas/
    │   ├── __init__.py
    │   └── product.py
    ├── repositories/
    │   ├── __init__.py
    │   └── product_repository.py
    ├── services/
    │   ├── __init__.py
    │   └── product_service.py
    └── routers/
        ├── __init__.py
        └── product_router.py
```

Create empty `__init__.py` files in the package folders.

## 2. Database configuration

**File:** `app/database/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Keep the connection details that already work in your environment.
DATABASE_URL = (
    "mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3309/python_fastapi_db"
)

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Replace `YOUR_PASSWORD` with your MySQL password. If your host, port, username, or database name differs, retain your known working connection string.

## 3. SQLAlchemy Product model

**File:** `app/models/product.py`

```python
from sqlalchemy import Column, Integer, String, Float
from app.database.database import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=0)
```

The model maps the Python class to the MySQL `products` table. Make sure its columns match your existing table.

## 4. Pydantic Product schemas

**File:** `app/schemas/product.py`

```python
from pydantic import BaseModel, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    price: float = Field(gt=0)
    quantity: int = Field(ge=0)


class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    quantity: int

    model_config = {
        "from_attributes": True
    }
```

- `ProductCreate` validates incoming request data.
- `ProductResponse` defines the fields returned by the API.
- `from_attributes=True` allows Pydantic to read values from SQLAlchemy model objects.

## 5. Product repository

**File:** `app/repositories/product_repository.py`

```python
from sqlalchemy.orm import Session
from app.models.product import Product
from app.schemas.product import ProductCreate


def create_product(db: Session, product: ProductCreate):
    db_product = Product(
        name=product.name,
        price=product.price,
        quantity=product.quantity
    )

    db.add(db_product)
    db.commit()
    db.refresh(db_product)

    return db_product


def get_all_products(db: Session):
    return db.query(Product).all()


def get_product_by_id(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.id == product_id
    ).first()


def delete_product(db: Session, product_id: int):
    product = get_product_by_id(db, product_id)

    if product:
        db.delete(product)
        db.commit()

    return product
```

The repository is responsible for database queries and persistence. It does not decide how the API should respond when a product is missing.

## 6. Product service

**File:** `app/services/product_service.py`

```python
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories import product_repository
from app.schemas.product import ProductCreate


def create_product(db: Session, product: ProductCreate):
    return product_repository.create_product(db, product)


def get_all_products(db: Session):
    return product_repository.get_all_products(db)


def get_product(db: Session, product_id: int):
    product = product_repository.get_product_by_id(
        db, product_id
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


def delete_product(db: Session, product_id: int):
    product = product_repository.delete_product(
        db, product_id
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {"message": "Product deleted successfully"}
```

The service coordinates application rules and repository calls. In this example, it raises HTTP 404 when a requested product does not exist.

## 7. Product API router

**File:** `app/routers/product_router.py`

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.product import ProductCreate, ProductResponse
from app.services import product_service

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.post("/", response_model=ProductResponse)
def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    return product_service.create_product(db, product)


@router.get("/", response_model=list[ProductResponse])
def get_products(db: Session = Depends(get_db)):
    return product_service.get_all_products(db)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return product_service.get_product(db, product_id)


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    return product_service.delete_product(db, product_id)
```

The router defines the HTTP endpoints and delegates work to the service layer.

## 8. Main application

**File:** `app/main.py`

```python
from fastapi import FastAPI
from app.routers import product_router

app = FastAPI(
    title="Python Learning API",
    version="1.0.0"
)

app.include_router(product_router.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Python FastAPI Clean Architecture"
    }
```

## 9. Run the application

Open PowerShell:

```powershell
cd D:\Python-Learning
```

Activate your existing virtual environment if it is not already active:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies if needed:

```powershell
pip install fastapi uvicorn sqlalchemy pymysql
```

Run the application from the project root:

```powershell
uvicorn app.main:app --reload
```

Open Swagger UI:

- http://127.0.0.1:8000/docs

## 10. Test the API in Swagger

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Check the application |
| POST | `/products/` | Create a product |
| GET | `/products/` | Get all products |
| GET | `/products/{product_id}` | Get a product by ID |
| DELETE | `/products/{product_id}` | Delete a product |

### Example POST request

```json
{
  "name": "Keyboard",
  "price": 1200,
  "quantity": 5
}
```

### Expected validation behavior

- A name shorter than 2 characters should fail validation.
- A price of `0` or less should fail validation.
- A negative quantity should fail validation.
- Requesting a product ID that does not exist should return HTTP 404.

> This lesson implements create, read, and delete endpoints. Add update (PUT) as a follow-up exercise.

## 11. Laravel comparison

| FastAPI component | Laravel equivalent |
|---|---|
| `routers/` | `routes/api.php` |
| `schemas/` | Form Requests and API Resources (closest equivalents) |
| `models/` | Eloquent Models |
| `repositories/` | Repository classes |
| `services/` | Service classes |
| `database.py` | Database connection/configuration |

The separation is conceptually similar, although FastAPI and Laravel have different built-in conventions.

## 12. Key concepts

### Router
Receives the HTTP request, reads path/body parameters, calls the service, and returns the response.

### Service
Contains business rules and coordinates operations.

### Repository
Encapsulates database access, such as selecting, inserting, and deleting records.

### Model
Defines the database table mapping.

### Schema
Validates incoming data and defines the API response shape.

### Why use this structure?

- Easier to maintain as the project grows.
- Business logic is separated from database code.
- Individual layers are easier to test.
- Reusable services and repository methods reduce duplication.
- `main.py` stays small and readable.

## 13. Practice checklist

- [ ] Created the `app` folder structure.
- [ ] Created package `__init__.py` files.
- [ ] Moved the SQLAlchemy connection into `database.py`.
- [ ] Created the Product SQLAlchemy model.
- [ ] Created Product Pydantic schemas.
- [ ] Created the Product repository.
- [ ] Created the Product service.
- [ ] Created the Product router.
- [ ] Registered the router in `main.py`.
- [ ] Started the application successfully.
- [ ] Tested the endpoints in Swagger.
- [ ] Verified validation errors and HTTP 404 behavior.

## 14. Interview question

**Q: Why do we use Service and Repository layers in FastAPI?**

**Simple English answer:**

The Service layer contains business logic, while the Repository layer handles database operations. This separation makes the application easier to maintain, test, and reuse.

**Marathi explanation:**

- **Repository:** Database सोबत काम करते — insert, update, delete आणि select.
- **Service:** Business logic handle करते — उदाहरणार्थ, product उपलब्ध आहे का हे तपासणे.
- **Router:** API request आणि response handle करते.

## Day 12 completion goal

Refactor your existing Product CRUD API into the folder structure above and verify the endpoints in Swagger.

**Next lesson:** Day 13 – Repository and Service Patterns with practical examples.
