from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, func, CheckConstraint, UniqueConstraint,Enum
from sqlalchemy.orm import Mapped, mapped_column
import enum
from app.database import Base

class UserRoles(str,enum.Enum):
    admin = "admin"
    member = "member"
    customer = "customer"

class Users(Base):
    __tablename__ = "users"
    id:Mapped[int] = mapped_column(Integer, primary_key=True)
    email:Mapped[str] = mapped_column(String,nullable=False,unique=True)
    hashed_password:Mapped[str] = mapped_column(String,nullable=False)
    full_name:Mapped[str] = mapped_column(String,nullable=False)
    role:Mapped[UserRoles] = mapped_column(Enum(UserRoles),nullable=False,default=UserRoles.member)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

class Products(Base):
    __tablename__ = "products"
    id:Mapped[int] = mapped_column(Integer, primary_key=True)
    name:Mapped[str] = mapped_column(String,nullable=False)
    category:Mapped[str] = mapped_column(String,nullable=False)
    description:Mapped[str] = mapped_column(String)
    price:Mapped[Decimal] = mapped_column(Numeric(10,2),nullable=False)
    stock:Mapped[int] = mapped_column(Integer,CheckConstraint('stock>0'),nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

class Orders(Base):
    __tablename__ = "orders"
    id:Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id:Mapped[int] = mapped_column(ForeignKey('users.id'),nullable=False)
    product_id:Mapped[int] = mapped_column(ForeignKey('products.id'),nullable=False)
    quantity:Mapped[int] = mapped_column(CheckConstraint('quantity>0'),nullable=False,server_default="1",)
    status:Mapped[str] = mapped_column(String,nullable=False,server_default='pending')
    created_at:Mapped[datetime] = mapped_column(DateTime,nullable=False,server_default=func.now())
    __table_args__ = (UniqueConstraint('user_id','product_id'))



