from fastapi import FastAPI, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from auth import get_current_user, get_admin_user, getProductService
from database import get_db
from models import init_db, OrderItems, Orders
from dtos import *
import requests

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="Order Service APIs",
    description="List of all the APIS for Order like Place, Update and Read"
)

init_db()


@app.get("/health", status_code=200)
def health():
    return {"status":"OK From Product API"}


## place create order 


@app.post("/create-order")
def place_order(body:OrderCreate, user:dict = Depends(get_current_user), db:Session = Depends(get_db)):
    # total_price = Column(Float, default=0.0)

    order = Orders(
        user_id = user.get("id"),
        username = user.get("username"),
    )

    db.add(order)
    db.commit()
    db.refresh(order)
    
    items = body.items
    finalItems = []
    totalPrice = 0


    for item in items:
        product = getProductService(item.product_id)
        if not product:
            db.delete(order)
            db.commit()
            raise HTTPException(status_code=400, detail="Please provide the correct product")

        if product.get("stock") < item.quantity:
            db.delete(order)
            db.commit()
            raise HTTPException(status_code=400, detail="Stock not available")

        price = product.get("price") * item.quantity
        pro = {
            "product_id": item.product_id,
            "product_name": product.get("title"),
            "quantity": item.quantity,
            "price":price,
            "order_id":order.id
        }
        totalPrice += price
        ord = OrderItems(**pro)
        finalItems.append(ord)

    db.add_all(finalItems)
    order.total_price = totalPrice

    db.commit()
    db.refresh(order)

    return {"status":"Done", "order": order}



@app.get("/get_orders")
def get_order(user:dict = Depends(get_current_user), db:Session = Depends(get_db)):
    uId = user.get("id")
    orders = db.query(Orders).filter(Orders.user_id == uId).all()
    return orders