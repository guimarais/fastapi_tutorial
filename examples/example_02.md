# Example 02: Path Parameters

## What's New

This example builds on Example 01 by introducing:
- Type validation for path parameters
- Multiple path parameters in a single route
- Special path converters

## Key Concepts

### 1. Type Validation

```python
@app.get("/users/{user_id}")
def read_user(user_id: int):
```

By specifying `user_id: int`, FastAPI:
- Validates the parameter is an integer
- Converts it from string to int automatically
- Returns a 422 error if validation fails

**Try it:**
- ✅ `/users/123` - Works
- ❌ `/users/abc` - Returns validation error

### 2. Multiple Path Parameters

```python
@app.get("/users/{user_id}/items/{item_id}")
def read_user_item(user_id: int, item_id: int):
```

You can have multiple parameters in a single path. Order matters - they're extracted left to right.

### 3. Path Converter

```python
@app.get("/files/{file_path:path}")
```

The `:path` converter allows the parameter to match paths with slashes. Without it, FastAPI stops at the first `/`.

**Example:**
- `/files/home/user/docs/file.txt`
- `file_path` becomes `"home/user/docs/file.txt"`

### 4. String Parameters

```python
def read_product(product_id: str):
```

Not all IDs are numbers. Use `str` for alphanumeric identifiers like "PROD-123" or UUIDs.

## Type Validation Benefits

FastAPI provides automatic:
- **Validation**: Ensures data is correct type
- **Conversion**: Strings from URL become proper types
- **Documentation**: API docs show expected types
- **Editor Support**: IDEs can autocomplete and check types

## Testing

Try these URLs:

```bash
# Integer path parameter
curl http://localhost:8000/users/42

# Multiple parameters
curl http://localhost:8000/users/1/items/999

# Path parameter with slashes
curl http://localhost:8000/files/documents/2024/report.pdf

# String parameter
curl http://localhost:8000/products/PROD-123
```

## Common Path Parameter Types

- `int` - Whole numbers
- `str` - Text (default)
- `float` - Decimal numbers
- `bool` - True/False
- `UUID` - Universally unique identifiers

## Next Steps

Example 03 introduces query parameters, which provide even more flexibility for passing data to your API.
