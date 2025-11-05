"""
Example 08: Dependency Injection
Building on Example 07, this demonstrates FastAPI's dependency injection system
for sharing logic across endpoints.
"""

from fastapi import FastAPI, Depends, HTTPException, status, Query, Header
from pydantic import BaseModel
from typing import Optional, List, Annotated
from datetime import datetime

app = FastAPI(title="Items API with Dependencies")


class Item(BaseModel):
    name: str
    price: float
    category: str


class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    category: str
    created_by: str


# Simulated databases
items_db = {}
item_id_counter = 1
valid_api_keys = {"secret-key-1", "secret-key-2", "admin-key"}


# ============================================================================
# DEPENDENCIES
# ============================================================================

def get_api_key(api_key: str = Header(..., description="API key for authentication")):
    """
    Dependency that validates API key from header.
    
    This function will run before the endpoint function.
    If it raises an exception, the endpoint won't execute.
    """
    if api_key not in valid_api_keys:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return api_key


def get_current_user(api_key: str = Depends(get_api_key)):
    """
    Dependency that depends on another dependency.
    
    Gets the API key from get_api_key, then determines the user.
    This demonstrates dependency chaining.
    """
    user_map = {
        "secret-key-1": "alice",
        "secret-key-2": "bob",
        "admin-key": "admin"
    }
    return user_map.get(api_key, "unknown")


class PaginationParams:
    """
    Dependency class for pagination parameters.
    
    Classes can be used as dependencies too!
    FastAPI will create an instance and inject it.
    """
    def __init__(
        self,
        skip: int = Query(0, ge=0, description="Items to skip"),
        limit: int = Query(10, ge=1, le=100, description="Items to return")
    ):
        self.skip = skip
        self.limit = limit


class CategoryFilter:
    """
    Dependency class for filtering by category.
    """
    def __init__(
        self,
        category: Optional[str] = Query(None, description="Filter by category")
    ):
        self.category = category
    
    def filter_items(self, items: List[dict]) -> List[dict]:
        """Helper method to filter items."""
        if self.category is None:
            return items
        return [item for item in items if item["category"] == self.category]


def log_request(
    user: str = Depends(get_current_user),
    timestamp: datetime = None
):
    """
    Dependency that logs requests.
    
    This has side effects (logging) but doesn't return anything useful.
    That's okay! Dependencies don't have to return values.
    """
    if timestamp is None:
        timestamp = datetime.now()
    
    print(f"[{timestamp}] Request by user: {user}")
    # In a real app, you'd log to a file or monitoring service


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/")
def read_root():
    return {"message": "Example 08: Dependency Injection"}


@app.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(log_request)]  # Runs but result not used
)
def create_item(
    item: Item,
    user: str = Depends(get_current_user)
):
    """
    Create an item. Requires authentication.
    
    - user comes from get_current_user dependency
    - log_request runs but isn't passed to function (it's in dependencies list)
    """
    global item_id_counter
    
    item_id = item_id_counter
    item_id_counter += 1
    
    item_data = {
        "id": item_id,
        **item.model_dump(),
        "created_by": user
    }
    items_db[item_id] = item_data
    
    return item_data


@app.get(
    "/items",
    response_model=List[ItemResponse],
    dependencies=[Depends(log_request)]
)
def list_items(
    pagination: PaginationParams = Depends(),
    category_filter: CategoryFilter = Depends(),
    user: str = Depends(get_current_user)
):
    """
    List items with pagination and filtering.
    
    Demonstrates using dependency classes.
    - pagination: PaginationParams class instance
    - category_filter: CategoryFilter class instance
    - user: comes from get_current_user
    """
    items = list(items_db.values())
    
    # Apply category filter
    items = category_filter.filter_items(items)
    
    # Apply pagination
    items = items[pagination.skip : pagination.skip + pagination.limit]
    
    return items


@app.get(
    "/items/{item_id}",
    response_model=ItemResponse
)
def get_item(
    item_id: int,
    user: str = Depends(get_current_user)
):
    """
    Get a specific item. Requires authentication.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    return items_db[item_id]


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_item(
    item_id: int,
    user: str = Depends(get_current_user)
):
    """
    Delete an item. Requires authentication.
    
    Only admin can delete items.
    """
    if user != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete items"
        )
    
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    del items_db[item_id]


@app.get("/public/items")
def list_public_items(pagination: PaginationParams = Depends()):
    """
    Public endpoint - no authentication required.
    
    Still uses pagination dependency for convenience.
    """
    items = list(items_db.values())
    return items[pagination.skip : pagination.skip + pagination.limit]


@app.get("/me")
def get_current_user_info(user: str = Depends(get_current_user)):
    """
    Get information about the authenticated user.
    """
    return {
        "username": user,
        "authenticated": True,
        "role": "admin" if user == "admin" else "user"
    }


# ============================================================================
# GLOBAL DEPENDENCIES (applied to all endpoints)
# ============================================================================

# You can also apply dependencies globally:
# app = FastAPI(dependencies=[Depends(log_request)])
# This would apply log_request to ALL endpoints
