"""
Example 04: Request Body with Pydantic Models
Building on Examples 01-03, this introduces POST requests and Pydantic models
for validating complex request bodies.
"""

from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()


# Define a Pydantic model for request body validation
class Item(BaseModel):
    """
    Pydantic model defines the structure and validation rules for an Item.
    This is used to validate incoming request bodies.
    """
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None
    
    # Example for documentation
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Laptop",
                    "description": "A powerful laptop",
                    "price": 999.99,
                    "tax": 99.99
                }
            ]
        }
    }


class User(BaseModel):
    """
    Another Pydantic model for user registration.
    """
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=150)


@app.get("/")
def read_root():
    return {"message": "Example 04: Request Body with Pydantic"}


@app.post("/items")
def create_item(item: Item):
    """
    POST endpoint that accepts an Item in the request body.
    
    FastAPI will:
    1. Read the request body as JSON
    2. Validate it against the Item model
    3. Convert it to an Item object
    4. Pass it to this function
    
    If validation fails, FastAPI returns a 422 error with details.
    """
    item_dict = item.model_dump()
    
    # Calculate total if tax is provided
    if item.tax:
        price_with_tax = item.price + item.tax
        item_dict["price_with_tax"] = price_with_tax
    
    return item_dict


@app.post("/items/{item_id}")
def update_item(item_id: int, item: Item, q: Optional[str] = None):
    """
    Combining path parameters, query parameters, and request body.
    - item_id: from path
    - item: from request body
    - q: from query string (optional)
    """
    result = {"item_id": item_id, **item.model_dump()}
    
    if q:
        result["query"] = q
    
    return result


@app.post("/users")
def create_user(user: User):
    """
    POST endpoint with Field validation.
    
    Demonstrates:
    - min_length/max_length for strings
    - ge (greater than or equal) and le (less than or equal) for numbers
    """
    return {
        "message": "User created successfully",
        "user": user.model_dump()
    }


@app.put("/items/{item_id}")
def replace_item(item_id: int, item: Item):
    """
    PUT endpoint for replacing an entire resource.
    Similar to POST but semantically means "replace this resource".
    """
    return {
        "message": f"Item {item_id} replaced",
        "item": item.model_dump()
    }


@app.patch("/items/{item_id}/price")
def update_item_price(item_id: int, price: float):
    """
    PATCH endpoint for partial updates.
    Here we're only updating the price, not the entire item.
    """
    return {
        "message": f"Price updated for item {item_id}",
        "item_id": item_id,
        "new_price": price
    }
