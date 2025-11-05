"""
Example 06: HTTP Status Codes and Responses
Building on Example 05, this demonstrates proper HTTP status codes
and structured error responses.
"""

from fastapi import FastAPI, HTTPException, status, Response
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()


class Item(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    price: float = Field(..., gt=0)


class ItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    price: float


# Simulated database
items_db = {}
item_id_counter = 1


@app.get("/")
def read_root():
    return {"message": "Example 06: Status Codes"}


@app.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED
)
def create_item(item: Item):
    """
    Create an item and return 201 Created.
    
    status_code=201 indicates a resource was successfully created.
    FastAPI provides constants like HTTP_201_CREATED for clarity.
    """
    global item_id_counter
    
    item_id = item_id_counter
    item_id_counter += 1
    
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    
    return item_data


@app.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    status_code=status.HTTP_200_OK
)
def get_item(item_id: int):
    """
    Get an item or return 404 if not found.
    
    HTTPException allows you to return any HTTP status code with a message.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    return items_db[item_id]


@app.get(
    "/items",
    response_model=List[ItemResponse],
    status_code=status.HTTP_200_OK
)
def list_items(skip: int = 0, limit: int = 10):
    """
    List all items with pagination.
    Returns 200 OK with an array of items.
    """
    items = list(items_db.values())
    return items[skip : skip + limit]


@app.put(
    "/items/{item_id}",
    response_model=ItemResponse,
    status_code=status.HTTP_200_OK
)
def update_item(item_id: int, item: Item):
    """
    Update an item completely (replace).
    Returns 404 if item doesn't exist.
    Returns 200 OK on success.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    
    return item_data


@app.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_item(item_id: int):
    """
    Delete an item.
    
    Returns 204 No Content on success (no response body).
    Returns 404 if item doesn't exist.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    del items_db[item_id]
    # With 204, we return None or Response with no content
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post(
    "/items/{item_id}/duplicate",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED
)
def duplicate_item(item_id: int):
    """
    Duplicate an existing item.
    Returns 404 if original doesn't exist.
    Returns 201 Created on success.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    global item_id_counter
    
    # Create duplicate with new ID
    original = items_db[item_id]
    new_id = item_id_counter
    item_id_counter += 1
    
    new_item = {
        "id": new_id,
        "name": f"{original['name']} (Copy)",
        "description": original.get("description"),
        "price": original["price"]
    }
    
    items_db[new_id] = new_item
    return new_item


@app.get("/items/search/{query}")
def search_items(query: str):
    """
    Search for items by name.
    Returns empty list if no matches (still 200 OK).
    """
    results = [
        item for item in items_db.values()
        if query.lower() in item["name"].lower()
    ]
    
    return {
        "query": query,
        "count": len(results),
        "results": results
    }


@app.post(
    "/items/batch",
    status_code=status.HTTP_207_MULTI_STATUS
)
def create_items_batch(items: List[Item]):
    """
    Create multiple items at once.
    
    Returns 207 Multi-Status because some might succeed and others fail.
    This is advanced - typically you'd use 201 for batch creates.
    """
    results = []
    global item_id_counter
    
    for item in items:
        try:
            item_id = item_id_counter
            item_id_counter += 1
            
            item_data = {"id": item_id, **item.model_dump()}
            items_db[item_id] = item_data
            
            results.append({
                "status": 201,
                "item": item_data
            })
        except Exception as e:
            results.append({
                "status": 400,
                "error": str(e)
            })
    
    return {"results": results}
