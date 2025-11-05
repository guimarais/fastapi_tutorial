"""
Example 05: Response Models
Building on Example 04, this demonstrates how to control and validate
API responses using response models.
"""

from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

app = FastAPI()


# Input model (what clients send)
class UserCreate(BaseModel):
    """Model for creating a new user."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


# Output model (what API returns)
class UserResponse(BaseModel):
    """
    Model for user responses.
    Notice: no password field! We never return passwords.
    """
    id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    created_at: datetime
    is_active: bool = True


class ItemBase(BaseModel):
    """Base item model with common fields."""
    name: str
    description: Optional[str] = None
    price: float = Field(..., gt=0)


class ItemCreate(ItemBase):
    """Model for creating items (input)."""
    pass


class ItemResponse(ItemBase):
    """
    Model for item responses (output).
    Includes computed fields not in the input.
    """
    id: int
    created_at: datetime
    price_with_tax: float
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "name": "Laptop",
                    "description": "Gaming laptop",
                    "price": 999.99,
                    "created_at": "2024-01-15T10:30:00",
                    "price_with_tax": 1099.99
                }
            ]
        }
    }


# Simulated database
fake_users_db = {}
fake_items_db = {}
user_id_counter = 1
item_id_counter = 1


@app.get("/")
def read_root():
    return {"message": "Example 05: Response Models"}


@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    """
    Create a user and return UserResponse (without password).
    
    The response_model parameter:
    - Validates the response data
    - Filters out fields not in the response model
    - Documents the response structure
    """
    global user_id_counter
    
    # In a real app, hash the password before storing
    user_id = user_id_counter
    user_id_counter += 1
    
    # Create user object (including sensitive data)
    user_data = {
        "id": user_id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "password_hash": f"hashed_{user.password}",  # Not returned in response
        "created_at": datetime.now(),
        "is_active": True
    }
    
    fake_users_db[user_id] = user_data
    
    # FastAPI automatically filters out password_hash because it's not in UserResponse
    return user_data


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """
    Retrieve a user by ID.
    Response automatically excludes password_hash.
    """
    if user_id not in fake_users_db:
        return {"error": "User not found"}
    
    return fake_users_db[user_id]


@app.post("/items", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate):
    """
    Create an item with computed fields.
    
    status_code=201 is conventional for resource creation.
    """
    global item_id_counter
    
    item_id = item_id_counter
    item_id_counter += 1
    
    # Add computed fields
    item_data = {
        "id": item_id,
        **item.model_dump(),
        "created_at": datetime.now(),
        "price_with_tax": item.price * 1.1  # 10% tax
    }
    
    fake_items_db[item_id] = item_data
    return item_data


@app.get("/items", response_model=List[ItemResponse])
def list_items(skip: int = 0, limit: int = 10):
    """
    List items with pagination.
    
    response_model=List[ItemResponse] means return a list of ItemResponse objects.
    """
    items = list(fake_items_db.values())
    return items[skip : skip + limit]


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    """
    Get a specific item.
    Returns 422 if not found (in a real app, should return 404).
    """
    if item_id not in fake_items_db:
        return {"error": "Item not found"}
    
    return fake_items_db[item_id]


class ItemSummary(BaseModel):
    """A minimal response model showing only essential fields."""
    id: int
    name: str
    price: float


@app.get("/items-summary", response_model=List[ItemSummary])
def list_items_summary():
    """
    Return a simplified view of items.
    Only includes fields defined in ItemSummary.
    """
    return list(fake_items_db.values())
