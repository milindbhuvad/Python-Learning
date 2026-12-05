from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories import product_repository

def purchase_product(
    db: Session,
    product_id: int,
    quantity: int
):
    # 1. Fetch product
    product = product_repository.get_product_by_id(
        db, product_id
    )

    # 2. Check product exists
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    # 3. Check quantity
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )

    # 4. Check stock
    if product.quantity < quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    # 5. Calculate total
    total_price = product.price * quantity

    # 6. Update stock
    product_repository.update_product_quantity(
        db,
        product,
        product.quantity - quantity
    )

    return {
        "message": "Purchase successful",
        "product_name": product.name,
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": product.quantity
    }