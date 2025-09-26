import os
from sqlalchemy import Column, Integer, String, Float, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLineEdit, QLabel, QMessageBox
)
import sys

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

# CRUD Operations
def create_product(name: str, quantity: int, price: float):
    if quantity < 0 or price < 0:
        raise ValueError("Quantity and price must be non-negative")
    session = SessionLocal()
    new_product = Product(name=name, quantity=quantity, price=price)
    session.add(new_product)
    session.commit()
    session.refresh(new_product)
    session.close()
    return new_product

def get_products():
    session = SessionLocal()
    products = session.query(Product).all()
    session.close()
    return products

def update_product(product_id: int, name: str, quantity: int, price: float):
    session = SessionLocal()
    product = session.query(Product).filter(Product.id == product_id).first()
    if not product:
        session.close()
        raise ValueError("Product not found")
    if quantity < 0 or price < 0:
        session.close()
        raise ValueError("Quantity and price must be non-negative")
    product.name = name
    product.quantity = quantity
    product.price = price
    session.commit()
    session.close()
    return product

def delete_product(product_id: int):
    session = SessionLocal()
    product = session.query(Product).filter(Product.id == product_id).first()
    if not product:
        session.close()
        raise ValueError("Product not found")
    session.delete(product)
    session.commit()
    session.close()


# PyQt5 GUI
class InventoryApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Monolithic Inventory Manager")
        self.layout = QVBoxLayout()

        # Input fields
        self.id_input = QLineEdit(self)
        self.id_input.setPlaceholderText("Product ID (for Update/Delete)")

        self.name_input = QLineEdit(self)
        self.name_input.setPlaceholderText("Product Name")

        self.quantity_input = QLineEdit(self)
        self.quantity_input.setPlaceholderText("Quantity")

        self.price_input = QLineEdit(self)
        self.price_input.setPlaceholderText("Price")

        # Buttons
        self.add_button = QPushButton("Add Product")
        self.add_button.clicked.connect(self.add_product)

        self.update_button = QPushButton("Update Product")
        self.update_button.clicked.connect(self.update_product_gui)

        self.delete_button = QPushButton("Delete Product")
        self.delete_button.clicked.connect(self.delete_product_gui)

        self.list_button = QPushButton("List Products")
        self.list_button.clicked.connect(self.list_products)

        # Layout
        self.layout.addWidget(QLabel("Add / Manage Products"))
        self.layout.addWidget(self.id_input)
        self.layout.addWidget(self.name_input)
        self.layout.addWidget(self.quantity_input)
        self.layout.addWidget(self.price_input)
        self.layout.addWidget(self.add_button)
        self.layout.addWidget(self.update_button)
        self.layout.addWidget(self.delete_button)
        self.layout.addWidget(self.list_button)

        self.setLayout(self.layout)

    def add_product(self):
        try:
            name = self.name_input.text()
            quantity = int(self.quantity_input.text())
            price = float(self.price_input.text())
            create_product(name, quantity, price)
            QMessageBox.information(self, "Success", "Product added successfully!")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def update_product_gui(self):
        try:
            product_id = int(self.id_input.text())
            name = self.name_input.text()
            quantity = int(self.quantity_input.text())
            price = float(self.price_input.text())
            update_product(product_id, name, quantity, price)
            QMessageBox.information(self, "Success", "Product updated successfully!")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def delete_product_gui(self):
        try:
            product_id = int(self.id_input.text())
            delete_product(product_id)
            QMessageBox.information(self, "Success", "Product deleted successfully!")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def list_products(self):
        products = get_products()
        msg = "\n".join([f"{p.id} | {p.name} | {p.quantity} | {p.price}" for p in products])
        QMessageBox.information(self, "Products", msg if msg else "No products available")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InventoryApp()
    window.show()
    sys.exit(app.exec_())
