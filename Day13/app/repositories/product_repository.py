from sqlalchemy.orm import Session
from app.models.product import Product

def get_product_by_id(db: Session, product_id: int):
    return db.query(Product).filter(
        Product.id == product_id
    ).first()

def update_product_quantity(
    db: Session,
    product: Product,
    quantity: int
):
    product.quantity = quantity

    db.commit()
    db.refresh(product)

    return product