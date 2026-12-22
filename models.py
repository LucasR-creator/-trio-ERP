from __future__ import annotations
from datetime import datetime, timezone
from sqlalchemy import ForeignKey, String, Integer, DateTime, Boolean, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase): pass

class Company(Base):
    __tablename__='companies'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120))
    tax_id: Mapped[str]=mapped_column(String(32), default='')
    industry: Mapped[str]=mapped_column(String(60), default='Comércio')
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True), default=lambda:datetime.now(timezone.utc))

class User(Base):
    __tablename__='users'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    name: Mapped[str]=mapped_column(String(100))
    email: Mapped[str]=mapped_column(String(250),unique=True,index=True)
    password_hash: Mapped[str]=mapped_column(String(255))
    role: Mapped[str]=mapped_column(String(20), default='owner')
    active: Mapped[bool]=mapped_column(Boolean, default=True)

class WebSession(Base):
    __tablename__='sessions'
    id: Mapped[int]=mapped_column(primary_key=True)
    user_id: Mapped[int]=mapped_column(ForeignKey('users.id'),index=True)
    token_hash: Mapped[str]=mapped_column(String(64), unique=True, index=True)
    expires_at: Mapped[datetime]=mapped_column(DateTime(timezone=True))

class Branch(Base):
    __tablename__='branches'
    __table_args__=(UniqueConstraint('company_id','name'),)
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    name: Mapped[str]=mapped_column(String(100))
    city: Mapped[str]=mapped_column(String(100),default='')

class Product(Base):
    __tablename__='products'
    __table_args__=(UniqueConstraint('company_id','sku'),)
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    name: Mapped[str]=mapped_column(String(160))
    sku: Mapped[str]=mapped_column(String(60))
    category: Mapped[str]=mapped_column(String(80),default='Geral')
    brand: Mapped[str]=mapped_column(String(80),default='')
    barcode: Mapped[str]=mapped_column(String(80),default='')
    cost_cents: Mapped[int]=mapped_column(Integer,default=0)
    price_cents: Mapped[int]=mapped_column(Integer,default=0)
    minimum: Mapped[int]=mapped_column(Integer,default=0)
    active: Mapped[bool]=mapped_column(Boolean,default=True)

class Stock(Base):
    __tablename__='stocks'
    __table_args__=(UniqueConstraint('product_id','branch_id'),)
    id: Mapped[int]=mapped_column(primary_key=True)
    product_id: Mapped[int]=mapped_column(ForeignKey('products.id'),index=True)
    branch_id: Mapped[int]=mapped_column(ForeignKey('branches.id'),index=True)
    quantity: Mapped[int]=mapped_column(Integer,default=0)

class StockMove(Base):
    __tablename__='stock_moves'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    branch_id: Mapped[int]=mapped_column(Integer)
    product_id: Mapped[int]=mapped_column(Integer)
    delta: Mapped[int]=mapped_column(Integer)
    reason: Mapped[str]=mapped_column(String(30))
    note: Mapped[str]=mapped_column(String(255), default='')
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

class Customer(Base):
    __tablename__='customers'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    name: Mapped[str]=mapped_column(String(160))
    tax_id: Mapped[str]=mapped_column(String(32),default='')
    email: Mapped[str]=mapped_column(String(250),default='')
    phone: Mapped[str]=mapped_column(String(40),default='')
    kind: Mapped[str]=mapped_column(String(20),default='Pessoa física')
    status: Mapped[str]=mapped_column(String(20),default='Ativo')

class Supplier(Base):
    __tablename__='suppliers'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    name: Mapped[str]=mapped_column(String(160))
    tax_id: Mapped[str]=mapped_column(String(32),default='')
    email: Mapped[str]=mapped_column(String(250),default='')
    phone: Mapped[str]=mapped_column(String(40),default='')
    category: Mapped[str]=mapped_column(String(80),default='Geral')

class Sale(Base):
    __tablename__='sales'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    branch_id: Mapped[int]=mapped_column(Integer)
    customer_id: Mapped[int|None]=mapped_column(Integer,nullable=True)
    payment: Mapped[str]=mapped_column(String(50))
    total_cents: Mapped[int]=mapped_column(Integer)
    cost_cents: Mapped[int]=mapped_column(Integer)
    status: Mapped[str]=mapped_column(String(30),default='Concluída')
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

class SaleItem(Base):
    __tablename__='sale_items'
    id: Mapped[int]=mapped_column(primary_key=True)
    sale_id: Mapped[int]=mapped_column(ForeignKey('sales.id'),index=True)
    product_id: Mapped[int]=mapped_column(Integer)
    title: Mapped[str]=mapped_column(String(160))
    quantity: Mapped[int]=mapped_column(Integer)
    price_cents: Mapped[int]=mapped_column(Integer)
    cost_cents: Mapped[int]=mapped_column(Integer)

class FinanceEntry(Base):
    __tablename__='finance_entries'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    branch_id: Mapped[int]=mapped_column(Integer)
    direction: Mapped[str]=mapped_column(String(12))
    description: Mapped[str]=mapped_column(String(180))
    category: Mapped[str]=mapped_column(String(80),default='Geral')
    amount_cents: Mapped[int]=mapped_column(Integer)
    status: Mapped[str]=mapped_column(String(20),default='Pago')
    due_date: Mapped[str]=mapped_column(String(10),default='')
    origin: Mapped[str]=mapped_column(String(20),default='manual')
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

class Activity(Base):
    __tablename__='activities'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    user_id: Mapped[int]=mapped_column(Integer)
    action: Mapped[str]=mapped_column(String(90))
    detail: Mapped[str]=mapped_column(String(255))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

class Record(Base):
    __tablename__='records'
    id: Mapped[int]=mapped_column(primary_key=True)
    company_id: Mapped[int]=mapped_column(ForeignKey('companies.id'),index=True)
    kind: Mapped[str]=mapped_column(String(40),index=True)
    payload: Mapped[str]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))

class Inquiry(Base):
    __tablename__='inquiries'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(100))
    email: Mapped[str]=mapped_column(String(250))
    message: Mapped[str]=mapped_column(String(2000))
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=lambda:datetime.now(timezone.utc))
