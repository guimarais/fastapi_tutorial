"""
Example 03: Query Parameters
Building on Examples 01-02, this demonstrates query parameters,
optional parameters, and default values.
"""

from fastapi import FastAPI
from typing import Optional

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Example 03: Query Parameters"}


@app.get("/items")
def read_items(skip: int = 0, limit: int = 10):
    """
    Query parameters with default values.
    URL: /items?skip=0&limit=10
    
    If not provided, defaults are used.
    """
    return {
        "skip": skip,
        "limit": limit,
        "items": [f"item_{i}" for i in range(skip, skip + limit)]
    }


@app.get("/search")
def search_items(q: Optional[str] = None, min_price: float = 0.0):
    """
    Optional query parameters.
    q is optional and can be None.
    min_price has a default value.
    
    URL examples:
    - /search
    - /search?q=laptop
    - /search?q=laptop&min_price=500.0
    """
    result = {"min_price": min_price}
    
    if q:
        result["query"] = q
        result["results"] = [f"Result for '{q}' priced above {min_price}"]
    else:
        result["message"] = "No search query provided"
    
    return result


@app.get("/users/{user_id}/items")
def read_user_items(user_id: int, skip: int = 0, limit: int = 10):
    """
    Combining path and query parameters.
    user_id comes from the path, skip and limit from query string.
    
    URL: /users/123/items?skip=5&limit=20
    """
    return {
        "user_id": user_id,
        "skip": skip,
        "limit": limit,
        "items": [f"user_{user_id}_item_{i}" for i in range(skip, skip + limit)]
    }


@app.get("/filter")
def filter_items(
    category: str,
    min_price: float = 0.0,
    max_price: Optional[float] = None,
    in_stock: bool = True
):
    """
    Multiple query parameters with different types.
    - category is required (no default value)
    - min_price has a default
    - max_price is optional
    - in_stock is a boolean with default True
    
    URL: /filter?category=electronics&min_price=100&max_price=500&in_stock=true
    """
    result = {
        "category": category,
        "min_price": min_price,
        "in_stock": in_stock,
        "filters_applied": True
    }
    
    if max_price is not None:
        result["max_price"] = max_price
    
    return result
