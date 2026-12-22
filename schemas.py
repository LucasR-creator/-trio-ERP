from __future__ import annotations
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    company: str=Field(min_length=2,max_length=120)
    name: str=Field(min_length=2,max_length=100)
    email: EmailStr
    password: str=Field(min_length=12,max_length=128)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class ContactIn(BaseModel):
    name:str=Field(min_length=2,max_length=100)
    email:EmailStr
    message:str=Field(min_length=5,max_length=2000)
    website:str=''

class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    tax_id: str | None = Field(default=None, max_length=32)
    industry: str | None = Field(default=None, max_length=60)

class BranchCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    city: str = Field(default='', max_length=100)

class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    sku: str = Field(min_length=1, max_length=60)
    category: str = Field(default='Geral', max_length=80)
    brand: str = Field(default='', max_length=80)
    barcode: str = Field(default='', max_length=80)
    cost: Decimal = Field(default=0, ge=0, le=999999999.99, allow_inf_nan=False)
    price: Decimal = Field(default=0, ge=0, le=999999999.99, allow_inf_nan=False)
    minimum: int = Field(default=0, ge=0, le=1000000)
    initial_quantity: int = Field(default=0, ge=0, le=1000000)
    branch_id: int | None = Field(default=None, gt=0)

class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    category: str | None = Field(default=None, max_length=80)
    brand: str | None = Field(default=None, max_length=80)
    barcode: str | None = Field(default=None, max_length=80)
    cost: Decimal | None = Field(default=None, ge=0, le=999999999.99, allow_inf_nan=False)
    price: Decimal | None = Field(default=None, ge=0, le=999999999.99, allow_inf_nan=False)
    minimum: int | None = Field(default=None, ge=0, le=1000000)
    active: bool | None = None

class StockRequest(BaseModel):
    product_id: int = Field(gt=0)
    branch_id: int = Field(gt=0)
    delta: int = Field(ge=-1000000, le=1000000)
    note: str = Field(default='', max_length=255)

class ContactUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    tax_id: str | None = Field(default=None, max_length=32)
    email: str | None = Field(default=None, max_length=250)
    phone: str | None = Field(default=None, max_length=40)
    kind: str | None = Field(default=None, max_length=20)
    category: str | None = Field(default=None, max_length=80)
    status: str | None = Field(default=None, max_length=20)

class FinanceRequest(BaseModel):
    direction: str
    status: str = 'Pago'
    amount: Decimal = Field(gt=0, le=999999999.99, allow_inf_nan=False)
    description: str = Field(min_length=2, max_length=180)
    branch_id: int = Field(gt=0)
    category: str = Field(default='Geral', max_length=80)
    due_date: str = Field(default='', max_length=10)

class RecordRequest(BaseModel):
    model_config = {'extra': 'allow'}
    # Os campos aceitos dependem do tipo do registro e são filtrados na rota.
    from pydantic import model_validator
    @model_validator(mode='before')
    @classmethod
    def validate_fields(cls, value):
        if not isinstance(value, dict) or any(not isinstance(v, (str, int, float)) or v is None for v in value.values()):
            raise ValueError('Os campos devem conter texto ou números.')
        return value

class BasicContact(BaseModel):
    name:str=Field(min_length=2,max_length=160)
    tax_id:str=Field(default='',max_length=32)
    email:str=Field(default='',max_length=250)
    phone:str=Field(default='',max_length=40)
    kind:str=Field(default='Pessoa física',max_length=30)
    category:str=Field(default='Geral',max_length=80)

class SaleItemRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=100000)

class SaleRequest(BaseModel):
    branch_id:int
    customer_id:int|None=None
    payment:str=Field(max_length=50)
    items:list[SaleItemRequest]=Field(min_length=1,max_length=100)
