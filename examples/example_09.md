# Example 09: Error Handling

## What's New

This example introduces:
- Custom exception classes
- Exception handlers with `@app.exception_handler`
- Overriding default validation errors
- Structured error responses
- Catch-all error handling
- Custom Pydantic validators

## Key Concepts

### 1. Custom Exceptions

```python
class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id
        self.message = f"Item with id {item_id} not found"
```

Creating custom exceptions:
- Provides semantic meaning (what kind of error?)
- Carries relevant data (item_id, etc.)
- Makes error handling consistent
- Improves code readability

### 2. Exception Handlers

```python
@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "message": exc.message}
    )
```

Exception handlers:
- Catch specific exception types
- Return custom JSON responses
- Provide consistent error format
- Can access request information

### 3. Raising Custom Exceptions

```python
@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items_db:
        raise ItemNotFoundError(item_id)  # Caught by handler
    return items_db[item_id]
```

Just raise the exception - FastAPI routes it to the appropriate handler.

### 4. Overriding Validation Errors

```python
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Custom format for validation errors
```

By default, FastAPI returns detailed validation errors. You can override this to provide a friendlier format.

### 5. Custom Pydantic Validators

```python
class Item(BaseModel):
    price: float = Field(..., gt=0)
    
    @validator('price')
    def price_must_be_reasonable(cls, v):
        if v > 100000:
            raise ValueError('Price cannot exceed $100,000')
        return v
```

Validators run after basic type checking and can implement complex business rules.

### 6. Catch-All Handler

```python
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Catches any unhandled exception
```

This catches unexpected errors and prevents stack traces from being sent to clients.

## Error Handling Hierarchy

FastAPI checks exception handlers in this order:

1. **Specific custom exceptions** (ItemNotFoundError, InsufficientStockError)
2. **Built-in exceptions** (RequestValidationError, HTTPException)
3. **Generic Exception** (catch-all)

More specific handlers take precedence.

## Common Error Patterns

### Not Found (404)

```python
if item_id not in items_db:
    raise ItemNotFoundError(item_id)
```

### Bad Request (400)

```python
if item["stock"] < quantity:
    raise InsufficientStockError(item_id, quantity, item["stock"])
```

### Validation Error (422)

```python
# Automatic from Pydantic
# Or use custom validation:
@validator('price')
def validate_price(cls, v):
    if v > 100000:
        raise ValueError('Too expensive')
    return v
```

### Forbidden (403)

```python
raise HTTPException(
    status_code=403,
    detail="You don't have permission"
)
```

### Internal Server Error (500)

```python
# Caught by generic handler
raise Exception("Something went wrong")
```

## Testing Errors

### Item Not Found

```bash
curl http://localhost:8000/items/999

# Response:
# {
#   "error": "Not Found",
#   "message": "Item with id 999 not found",
#   "item_id": 999,
#   "path": "http://localhost:8000/items/999"
# }
```

### Validation Error

```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Item", "price": -10, "stock": 5}'

# Response:
# {
#   "error": "Validation Error",
#   "message": "The request contains invalid data",
#   "details": [
#     {
#       "field": "price",
#       "message": "ensure this value is greater than 0",
#       "type": "value_error.number.not_gt"
#     }
#   ]
# }
```

### Custom Validator Error

```bash
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Expensive", "price": 200000, "stock": 1}'

# Response:
# {
#   "error": "Validation Error",
#   "details": [
#     {
#       "field": "price",
#       "message": "Price cannot exceed $100,000",
#       ...
#     }
#   ]
# }
```

### Insufficient Stock

```bash
# First create an item
curl -X POST http://localhost:8000/items \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999, "stock": 5}'

# Try to order more than available
curl -X POST http://localhost:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"item_id": 1, "quantity": 10}'

# Response:
# {
#   "error": "Insufficient Stock",
#   "message": "Insufficient stock for item 1. Requested: 10, Available: 5",
#   "item_id": 1,
#   "requested": 10,
#   "available": 5
# }
```

### Unexpected Error

```bash
curl http://localhost:8000/trigger-error

# Response:
# {
#   "error": "Internal Server Error",
#   "message": "An unexpected error occurred",
#   "detail": "division by zero"
# }
```

## Error Response Structure

All errors follow a consistent format:

```json
{
  "error": "Error Type",
  "message": "Human-readable description",
  ... additional context fields
}
```

This makes it easy for clients to:
- Display error messages to users
- Handle errors programmatically
- Log errors for debugging

## Best Practices

### 1. Use Specific Exceptions

**Don't:**
```python
raise Exception("Item not found")
```

**Do:**
```python
raise ItemNotFoundError(item_id)
```

### 2. Provide Context

```python
class InsufficientStockError(Exception):
    def __init__(self, item_id, requested, available):
        # Include all relevant information
        self.item_id = item_id
        self.requested = requested
        self.available = available
```

### 3. User-Friendly Messages

```python
# Not: "id not in db"
# But: "Item with id 123 not found"
```

### 4. Consistent Format

All error responses should have the same structure so clients know what to expect.

### 5. Don't Leak Sensitive Info

```python
# Production
return {"error": "Internal Server Error"}

# Development
return {"error": "Internal Server Error", "detail": str(exc)}
```

### 6. Log Errors

```python
@app.exception_handler(Exception)
async def handler(request, exc):
    print(f"Error: {exc}")
    print(traceback.format_exc())
    # In production, log to monitoring service
```

## HTTPException vs Custom Exceptions

**Use HTTPException for:**
- Simple one-off errors
- Standard HTTP errors (401, 403, etc.)
- Quick prototyping

```python
raise HTTPException(status_code=404, detail="Not found")
```

**Use Custom Exceptions for:**
- Errors that occur in multiple places
- Errors needing custom handling
- Business logic errors
- Errors requiring additional context

```python
raise ItemNotFoundError(item_id)
```

## Next Steps

Example 10 brings everything together in a complete CRUD application - a todo list API that demonstrates all the concepts from examples 1-9 in a real-world context.
