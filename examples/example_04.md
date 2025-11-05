# Example 04: Request Body with Pydantic

## What's New

This example introduces:
- POST, PUT, PATCH methods (not just GET)
- Pydantic models for data validation
- Request body handling
- Field-level validation rules

## Key Concepts

### 1. Pydantic Models

```python
class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None
```

Pydantic models define:
- **Structure**: What fields exist
- **Types**: What type each field is
- **Validation**: Rules for the data
- **Defaults**: Default values for optional fields

### 2. Request Body

```python
@app.post("/items")
def create_item(item: Item):
```

When you declare a Pydantic model as a parameter, FastAPI:
1. Reads the request body as JSON
2. Validates it against the model
3. Converts it to a Python object
4. Provides editor support and type checking

**Send data like this:**
```json
{
    "name": "Laptop",
    "description": "Gaming laptop",
    "price": 1299.99,
    "tax": 130.00
}
```

### 3. Field Validation

```python
class User(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    age: Optional[int] = Field(None, ge=0, le=150)
```

`Field()` allows advanced validation:
- `...` - Field is required
- `min_length`/`max_length` - String length constraints
- `ge`/`le` - Greater/less than or equal (numbers)
- `gt`/`lt` - Greater/less than (strict)

### 4. HTTP Methods

- **POST** - Create new resources
- **GET** - Retrieve resources (from previous examples)
- **PUT** - Replace an entire resource
- **PATCH** - Partially update a resource
- **DELETE** - Delete resources (covered in later examples)

### 5. Combining Parameters

```python
def update_item(item_id: int, item: Item, q: Optional[str] = None):
```

You can combine:
- Path parameters (`item_id`)
- Request body (`item`)
- Query parameters (`q`)

FastAPI knows where to get each one automatically!

## Testing with curl

### POST Request

```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "Gaming laptop",
    "price": 1299.99,
    "tax": 130.00
  }'
```

### PUT Request (with path parameter)

```bash
curl -X PUT "http://localhost:8000/items/42" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Laptop",
    "price": 1199.99
  }'
```

### POST with Validation

```bash
# This will succeed
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "age": 30
  }'

# This will fail (username too short)
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "ab",
    "email": "john@example.com"
  }'
```

## Interactive Documentation

Visit `http://localhost:8000/docs` to see:
- All your endpoints
- Expected request body structure
- Try out requests directly in the browser
- See validation requirements

## Pydantic Benefits

1. **Automatic Validation**: Invalid data is rejected with clear errors
2. **Type Safety**: Editor knows the types of all fields
3. **Documentation**: API docs show expected structure
4. **Serialization**: Easy conversion to/from JSON
5. **Default Values**: Optional fields with sensible defaults

## Common Validation Errors

Try sending invalid data to see helpful error messages:

```bash
# Missing required field
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop"}'  # Missing 'price'

# Wrong type
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": "not-a-number"}'
```

FastAPI returns detailed validation errors showing exactly what's wrong.

## Next Steps

Example 05 introduces response models, allowing you to control and validate what your API returns to clients.
