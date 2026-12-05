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