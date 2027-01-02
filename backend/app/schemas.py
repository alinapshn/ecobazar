from datetime import datetime

from pydantic import BaseModel, Field, model_validator, ConfigDict, EmailStr, field_validator


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None
    category_id: int = Field(gt=0)
    price_cents: int = Field(gt=0)
    discount_price_cents: int | None = Field(gt=0, default=None)
    stock: int = Field(ge=0, default=0)
    image: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_discount_price(self):
        if self.discount_price_cents is not None and self.discount_price_cents >= self.price_cents:
            raise ValueError("discount_price_cents must be less than price_cents")
        return self

class ProductUpdate(BaseModel):
    name: str | None = Field(min_length=1, max_length=100, default=None)
    description: str | None = None
    category_id: int | None = Field(gt=0, default=None)
    price_cents: int | None = Field(gt=0, default=None)
    discount_price_cents: int | None = Field(gt=0, default=None)
    stock: int | None = Field(ge=0, default=None)
    image: str | None = Field(min_length=1, default=None)

class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    category_id: int
    price_cents: int
    discount_price_cents: int | None
    stock: int
    image: str

class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("password is too long")
        return value

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    first_name: str | None
    last_name: str | None
    phone_number: str | None
    image: str | None

class UserUpdate(BaseModel):
    first_name: str | None = Field(min_length=1, max_length=100, default=None)
    last_name: str | None = Field(min_length=1, max_length=100, default=None)
    phone_number: str | None = Field(pattern=r"^\+[0-9]{10,15}$", default=None)
    image: str | None = Field(min_length=1, default=None)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class CartItemCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0, default=1)

class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    quantity: int
    product: ProductRead

class CartRead(BaseModel):
    items: list[CartItemRead]
    total_cents: int

class CartItemUpdate(BaseModel):
    quantity: int = Field(gt=0)

class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int | None
    product_name: str
    price_cents: int
    quantity: int

class OrderCreate(BaseModel):
    address_id: int = Field(gt=0)

class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    total_cents: int
    created_at: datetime
    items: list[OrderItemRead]
    first_name: str
    last_name: str
    street: str
    zip_code: str
    city: str
    phone_number: str

class AddressCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    street: str = Field(min_length=1, max_length=100)
    zip_code: str = Field(pattern=r"^[1-9][0-9]{3}$")
    city: str = Field(min_length=1, max_length=100)
    phone_number: str = Field(pattern=r"^\+[0-9]{10,15}$")

class AddressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    street: str
    zip_code: str
    city: str
    phone_number: str

class AddressUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str = Field(min_length=1, max_length=100, default=None)
    last_name: str = Field(min_length=1, max_length=100, default=None)
    street: str = Field(min_length=1, max_length=100, default=None)
    zip_code: str = Field(pattern=r"^[1-9][0-9]{3}$", default=None)
    city: str = Field(min_length=1, max_length=100, default=None)
    phone_number: str = Field(pattern=r"^\+[0-9]{10,15}$", default=None)
