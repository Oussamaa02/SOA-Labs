import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, PositiveInt, PositiveFloat
from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from typing import List
from dotenv import load_dotenv

load_dotenv()

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Product model
class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

Base.metadata.create_all(bind=engine)

# Pydantic schemas
class ProductCreate(BaseModel):
    name: str = Field(..., example="Laptop")
    quantity: PositiveInt = Field(..., example=10)
    price: PositiveFloat = Field(..., example=1200.0)

class ProductUpdate(ProductCreate):
    pass

class ProductOut(BaseModel):
    id: int
    name: str
    quantity: int
    price: float

    class Config:
        orm_mode = True

# FastAPI app
app = FastAPI(title="Inventory REST API")

# Dependency
def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

# CRUD endpoints
@app.post("/products", response_model=ProductOut)
def create_product_api(product: ProductCreate):
    session = next(get_session())
    new_product = Product(name=product.name, quantity=product.quantity, price=product.price)
    session.add(new_product)
    session.commit()
    session.refresh(new_product)
    return new_product

@app.get("/products", response_model=List[ProductOut])
def get_products_api():
    session = next(get_session())
    products = session.query(Product).all()
    return products

@app.put("/products/{product_id}", response_model=ProductOut)
def update_product_api(product_id: int, product: ProductUpdate):
    session = next(get_session())
    existing = session.query(Product).filter(Product.id == product_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    existing.name = product.name
    existing.quantity = product.quantity
    existing.price = product.price
    session.commit()
    session.refresh(existing)
    return existing

@app.delete("/products/{product_id}", response_model=dict)
def delete_product_api(product_id: int):
    session = next(get_session())
    existing = session.query(Product).filter(Product.id == product_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    session.delete(existing)
    session.commit()
    return {"detail": "Product deleted successfully"}
