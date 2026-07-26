from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from database.session import create_db_and_tables, get_session
from models import (Product, ProductCreate, ProductUpdate, Supplier, SupplierCreate, SupplierUpdate, StockAdjustment,)

app = FastAPI(
    title="Beckham's TechVault Inventory API",
    version="1.0.0"
)


@app.on_event("startup")
def startup():
    create_db_and_tables()

# PRODUCT CRUD
@app.post("/products", response_model=Product, status_code=201)
def create_product(product: ProductCreate, session: Session = Depends(get_session)):
    existing = session.exec(
        select(Product).where(Product.sku == product.sku)
    ).first()
    if existing:
        raise HTTPException(409, "SKU already exists")
    if product.supplier_id:
        supplier = session.get(Supplier, product.supplier_id)
        if not supplier:
            raise HTTPException(404, "Supplier not found")

    db_product = Product(**product.model_dump())
    session.add(db_product)
    session.commit()
    session.refresh(db_product)
    return db_product

@app.get("/products", response_model=List[Product])
def list_products(skip: int = 0, limit: int = 10, category: Optional[str] = None, brand: Optional[str] = None, session: Session = Depends(get_session)):

    query = select(Product)
    if category:
        query = query.where(Product.category == category)
    if brand:
        query = query.where(Product.brand == brand)
    return session.exec(
        query.offset(skip).limit(limit)
    ).all()

@app.get("/products/search", response_model=List[Product])
def search_products(q: str, session: Session = Depends(get_session)):
    query = select(Product).where(
        Product.name.contains(q) | Product.description.contains(q))
    return session.exec(query).all()
    

@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    return product

@app.patch("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product_update: ProductUpdate, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    updates = product_update.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(product, key, value)
    product.updated_at = datetime.utcnow()
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int, session: Session = Depends(get_session)):
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    session.delete(product)
    session.commit()
    return None

# SUPPLIER CRUD

@app.post("/suppliers", response_model=Supplier, status_code=201)
def create_supplier(supplier: SupplierCreate, session: Session = Depends(get_session)):
    existing = session.exec(
        select(Supplier).where(
            Supplier.email == supplier.email)
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Supplier email already exists.")
    db_supplier = Supplier(**supplier.model_dump())
    session.add(db_supplier)
    session.commit()
    session.refresh(db_supplier)
    return db_supplier

@app.get("/suppliers", response_model=List[Supplier])
def list_suppliers(session: Session = Depends(get_session)):
    return session.exec(select(Supplier)).all()

@app.get("/suppliers/{supplier_id}", response_model=Supplier)
def get_supplier(supplier_id: int, session: Session = Depends(get_session)):
    supplier = session.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(404, "Supplier not found")
    return supplier

@app.patch("/suppliers/{supplier_id}", response_model=Supplier)
def update_supplier(supplier_id: int, supplier_update: SupplierUpdate, session: Session = Depends(get_session)):
    supplier = session.get(Supplier, supplier_id)
    if not supplier:
        raise HTTPException(404, "Supplier not found")
    updates = supplier_update.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(supplier, key, value)
    session.add(supplier)
    session.commit()
    session.refresh(supplier)
    return supplier


@app.delete("/suppliers/{supplier_id}", status_code=204)
def delete_supplier(
    supplier_id: int,
    session: Session = Depends(get_session)
):
    supplier = session.get(Supplier, supplier_id)

    if not supplier:
        raise HTTPException(
            status_code=404,
            detail="Supplier not found"
        )

    session.delete(supplier)
    session.commit()

    return None

# BULK PRICE UPDATE

@app.patch("/products/bulk-update")
def bulk_update_price(category: str, discount_percent: float, session: Session = Depends(get_session)):
    if discount_percent <= 0 or discount_percent > 100:
        raise HTTPException(400, "Discount percentage must be between 0 and 100.")

    products = session.exec(
        select(Product).where(
            Product.category == category
        )
    ).all()

    if not products:
        raise HTTPException(404, "No products found in this category.")
    updated = 0
    skipped = 0
    for product in products:
        new_price = product.price * (1 - discount_percent / 100)
        if new_price < 100:
            skipped += 1
            continue
        product.price = round(new_price, 2)
        product.updated_at = datetime.utcnow()
        session.add(product)
        updated += 1
    session.commit()
    return {
        "message": "Bulk update completed.",
        "updated_products": updated,
        "skipped_products": skipped,
        "discount_percent": discount_percent
    }

# STOCK ADJUSTMENT

@app.patch("/products/adjust-stock")
def adjust_stock(adjustments: List[StockAdjustment], session: Session = Depends(get_session)):
    successful = []
    failed = []
    for adjustment in adjustments:
        product = session.get(Product, adjustment.product_id)
        if not product:
            failed.append({
                "product_id": adjustment.product_id,
                "reason": "Product not found"
            })
            continue
        new_stock = (product.stock + adjustment.quantity_to_add)
        if new_stock > 5000:
            failed.append({
                "product_id": adjustment.product_id,
                "reason": "Maximum stock limit exceeded."
            })
            continue
        product.stock = new_stock
        product.updated_at = datetime.utcnow()
        session.add(product)
        successful.append({
            "product_id": product.id,
            "new_stock": product.stock
        })

    session.commit()
    return {
        "successful_updates": successful,
        "failed_updates": failed
    }
