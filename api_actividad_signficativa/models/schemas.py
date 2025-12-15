from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")

# ==================== USER MODELS ====================
class UserBase(BaseModel):
    email: str
    full_name: str
    phone: Optional[str] = None
    
class UserCreate(UserBase):
    password: str
    
class UserUpdate(BaseModel):
    email: Optional[str] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    
class UserResponse(UserBase):
    id: str = Field(alias="_id")
    is_active: bool = True
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class UserInDB(UserBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    hashed_password: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ==================== CATEGORY MODELS ====================
class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    
class CategoryCreate(CategoryBase):
    pass
    
class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    
class CategoryResponse(CategoryBase):
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ==================== PRODUCT MODELS ====================
class ProductBase(BaseModel):
    name: str
    description: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    category_id: str
    image_url: Optional[str] = None
    images: List[str] = []
    is_active: bool = True
    
class ProductCreate(ProductBase):
    pass
    
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    category_id: Optional[str] = None
    image_url: Optional[str] = None
    images: Optional[List[str]] = None
    is_active: Optional[bool] = None
    
class ProductResponse(ProductBase):
    id: str = Field(alias="_id")
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ==================== CART MODELS ====================
class CartItem(BaseModel):
    product_id: str
    quantity: int = Field(gt=0)
    price: float
    
class CartBase(BaseModel):
    user_id: str
    items: List[CartItem] = []
    
class CartResponse(CartBase):
    id: str = Field(alias="_id")
    total: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class AddToCart(BaseModel):
    product_id: str
    quantity: int = Field(gt=0, default=1)

# ==================== ORDER MODELS ====================
class OrderItem(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    price: float
    subtotal: float
    
class OrderBase(BaseModel):
    user_id: str
    items: List[OrderItem]
    total: float
    status: str = "pending"  # pending, confirmed, shipped, delivered, cancelled
    shipping_address: str
    payment_method: str = "cash"  # cash, card, transfer
    
class OrderCreate(BaseModel):
    shipping_address: str
    payment_method: str = "cash"
    
class OrderUpdate(BaseModel):
    status: Optional[str] = None
    
class OrderResponse(OrderBase):
    id: str = Field(alias="_id")
    order_number: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ==================== AUTH MODELS ====================
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str
