from fastapi import FastAPI, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from auth import get_current_user, get_admin_user
from database import get_db
from models import init_db, Products
from dtos import *

from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="Product Service APIs",
    description="List of all the APIS for Product like Create, Update and Delete"
)

init_db()


@app.get("/health", status_code=200)
def health():
    return {"status":"OK From Product API"}



@app.post("/create", response_model=ProductResponseDTO)
def create_new_product( body:CreateProductDTO, user:dict = Depends(get_admin_user), db:Session = Depends(get_db)):
    product = Products(
        title = body.title,
        description = body.description,
        price = body.price,
        stock = body.stock,
        is_active = body.is_active,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product

@app.get("/all", response_model=list[ProductResponseDTO])
def get_all(db:Session = Depends(get_db)):
    products = db.query(Products).all()
    return products


@app.get("/one/{pId}", response_model=ProductResponseDTO)
def get_one_product(pId:int, db:Session = Depends(get_db)):
    product = db.query(Products).filter(Products.id == pId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product Id is incorrect")
    return product



@app.post("/update", response_model=ProductResponseDTO)
def create_new_product( body:UpdateProductDTO, user:dict = Depends(get_admin_user), db:Session = Depends(get_db)):
    
    product = db.query(Products).filter(Products.id == body.id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product Id is incorrect")

    if body.title:
        product.title = body.title

    if body.price:
        product.price = body.price
    
    db.commit()
    db.refresh(product)

    return product


@app.delete("/delete/{pId}", response_model=dict)
def get_one_product(pId:int, user:dict = Depends(get_admin_user), db:Session = Depends(get_db)):
    product = db.query(Products).filter(Products.id == pId).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product Id is incorrect")

    db.delete(product)
    db.commit()

    return {"message":"Producted Deleted Successfully..."}
