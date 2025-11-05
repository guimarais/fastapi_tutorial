# Example 06: HTTP Status Codes

## What's New

This example introduces:
- Proper HTTP status codes for different operations
- HTTPException for error handling
- DELETE operations
- Status code constants from FastAPI
- No-content responses

## Key Concepts

### 1. Status Code Constants

FastAPI provides readable constants:

```python
from fastapi import status

status.HTTP_200_OK           # 200
status.HTTP_201_CREATED      # 201
status.HTTP_204_NO_CONTENT   # 204
status.HTTP_400_BAD_REQUEST  # 400
status.HTTP_404_NOT_FOUND    # 404
status.HTTP_422_UNPROCESSABLE_ENTITY  # 422
```

These are more readable than magic numbers.

### 2. Default Status Codes by Method

FastAPI uses these defaults:
- **GET, PUT, DELETE**: 200 OK
- **POST**: 200 OK (should be 201 for creation)

You should explicitly set the correct status code:

```python
@app.post("/items", status_code=status.HTTP_201_CREATED)
```

### 3. HTTPException

```python
if item_id not in items_db:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Item with id {item_id} not found"
    )
```

`HTTPException` lets you:
- Return any HTTP status code
- Provide a custom error message
- Include additional headers (optional)
- Exit the function immediately

### 4. Common Status Codes

**2xx Success:**
- **200 OK** - Request succeeded (GET, PUT)
- **201 Created** - Resource created (POST)
- **204 No Content** - Success but no response body (DELETE)

**4xx Client Errors:**
- **400 Bad Request** - Invalid request
- **401 Unauthorized** - Authentication required
- **403 Forbidden** - Authenticated but not allowed
- **404 Not Found** - Resource doesn't exist
- **422 Unprocessable Entity** - Validation failed (automatic)

**5xx Server Errors:**
- **500 Internal Server Error** - Server crashed
- **503 Service Unavailable** - Server overloaded

### 5. DELETE with 204 No Content

```python
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int):
    del items_db[item_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

204 means "success, but I'm not sending any content back." Common for DELETE operations.

## CRUD Operations Complete

This example completes the CRUD pattern:

| Operation | HTTP Method | Status Code | Endpoint |
|-----------|-------------|-------------|----------|
| **C**reate | POST | 201 | `/items` |
| **R**ead (one) | GET | 200 | `/items/{id}` |
| **R**ead (all) | GET | 200 | `/items` |
| **U**pdate | PUT | 200 | `/items/{id}` |
| **D**elete | DELETE | 204 | `/items/{id}` |

## Testing

### Create (201 Created)

```bash
curl -X POST "http://localhost:8000/items" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99}' \
  -w "\nStatus: %{http_code}\n"
```

### Get (200 OK)

```bash
curl -X GET "http://localhost:8000/items/1" \
  -w "\nStatus: %{http_code}\n"
```

### Get Not Found (404)

```bash
curl -X GET "http://localhost:8000/items/999" \
  -w "\nStatus: %{http_code}\n"
```

### Update (200 OK)

```bash
curl -X PUT "http://localhost:8000/items/1" \
  -H "Content-Type: application/json" \
  -d '{"name": "Updated Laptop", "price": 899.99}' \
  -w "\nStatus: %{http_code}\n"
```

### Delete (204 No Content)

```bash
curl -X DELETE "http://localhost:8000/items/1" \
  -w "\nStatus: %{http_code}\n"
```

### Search (200 OK, empty results ok)

```bash
curl "http://localhost:8000/items/search/laptop"
```

## Error Response Format

HTTPException returns JSON:

```json
{
  "detail": "Item with id 999 not found"
}
```

For validation errors (422), FastAPI provides detailed information:

```json
{
  "detail": [
    {
      "loc": ["body", "price"],
      "msg": "ensure this value is greater than 0",
      "type": "value_error.number.not_gt"
    }
  ]
}
```

## Best Practices

1. **Use semantic status codes** - They communicate meaning
2. **201 for creation** - Not 200
3. **204 for deletion** - No response body needed
4. **404 for not found** - Better than returning empty objects
5. **Consistent error format** - HTTPException provides this
6. **Use status constants** - More readable than numbers

## When to Use Which Code

**200 OK:**
- GET requests that succeed
- PUT requests that update
- Operations that return data

**201 Created:**
- POST requests that create resources
- Include the created resource in response

**204 No Content:**
- DELETE operations
- Successful operations with no data to return

**404 Not Found:**
- Resource doesn't exist
- Before attempting updates or deletes

**400 Bad Request:**
- Request format is wrong
- Business logic validation fails

**422 Unprocessable Entity:**
- Pydantic validation fails (automatic)
- Data format is correct but values are invalid

## Next Steps

Example 07 explores more HTTP methods and path operations, showing how to use the same path with different methods for related operations.
