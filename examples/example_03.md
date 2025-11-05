# Example 03: Query Parameters

## What's New

Building on path parameters, this example introduces:
- Query parameters (URL parameters after `?`)
- Optional parameters
- Default values
- Combining path and query parameters

## Key Concepts

### 1. Query Parameters

```python
def read_items(skip: int = 0, limit: int = 10):
```

Query parameters appear after `?` in the URL: `/items?skip=5&limit=20`

Any function parameter that is **not** in the path becomes a query parameter.

### 2. Required vs Optional

**Required (no default value):**
```python
def filter_items(category: str, ...):
```
URL must include: `?category=electronics`

**Optional with default:**
```python
def read_items(skip: int = 0, limit: int = 10):
```
Can omit: `/items` uses defaults

**Optional that can be None:**
```python
def search_items(q: Optional[str] = None):
```
Can be omitted entirely.

### 3. Path + Query Parameters

```python
@app.get("/users/{user_id}/items")
def read_user_items(user_id: int, skip: int = 0, limit: int = 10):
```

- `user_id` comes from path: `/users/123/items`
- `skip` and `limit` come from query: `?skip=5&limit=20`

### 4. Type Conversion

FastAPI automatically converts query parameters:
- `skip: int` - Converts "10" to 10
- `min_price: float` - Converts "19.99" to 19.99
- `in_stock: bool` - Converts "true"/"false" to True/False

## Query Parameter Patterns

### Pagination

```python
def read_items(skip: int = 0, limit: int = 10):
```
Common pattern for fetching data in chunks.

### Search/Filter

```python
def search_items(q: Optional[str] = None):
```
Optional search queries.

### Boolean Flags

```python
def filter_items(in_stock: bool = True):
```
Feature toggles via query params.

## Testing

```bash
# Default values
curl http://localhost:8000/items

# Custom pagination
curl "http://localhost:8000/items?skip=10&limit=5"

# Optional search
curl http://localhost:8000/search
curl "http://localhost:8000/search?q=laptop&min_price=500"

# Path + Query
curl "http://localhost:8000/users/42/items?skip=5&limit=3"

# Multiple filters (note: required parameter)
curl "http://localhost:8000/filter?category=electronics&min_price=100&in_stock=false"
```

## Query String Format

Multiple parameters are joined with `&`:
```
/filter?category=books&min_price=10&max_price=50&in_stock=true
```

**Note:** Spaces and special characters should be URL-encoded:
- Space → `%20` or `+`
- `&` → `%26`

## Validation Errors

Try these to see automatic validation:

```bash
# Wrong type for skip (should be int)
curl "http://localhost:8000/items?skip=abc"

# Missing required parameter category
curl http://localhost:8000/filter
```

FastAPI returns detailed error messages telling you what's wrong.

## Next Steps

Example 04 introduces request bodies for POST requests, allowing you to send complex data structures to your API.
