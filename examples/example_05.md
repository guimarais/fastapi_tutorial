# Example 05: Response Models

## What's New

This example introduces:
- Response models to control API output
- Separating input and output models
- List responses
- Computed fields in responses
- Security considerations (not exposing passwords)

## Key Concepts

### 1. Response Models

```python
@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
```

The `response_model` parameter:
- **Validates** the response data
- **Filters** fields not in the model
- **Documents** what the API returns
- **Serializes** data to JSON

### 2. Input vs Output Models

**Input Model (UserCreate):**
```python
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str  # ← Accepted in request
```

**Output Model (UserResponse):**
```python
class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    # No password field! ← Never returned
    created_at: datetime
```

This separation ensures sensitive data isn't leaked.

### 3. Computed Fields

```python
item_data = {
    "id": item_id,
    **item.model_dump(),
    "created_at": datetime.now(),
    "price_with_tax": item.price * 1.1  # Computed
}
```

Response models can include fields that:
- Are computed from input data
- Come from the database
- Are added by the server

### 4. List Responses

```python
@app.get("/items", response_model=List[ItemResponse])
def list_items():
    return list(fake_items_db.values())
```

`List[ItemResponse]` means "return a JSON array of ItemResponse objects."

### 5. Multiple Response Models

Different endpoints can use different response models for the same resource:

- `/items` → `ItemResponse` (full details)
- `/items-summary` → `ItemSummary` (minimal info)

Choose based on what clients need.

## Security Benefits

Response models prevent data leaks:

```python
# User data in database
user_data = {
    "id": 1,
    "username": "alice",
    "email": "alice@example.com",
    "password_hash": "hashed_secret123",  # ← Sensitive!
    "created_at": "2024-01-15T10:30:00"
}

# With response_model=UserResponse, FastAPI automatically removes password_hash
# Client receives:
{
    "id": 1,
    "username": "alice",
    "email": "alice@example.com",
    "created_at": "2024-01-15T10:30:00"
}
```

## Testing

### Create a User

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice",
    "email": "alice@example.com",
    "password": "secret123",
    "full_name": "Alice Smith"
  }'

# Response (no password!):
# {
#   "id": 1,
#   "username": "alice",
#   "email": "alice@example.com",
#   "full_name": "Alice Smith",
#   "created_at": "2024-01-15T10:30:00",
#   "is_active": true
# }
```

### Create an Item

```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "Gaming laptop",
    "price": 999.99
  }'

# Response includes computed fields:
# {
#   "id": 1,
#   "name": "Laptop",
#   "description": "Gaming laptop",
#   "price": 999.99,
#   "created_at": "2024-01-15T10:30:00",
#   "price_with_tax": 1099.99
# }
```

### List Items

```bash
# Full details
curl http://localhost:8000/items

# Summary only
curl http://localhost:8000/items-summary
```

## Model Inheritance

You can create a hierarchy of models:

```python
class ItemBase(BaseModel):
    name: str
    price: float

class ItemCreate(ItemBase):  # Inherits from ItemBase
    pass

class ItemResponse(ItemBase):  # Also inherits
    id: int
    created_at: datetime
```

This reduces duplication and keeps models consistent.

## Validation on Response

FastAPI validates responses too! If your function returns data that doesn't match the response model, you'll get an error during development (500 status in production).

This catches bugs where your API returns unexpected data.

## Best Practices

1. **Always use response models** - Don't return raw dictionaries
2. **Separate input/output** - Different models for different purposes
3. **Never expose sensitive data** - Passwords, tokens, etc.
4. **Use computed fields** - Add server-generated data
5. **Document with examples** - Use `model_config` for clear examples

## Next Steps

Example 06 introduces status codes, allowing you to return appropriate HTTP status codes for different scenarios (success, errors, etc.).
