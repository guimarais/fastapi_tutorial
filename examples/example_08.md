# Example 08: Dependency Injection

## What's New

This example introduces:
- Dependency injection with `Depends()`
- Authentication dependencies
- Dependency chaining (dependencies that depend on other dependencies)
- Class-based dependencies
- Global dependencies
- Side-effect dependencies (logging)

## Key Concepts

### 1. What is Dependency Injection?

Dependency injection is a way to share logic across multiple endpoints without repeating code.

**Instead of:**
```python
@app.get("/items")
def list_items(api_key: str = Header(...)):
    if api_key not in valid_api_keys:
        raise HTTPException(401)
    # ... endpoint logic

@app.post("/items")
def create_item(api_key: str = Header(...)):
    if api_key not in valid_api_keys:
        raise HTTPException(401)
    # ... endpoint logic
```

**You write:**
```python
def get_api_key(api_key: str = Header(...)):
    if api_key not in valid_api_keys:
        raise HTTPException(401)
    return api_key

@app.get("/items")
def list_items(api_key: str = Depends(get_api_key)):
    # ... endpoint logic

@app.post("/items")
def create_item(api_key: str = Depends(get_api_key)):
    # ... endpoint logic
```

### 2. Basic Dependency

```python
def get_api_key(api_key: str = Header(...)):
    if api_key not in valid_api_keys:
        raise HTTPException(401)
    return api_key

@app.get("/items")
def list_items(api_key: str = Depends(get_api_key)):
    # api_key is the return value of get_api_key
```

FastAPI:
1. Calls `get_api_key()` first
2. If it succeeds, passes the return value to the endpoint
3. If it raises an exception, the endpoint never runs

### 3. Dependency Chaining

```python
def get_api_key(api_key: str = Header(...)):
    # Validates API key
    return api_key

def get_current_user(api_key: str = Depends(get_api_key)):
    # Uses the api_key from previous dependency
    return user_map.get(api_key)

@app.get("/items")
def list_items(user: str = Depends(get_current_user)):
    # user comes from get_current_user,
    # which depends on get_api_key
```

FastAPI resolves the chain: `get_api_key` → `get_current_user` → endpoint

### 4. Class-Based Dependencies

```python
class PaginationParams:
    def __init__(
        self,
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100)
    ):
        self.skip = skip
        self.limit = limit

@app.get("/items")
def list_items(pagination: PaginationParams = Depends()):
    # FastAPI creates PaginationParams instance
    # pagination.skip and pagination.limit are available
```

Classes are useful when you have:
- Multiple related parameters
- Helper methods
- Complex initialization logic

### 5. Dependencies in Path Operations

You can inject dependencies without using their return value:

```python
@app.post(
    "/items",
    dependencies=[Depends(log_request)]  # Runs but result not used
)
def create_item(item: Item):
    # log_request runs first, but we don't need its return value
```

Good for:
- Logging
- Rate limiting
- Validation that doesn't produce data

### 6. Global Dependencies

Apply a dependency to all endpoints:

```python
app = FastAPI(dependencies=[Depends(log_request)])
```

Now `log_request` runs for every endpoint automatically.

## Common Use Cases

### Authentication

```python
def get_current_user(token: str = Header(...)):
    user = verify_token(token)
    if not user:
        raise HTTPException(401, "Invalid token")
    return user

@app.get("/protected")
def protected_route(user: str = Depends(get_current_user)):
    # Only authenticated users can access this
```

### Authorization

```python
def require_admin(user: str = Depends(get_current_user)):
    if user != "admin":
        raise HTTPException(403, "Admin access required")
    return user

@app.delete("/items/{item_id}")
def delete_item(item_id: int, user: str = Depends(require_admin)):
    # Only admins can delete
```

### Database Connections

```python
def get_db():
    db = create_connection()
    try:
        yield db
    finally:
        db.close()

@app.get("/items")
def list_items(db = Depends(get_db)):
    # db connection is automatically opened and closed
```

### Pagination

```python
class PaginationParams:
    def __init__(self, skip: int = 0, limit: int = 10):
        self.skip = skip
        self.limit = limit

# Use across multiple endpoints
@app.get("/items")
def list_items(pagination = Depends(PaginationParams)):
    ...

@app.get("/users")
def list_users(pagination = Depends(PaginationParams)):
    ...
```

## Testing

### With Authentication

```bash
# Without API key (fails)
curl http://localhost:8000/items

# With valid API key
curl http://localhost:8000/items \
  -H "api-key: secret-key-1"

# Create item
curl -X POST http://localhost:8000/items \
  -H "api-key: secret-key-1" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99, "category": "electronics"}'
```

### Test Authorization

```bash
# Try to delete as regular user (fails)
curl -X DELETE http://localhost:8000/items/1 \
  -H "api-key: secret-key-1"

# Delete as admin (succeeds)
curl -X DELETE http://localhost:8000/items/1 \
  -H "api-key: admin-key"
```

### Public Endpoint

```bash
# No API key needed
curl http://localhost:8000/public/items
```

### User Info

```bash
curl http://localhost:8000/me \
  -H "api-key: secret-key-1"
```

## Benefits of Dependencies

1. **DRY (Don't Repeat Yourself)** - Write logic once, use everywhere
2. **Testability** - Easy to mock dependencies in tests
3. **Separation of Concerns** - Authentication, validation, etc. are separate
4. **Type Safety** - Full editor support and type checking
5. **Automatic Documentation** - Dependencies show up in API docs
6. **Composability** - Build complex logic from simple dependencies

## Dependency Execution Order

```python
def dep1():
    print("1")
    return "A"

def dep2(val: str = Depends(dep1)):
    print("2")
    return "B"

@app.get("/test")
def endpoint(val: str = Depends(dep2)):
    print("3")
```

Execution order: dep1 → dep2 → endpoint
Output: 1, 2, 3

FastAPI caches dependency results within a single request, so if multiple things depend on the same dependency, it only runs once.

## Advanced Pattern: Yielding Dependencies

```python
def get_db():
    db = create_connection()
    try:
        yield db  # Endpoint runs here
    finally:
        db.close()  # Cleanup happens after endpoint
```

This is useful for:
- Database connections
- File handles
- Context managers
- Cleanup logic

## Next Steps

Example 09 introduces error handling and custom exception handlers, showing how to provide consistent error responses across your API.
