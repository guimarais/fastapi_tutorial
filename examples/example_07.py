"""
Example 07: Advanced Path Operations
Building on Example 06, this demonstrates organizing multiple operations
on the same path, tags for documentation, and operation metadata.
"""

from fastapi import FastAPI, HTTPException, status, Path, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

app = FastAPI(
    title="Items API",
    description="A comprehensive API for managing items",
    version="1.0.0"
)


# Enum for item categories
class Category(str, Enum):
    """
    Enum restricts category values to predefined options.
    This creates automatic validation and documentation.
    """
    electronics = "electronics"
    clothing = "clothing"
    food = "food"
    books = "books"


class Item(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0, description="Price must be greater than 0")
    category: Category
    in_stock: bool = True


class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float
    category: Category
    in_stock: bool


# Simulated database
items_db = {}
item_id_counter = 1


@app.get("/", tags=["Root"])
def read_root():
    """Root endpoint with API information."""
    return {
        "message": "Example 07: Advanced Path Operations",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Items"],
    summary="Create a new item",
    description="Create a new item with all the required information"
)
def create_item(item: Item):
    """
    Create a new item in the inventory.
    
    - **name**: Item name (required, 1-100 characters)
    - **description**: Optional description (max 500 characters)
    - **price**: Item price (required, must be > 0)
    - **category**: One of: electronics, clothing, food, books
    - **in_stock**: Whether the item is in stock (default: true)
    """
    global item_id_counter
    
    item_id = item_id_counter
    item_id_counter += 1
    
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    
    return item_data


@app.get(
    "/items",
    response_model=List[ItemResponse],
    tags=["Items"],
    summary="List all items",
    description="Retrieve a list of items with optional filtering and pagination"
)
def list_items(
    category: Optional[Category] = Query(None, description="Filter by category"),
    in_stock: Optional[bool] = Query(None, description="Filter by stock status"),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max items to return")
):
    """
    List items with optional filters.
    
    Query parameters provide flexible filtering:
    - Filter by category
    - Filter by stock status
    - Paginate with skip/limit
    """
    items = list(items_db.values())
    
    # Apply filters
    if category is not None:
        items = [item for item in items if item["category"] == category]
    
    if in_stock is not None:
        items = [item for item in items if item["in_stock"] == in_stock]
    
    # Apply pagination
    return items[skip : skip + limit]


@app.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    tags=["Items"],
    summary="Get a specific item"
)
def get_item(
    item_id: int = Path(..., gt=0, description="The ID of the item to retrieve")
):
    """
    Get a single item by its ID.
    
    Path parameter validation ensures ID is positive.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    return items_db[item_id]


@app.put(
    "/items/{item_id}",
    response_model=ItemResponse,
    tags=["Items"],
    summary="Update an item"
)
def update_item(
    item_id: int = Path(..., gt=0),
    item: Item = ...
):
    """
    Update an existing item completely.
    
    All fields must be provided (full replacement).
    Use PATCH for partial updates (see below).
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    
    return item_data


@app.patch(
    "/items/{item_id}",
    response_model=ItemResponse,
    tags=["Items"],
    summary="Partially update an item"
)
def partial_update_item(
    item_id: int = Path(..., gt=0),
    name: Optional[str] = Query(None, min_length=1, max_length=100),
    price: Optional[float] = Query(None, gt=0),
    in_stock: Optional[bool] = Query(None)
):
    """
    Update specific fields of an item.
    
    Only provided fields will be updated.
    This is different from PUT which replaces the entire resource.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item = items_db[item_id]
    
    # Update only provided fields
    if name is not None:
        item["name"] = name
    if price is not None:
        item["price"] = price
    if in_stock is not None:
        item["in_stock"] = in_stock
    
    return item


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Items"],
    summary="Delete an item"
)
def delete_item(item_id: int = Path(..., gt=0)):
    """
    Delete an item from the inventory.
    
    Returns 204 No Content on success.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    del items_db[item_id]


@app.get(
    "/items/category/{category}",
    response_model=List[ItemResponse],
    tags=["Items", "Categories"],
    summary="Get items by category"
)
def get_items_by_category(category: Category):
    """
    Get all items in a specific category.
    
    This is an alternative to using the category query parameter.
    """
    items = [
        item for item in items_db.values()
        if item["category"] == category
    ]
    return items


@app.get(
    "/categories",
    tags=["Categories"],
    summary="List available categories"
)
def list_categories():
    """
    Get all available item categories.
    
    Returns the enum values as a list.
    """
    return {
        "categories": [cat.value for cat in Category]
    }


@app.get(
    "/stats",
    tags=["Statistics"],
    summary="Get inventory statistics"
)
def get_statistics():
    """
    Get overall inventory statistics.
    
    Provides counts by category and stock status.
    """
    total = len(items_db)
    in_stock_count = sum(1 for item in items_db.values() if item["in_stock"])
    
    by_category = {}
    for item in items_db.values():
        cat = item["category"]
        by_category[cat] = by_category.get(cat, 0) + 1
    
    return {
        "total_items": total,
        "in_stock": in_stock_count,
        "out_of_stock": total - in_stock_count,
        "by_category": by_category
    }
