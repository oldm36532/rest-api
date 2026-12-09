from app.models import Orders,Users,Products
from app.schemas import OrderCreate, OrderOut, OrderUpdate, ProductOut, UserOut,UserCreate
from fastapi import Depends, FastAPI, HTTPException, status, Query
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db,Base,engine
from app.auth import verify_password,create_access_token,decode_access_token,hash_password
from typing import Optional
from app import models
app = FastAPI(title="Secure Orders API")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
Base.metadata.create_all(bind=engine)

@app.post("/register",response_model=UserOut,status_code=201)
def create_user(payload:UserCreate,db: Session = Depends(get_db)):
    existing_user = db.query(Users).filter(Users.email == payload.email).first()
    if existing_user:
        raise HTTPException(status_code=409, detail="User already registered")
    hashed_pw=hash_password(payload.password)
    new_user = Users(
        full_name=payload.full_name,
        email = payload.email,
        hashed_password = hashed_pw,
        role = "member"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
@app.post("/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(Users).filter(Users.email == form.username).first()
    if user is None or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Users:
    user_id = decode_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.get(Users, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user


@app.get("/me")
def read_me(current_user: Users = Depends(get_current_user)):
    return {"id": current_user.id, "email": current_user.email, "role": current_user.role}

@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate,db: Session = Depends(get_db),current_user:Users = Depends(get_current_user)):
    product= db.query(Products).filter(Products.id == payload.product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    order = Orders(user_id=current_user.id, product_id=product.id, quantity=payload.quantity)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

@app.get("/orders", response_model=list[OrderOut], status_code=200)
def orders(skip: int = 0, limit: int = Query(100,le=100), db: Session = Depends(get_db),current_user:
    Users = Depends(get_current_user),status:Optional[str]=None,product_id:Optional[int] = None,):
    query = db.query(Orders)
    if current_user.role !="admin":
        query= query.filter(Orders.user_id == current_user.id)
    if status:
        query = query.filter(Orders.status == status)
    if product_id is not None:
        query = query.filter(Orders.product_id == product_id)
    orders_list = query.order_by(Orders.product_id).offset(skip).limit(limit).all()
    return orders_list

@app.get("/orders/{order_id}", response_model=OrderOut,status_code=200)
def get_order(
    order_id: int,
    current_user: Users = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = db.get(Orders, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not allowed to view this order")
    return order

@app.patch("/orders/{order_id}", response_model=OrderOut,status_code=200)
def update_order(order_id: int,payload: OrderUpdate,db: Session = Depends(get_db),
                 current_user: Users = Depends(get_current_user),):
    order = db.get(Orders, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not allowed to change this order")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(order, key, value)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order

def require_admin(current_user: Users = Depends(get_current_user)) -> Users:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: int, admin: Users = Depends(require_admin), db: Session = Depends(get_db)):
    order = db.get(Orders, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()

@app.get("/products",response_model=list[ProductOut], status_code=200)
def products_list(current_user: Users = Depends(get_current_user), db: Session = Depends(get_db)):
    products=db.query(Products).all()
    return products

@app.get("/products/{product_id}", response_model=ProductOut, status_code=200)
def get_product(product_id: int, current_user: Users = Depends(get_current_user),db: Session = Depends(get_db)):
    product = db.get(Products, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

