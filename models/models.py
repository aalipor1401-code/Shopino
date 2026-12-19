from sqlalchemy import String, Integer, Text, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from database.db import Base
class Product(Base):
    __tablename__='products'
    id:Mapped[int]=mapped_column(primary_key=True)
    name:Mapped[str]=mapped_column(String(160))
    category:Mapped[str]=mapped_column(String(100),index=True)
    description:Mapped[str]=mapped_column(Text,default='')
    price:Mapped[int]=mapped_column(Integer,default=0)
    stock:Mapped[int]=mapped_column(Integer,default=0)
    image_url:Mapped[str]=mapped_column(String(500),default='')
    active:Mapped[bool]=mapped_column(Boolean,default=True)
class Order(Base):
    __tablename__='orders'
    id:Mapped[int]=mapped_column(primary_key=True)
    tracking_code:Mapped[str]=mapped_column(String(30),unique=True,index=True)
    telegram_id:Mapped[str]=mapped_column(String(40),index=True)
    customer_name:Mapped[str]=mapped_column(String(160))
    phone:Mapped[str]=mapped_column(String(40))
    address:Mapped[str]=mapped_column(Text,default='')
    notes:Mapped[str]=mapped_column(Text,default='')
    order_type:Mapped[str]=mapped_column(String(40),default='')
    payment_method:Mapped[str]=mapped_column(String(40),default='دمو')
    total:Mapped[int]=mapped_column(Integer,default=0)
    status:Mapped[str]=mapped_column(String(60),default='ثبت‌شده')
    demo:Mapped[bool]=mapped_column(Boolean,default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
    items:Mapped[list['OrderItem']]=relationship(back_populates='order',cascade='all, delete-orphan')
class OrderItem(Base):
    __tablename__='order_items'
    id:Mapped[int]=mapped_column(primary_key=True)
    order_id:Mapped[int]=mapped_column(ForeignKey('orders.id'))
    product_name:Mapped[str]=mapped_column(String(160))
    quantity:Mapped[int]=mapped_column(Integer)
    unit_price:Mapped[int]=mapped_column(Integer)
    extras:Mapped[str]=mapped_column(String(300),default='')
    order:Mapped[Order]=relationship(back_populates='items')

class AdminUser(Base):
    __tablename__='admin_users'
    id:Mapped[int]=mapped_column(primary_key=True)
    username:Mapped[str]=mapped_column(String(100),unique=True,index=True)
    password_hash:Mapped[str]=mapped_column(String(300))
