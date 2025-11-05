"""
Example 09: Error Handling and Custom Exception Handlers
Building on Example 08, this demonstrates comprehensive error handling,
custom exceptions, and exception handlers.
"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field, validator
from typing import Optional
import traceback

app = FastAPI(title="API with Error Handling")


# ============================================================================
# CUSTOM EXCEPTIONS
# ============================================================================

class ItemNotFoundError(Exception):
    """Custom exception for when an item is not found."""
    def __init__(self, item_id: int):
        self.item_id = item_id
        self.message = f"Item with id {item_id} not found"
        super().__init__(self.message)


class InsufficientStockError(Exception):
    """Custom exception for stock-related errors."""
    def __init__(self, item_id: int, requested: int, available: int):
        self.item_id = item_id
        self.requested = requested
        self.available = available
        self.message = f"Insufficient stock for item {item_id}. Requested: {requested}, Available: {available}"
        super().__init__(self.message)


class BusinessLogicError(Exception):
    """Base class for business logic errors."""
    def __init__(self, message: str, error_code: str):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    """
    Custom handler for ItemNotFoundError.
    
    Returns a consistent JSON response for "not found" errors.
    """
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "Not Found",
            "message": exc.message,
            "item_id": exc.item_id,
            "path": str(request.url)
        }
    )


@app.exception_handler(InsufficientStockError)
async def insufficient_stock_handler(request: Request, exc: InsufficientStockError):
    """
    Custom handler for stock errors.
    
    Returns detailed information about the stock issue.
    """
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Insufficient Stock",
            "message": exc.message,
            "item_id": exc.item_id,
            "requested": exc.requested,
            "available": exc.available
        }
    )


@app.exception_handler(BusinessLogicError)
async def business_logic_handler(request: Request, exc: BusinessLogicError):
    """
    Generic handler for business logic errors.
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Business Logic Error",
            "message": exc.message,
            "error_code": exc.error_code
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Override the default validation error handler.
    
    Provides a more user-friendly error format.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "message": "The request contains invalid data",
            "details": errors
        }
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """
    Catch-all handler for unexpected exceptions.
    
    In production, you wouldn't show the traceback to users.
    """
    print(f"Unexpected error: {exc}")
    print(traceback.format_exc())
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            # Only include details in development
            "detail": str(exc) if app.debug else "Please contact support"
        }
    )


# ============================================================================
# MODELS
# ============================================================================

class Item(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    
    @validator('price')
    def price_must_be_reasonable(cls, v):
        """
        Custom validator that raises an error for unreasonable prices.
        
        This demonstrates validation that can fail.
        """
        if v > 100000:
            raise ValueError('Price cannot exceed $100,000')
        return v


class OrderRequest(BaseModel):
    item_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


# Simulated database
items_db = {}
item_id_counter = 1


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/")
def read_root():
    return {"message": "Example 09: Error Handling"}


@app.post("/items", status_code=status.HTTP_201_CREATED)
def create_item(item: Item):
    """
    Create an item.
    
    Validates using Pydantic - validation errors handled automatically.
    """
    global item_id_counter
    
    item_id = item_id_counter
    item_id_counter += 1
    
    item_data = {"id": item_id, **item.model_dump()}
    items_db[item_id] = item_data
    
    return item_data


@app.get("/items/{item_id}")
def get_item(item_id: int):
    """
    Get an item by ID.
    
    Raises ItemNotFoundError if item doesn't exist.
    This is caught by our custom exception handler.
    """
    if item_id not in items_db:
        raise ItemNotFoundError(item_id)
    
    return items_db[item_id]


@app.post("/orders")
def create_order(order: OrderRequest):
    """
    Create an order for an item.
    
    Demonstrates multiple error scenarios:
    - Item not found
    - Insufficient stock
    - Business logic validation
    """
    # Check if item exists
    if order.item_id not in items_db:
        raise ItemNotFoundError(order.item_id)
    
    item = items_db[order.item_id]
    
    # Check stock
    if item["stock"] < order.quantity:
        raise InsufficientStockError(
            order.item_id,
            order.quantity,
            item["stock"]
        )
    
    # Business logic validation
    if order.quantity > 100:
        raise BusinessLogicError(
            "Cannot order more than 100 items at once",
            "MAX_QUANTITY_EXCEEDED"
        )
    
    # Process order
    item["stock"] -= order.quantity
    
    return {
        "message": "Order created successfully",
        "item_id": order.item_id,
        "quantity": order.quantity,
        "remaining_stock": item["stock"]
    }


@app.get("/items/{item_id}/divide/{divisor}")
def divide_by(item_id: int, divisor: int):
    """
    Example endpoint that can cause various errors.
    
    Used to demonstrate error handling for unexpected errors.
    """
    if item_id not in items_db:
        raise ItemNotFoundError(item_id)
    
    item = items_db[item_id]
    
    # This could raise ZeroDivisionError
    result = item["price"] / divisor
    
    return {"result": result}


@app.post("/http-exception-example")
def http_exception_example():
    """
    Example of using HTTPException directly.
    
    HTTPException is the standard way to return error responses.
    """
    # Simulate some condition
    some_condition = True
    
    if some_condition:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to perform this action",
            headers={"X-Error": "Forbidden"}
        )
    
    return {"message": "Success"}


@app.get("/trigger-error")
def trigger_error():
    """
    Endpoint that deliberately causes an error.
    
    Used to test the generic exception handler.
    """
    # This will raise an exception
    result = 1 / 0
    return {"result": result}


# ============================================================================
# ERROR RESPONSE FORMATS
# ============================================================================

"""
Error responses in this API follow these formats:

1. Custom Exceptions (ItemNotFoundError, InsufficientStockError):
{
    "error": "Error Type",
    "message": "Human-readable message",
    ... additional fields specific to error type
}

2. Validation Errors:
{
    "error": "Validation Error",
    "message": "The request contains invalid data",
    "details": [
        {
            "field": "price",
            "message": "ensure this value is greater than 0",
            "type": "value_error.number.not_gt"
        }
    ]
}

3. Generic Errors:
{
    "error": "Internal Server Error",
    "message": "An unexpected error occurred"
}

4. HTTPException:
{
    "detail": "Error message"
}
"""
