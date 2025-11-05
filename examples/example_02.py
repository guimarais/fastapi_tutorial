"""
Example 02: Path Parameters
Building on Example 01, this demonstrates type validation and multiple parameters.
"""

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Example 02: Path Parameters"}


@app.get("/users/{user_id}")
def read_user(user_id: int):
    """
    Path parameter with type validation.
    FastAPI validates that user_id is an integer.
    If not, it returns a 422 error automatically.
    """
    return {"user_id": user_id, "username": f"user_{user_id}"}


@app.get("/users/{user_id}/items/{item_id}")
def read_user_item(user_id: int, item_id: int):
    """
    Multiple path parameters.
    Both are validated as integers.
    """
    return {
        "user_id": user_id,
        "item_id": item_id,
        "description": f"Item {item_id} belongs to user {user_id}"
    }


@app.get("/files/{file_path:path}")
def read_file(file_path: str):
    """
    Path parameter that can contain slashes.
    The :path converter allows the parameter to match any path.
    Example: /files/home/user/documents/file.txt
    """
    return {"file_path": file_path}


@app.get("/products/{product_id}")
def read_product(product_id: str):
    """
    Path parameter as a string.
    Useful when IDs can be alphanumeric (e.g., "ABC-123").
    """
    return {
        "product_id": product_id,
        "name": f"Product {product_id}",
        "category": "electronics"
    }
