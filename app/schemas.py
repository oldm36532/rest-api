from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderStatus(str, Enum):
    pending = 'pending'
    paid = 'paid'
    cancelled = 'cancelled'
    delivered = 'delivered'
    shipped = 'shipped'

class OrderUpdate(BaseModel):
    quantity: int | None = Field(default=None, gt=0)
    status: OrderStatus



class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    product_id: int
    quantity: int
    status: OrderStatus
    created_at: datetime

class ProductOut(BaseModel):
    id: int
    name:str
    price: float=Field(gt=0)
    stock: int=Field(gt=0)
    category: str
    description: str
    model_config = ConfigDict(from_attributes=True)

class UserRoles(str, Enum):
    admin = "admin"
    member = "member"
    customer = "customer"

class UserOut(BaseModel):
     model_config = ConfigDict(from_attributes=True)
     id: int
     email: str
     role: UserRoles

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
