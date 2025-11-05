# Example 07: Advanced Path Operations

## What's New

This example introduces:
- Tags for organizing API documentation
- Enums for restricting values
- Path() and Query() for parameter validation
- PATCH for partial updates
- Operation metadata (summary, description)
- FastAPI application metadata

## Key Concepts

### 1. Tags for Organization

```python
@app.post("/items", tags=["Items"])
@app.get("/categories", tags=["Categories"])
```

Tags group related endpoints in the documentation. Visit `/docs` to see them organized in sections.

### 2. Enums for Validation

```python
class Category(str, Enum):
    electronics = "electronics"
    clothing = "clothing"
    food = "food"
    books = "books"
```

Enums:
- Restrict values to a predefined set
- Provide automatic validation
- Show up as dropdowns in documentation
- Prevent typos

**Example:**
```python
def create_item(item: Item):
    # item.category can only be one of the enum values
```

### 3. Path() and Query() Validators

```python
from fastapi import Path, Query

def get_item(
    item_id: int = Path(..., gt=0, description="The ID to retrieve")
):
```

**Path()** for path parameters:
- `gt=0` - Greater than 0
- `ge=1` - Greater than or equal to 1
- `lt=100` - Less than 100
- `le=100` - Less than or equal to 100

**Query()** for query parameters:
```python
def list_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
```

Same validation options as Path().

### 4. PUT vs PATCH

**PUT (full replacement):**
```python
@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    # Must provide ALL fields
```

**PATCH (partial update):**
```python
@app.patch("/items/{item_id}")
def partial_update_item(
    item_id: int,
    name: Optional[str] = None,
    price: Optional[float] = None
):
    # Provide only fields to update
```

### 5. Operation Metadata

```python
@app.post(
    "/items",
    summary="Create a new item",
    description="Create a new item with all required information",
    tags=["Items"]
)
def create_item(item: Item):
    """
    Additional documentation in docstring.
    
    Appears in interactive docs.
    """
```

Metadata improves API documentation:
- **summary**: Short description
- **description**: Detailed explanation
- **tags**: Grouping
- **docstring**: Markdown documentation

### 6. Application Metadata

```python
app = FastAPI(
    title="Items API",
    description="A comprehensive API for managing items",
    version="1.0.0"
)
```

Shows up in the documentation page header.

## Complete REST API Pattern

This example demonstrates a complete REST API:

| Operation | Method | Endpoint | Description |
|-----------|--------|----------|-------------|
| List all | GET | `/items` | With filtering |
| Create | POST | `/items` | New resource |
| Get one | GET | `/items/{id}` | By ID |
| Replace | PUT | `/items/{id}` | Full update |
| Update | PATCH | `/items/{id}` | Partial update |
| Delete | DELETE | `/items/{id}` | Remove |

## Testing

### Create with Enum

```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "price": 999.99,
    "category": "electronics",
    "in_stock": true
  }'

# Try invalid category (will fail validation)
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Item",
    "price": 10.00,
    "category": "invalid_category"
  }'
```

### Filter by Category

```bash
# Using query parameter
curl "http://localhost:8000/items?category=electronics"

# Using path parameter
curl "http://localhost:8000/items/category/electronics"
```

### Filter by Stock Status

```bash
curl "http://localhost:8000/items?in_stock=true"
```

### Pagination

```bash
curl "http://localhost:8000/items?skip=5&limit=10"
```

### PATCH (Partial Update)

```bash
# Update only price
curl -X PATCH "http://localhost:8000/items/1?price=899.99"

# Update only stock status
curl -X PATCH "http://localhost:8000/items/1?in_stock=false"

# Update multiple fields
curl -X PATCH "http://localhost:8000/items/1?price=799.99&in_stock=true"
```

### Statistics

```bash
curl "http://localhost:8000/stats"
```

## Interactive Documentation

Visit `http://localhost:8000/docs` to see:
- **Organized sections** - Tags group related endpoints
- **Enum dropdowns** - Category shows as dropdown
- **Validation rules** - Path/Query constraints visible
- **Try it out** - Test endpoints directly
- **Response examples** - See what to expect

## Validation Examples

**Path parameter validation:**
```bash
# Invalid: ID must be positive
curl "http://localhost:8000/items/0"  # Returns 422

# Invalid: ID must be integer
curl "http://localhost:8000/items/abc"  # Returns 422
```

**Query parameter validation:**
```bash
# Invalid: limit out of range
curl "http://localhost:8000/items?limit=101"  # Returns 422

# Invalid: skip must be non-negative
curl "http://localhost:8000/items?skip=-1"  # Returns 422
```

**Enum validation:**
```bash
# Invalid: category not in enum
curl -X POST "http://localhost:8000/items" \
  -d '{"category": "toys", ...}'  # Returns 422
```

## Best Practices

1. **Use tags** - Organize endpoints logically
2. **Use enums** - Restrict values to valid options
3. **Validate parameters** - Use Path()/Query() constraints
4. **Document operations** - Add summaries and descriptions
5. **PATCH for partials** - Don't force clients to send all fields
6. **Provide examples** - Help users understand your API

## Next Steps

Example 08 introduces dependency injection, a powerful pattern for sharing logic across endpoints and managing cross-cutting concerns like authentication.
