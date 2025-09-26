import os
from spyne import Application, rpc, ServiceBase, Integer, Unicode, Float
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from sqlalchemy import Column, Integer as SAInteger, String, Float as SAFloat, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from wsgiref.simple_server import make_server
from dotenv import load_dotenv

load_dotenv()

# --- Database Setup ---
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Product(Base):
    __tablename__ = "products"
    id = Column(SAInteger, primary_key=True, index=True)
    name = Column(String, nullable=False)
    quantity = Column(SAInteger, nullable=False)
    price = Column(SAFloat, nullable=False)

Base.metadata.create_all(bind=engine)

# --- SOAP Service ---
class InventoryService(ServiceBase):

    @rpc(Integer, Unicode, Integer, Float, _returns=Unicode)
    def CreateProduct(ctx, id, name, quantity, price):
        if quantity < 0 or price < 0:
            return "Quantity and price must be non-negative"
        session = SessionLocal()
        existing = session.query(Product).filter(Product.id == id).first()
        if existing:
            session.close()
            return f"Product with ID {id} already exists"
        new_product = Product(id=id, name=name, quantity=quantity, price=price)
        session.add(new_product)
        session.commit()
        session.close()
        return f"Product {name} created successfully"

    @rpc(Integer, _returns=Unicode)
    def GetProduct(ctx, id):
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        session.close()
        if not product:
            return f"Product with ID {id} not found"
        return f"{product.id} | {product.name} | {product.quantity} | {product.price}"

    @rpc(Integer, Unicode, Integer, Float, _returns=Unicode)
    def UpdateProduct(ctx, id, name, quantity, price):
        if quantity < 0 or price < 0:
            return "Quantity and price must be non-negative"
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        if not product:
            session.close()
            return f"Product with ID {id} not found"
        product.name = name
        product.quantity = quantity
        product.price = price
        session.commit()
        session.close()
        return f"Product {id} updated successfully"

    @rpc(Integer, _returns=Unicode)
    def DeleteProduct(ctx, id):
        session = SessionLocal()
        product = session.query(Product).filter(Product.id == id).first()
        if not product:
            session.close()
            return f"Product with ID {id} not found"
        session.delete(product)
        session.commit()
        session.close()
        return f"Product {id} deleted successfully"


# --- SOAP Application ---
soap_app = Application([InventoryService],
                       tns="spyne.inventory.soap",
                       in_protocol=Soap11(validator='lxml'),
                       out_protocol=Soap11()
                      )

wsgi_app = WsgiApplication(soap_app)

if __name__ == "__main__":
    port = 8000
    print(f"SOAP server running on http://localhost:{port}")
    server = make_server('0.0.0.0', port, wsgi_app)
    server.serve_forever()
