# Example 10: Complete Todo List API

## Overview

This is a complete, production-ready REST API that demonstrates all concepts from Examples 1-9 in a real-world application.

## Features Demonstrated

### From Example 01-02: Basic Routes & Path Parameters
- Root endpoint with API info
- Path parameters for todo IDs
- Type validation

### From Example 03: Query Parameters
- Pagination (`skip`, `limit`)
- Filtering (`completed`, `priority`, `search`)
- Optional parameters

### From Example 04: Request Bodies
- Pydantic models for data validation
- TodoCreate, TodoUpdate models
- Field-level validation

### From Example 05: Response Models
- Separate input/output models
- TodoResponse, TodoSummary
- Computed fields (created_at, updated_at)

### From Example 06: Status Codes
- 201 Created for POST
- 204 No Content for DELETE
- 404 Not Found
- 401 Unauthorized

### From Example 07: Advanced Operations
- Enums for priorities
- Multiple operations on same resource
- Tags for documentation
- Operation metadata

### From Example 08: Dependencies
- Authentication (get_current_user)
- Resource fetching (get_todo)
- Class-based dependencies (PaginationParams, TodoFilters)
- Dependency chaining

### From Example 09: Error Handling
- Custom exceptions (TodoNotFoundError, UnauthorizedError)
- Exception handlers
- Consistent error format

## Architecture

```
todos_db (in-memory)
    ↓
Dependencies (auth, validation)
    ↓
Endpoints (CRUD operations)
    ↓
Response Models (structured output)
    ↓
Exception Handlers (error handling)
```

## API Endpoints

### Todos

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/todos` | List todos | Yes |
| POST | `/todos` | Create todo | Yes |
| GET | `/todos/{id}` | Get specific todo | Yes |
| PUT | `/todos/{id}` | Update todo | Yes |
| DELETE | `/todos/{id}` | Delete todo | Yes |
| PATCH | `/todos/{id}/complete` | Mark complete | Yes |
| PATCH | `/todos/{id}/uncomplete` | Mark incomplete | Yes |
| GET | `/todos/summary` | Get minimal list | Yes |

### Statistics

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/stats` | Get statistics | Yes |

### Other

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/` | API info | No |
| GET | `/health` | Health check | No |

## Testing the API

### 1. Create a Todo

```bash
curl -X POST "http://localhost:8000/todos" \
  -H "api-key: alice-key" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Complete all examples",
    "priority": "high",
    "due_date": "2024-12-31T23:59:59"
  }'

# Response (201):
# {
#   "id": 1,
#   "title": "Learn FastAPI",
#   "description": "Complete all examples",
#   "priority": "high",
#   "completed": false,
#   "created_at": "2024-01-15T10:30:00",
#   "updated_at": "2024-01-15T10:30:00",
#   "created_by": "alice",
#   "due_date": "2024-12-31T23:59:59"
# }
```

### 2. List Todos

```bash
# All todos
curl "http://localhost:8000/todos" \
  -H "api-key: alice-key"

# With filters
curl "http://localhost:8000/todos?completed=false&priority=high" \
  -H "api-key: alice-key"

# With search
curl "http://localhost:8000/todos?search=FastAPI" \
  -H "api-key: alice-key"

# With pagination
curl "http://localhost:8000/todos?skip=0&limit=5" \
  -H "api-key: alice-key"
```

### 3. Get Specific Todo

```bash
curl "http://localhost:8000/todos/1" \
  -H "api-key: alice-key"
```

### 4. Update Todo

```bash
curl -X PUT "http://localhost:8000/todos/1" \
  -H "api-key: alice-key" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI - Updated",
    "priority": "medium"
  }'
```

### 5. Complete/Uncomplete Todo

```bash
# Mark as complete
curl -X PATCH "http://localhost:8000/todos/1/complete" \
  -H "api-key: alice-key"

# Mark as incomplete
curl -X PATCH "http://localhost:8000/todos/1/uncomplete" \
  -H "api-key: alice-key"
```

### 6. Get Statistics

```bash
curl "http://localhost:8000/stats" \
  -H "api-key: alice-key"

# Response:
# {
#   "total": 5,
#   "completed": 2,
#   "pending": 3,
#   "by_priority": {
#     "low": 1,
#     "medium": 2,
#     "high": 2
#   }
# }
```

### 7. Delete Todo

```bash
curl -X DELETE "http://localhost:8000/todos/1" \
  -H "api-key: alice-key"
```

## Testing Error Scenarios

### Invalid API Key (401)

```bash
curl "http://localhost:8000/todos" \
  -H "api-key: invalid-key"

# Response:
# {
#   "error": "Unauthorized",
#   "message": "Invalid API key"
# }
```

### Todo Not Found (404)

```bash
curl "http://localhost:8000/todos/999" \
  -H "api-key: alice-key"

# Response:
# {
#   "error": "Not Found",
#   "message": "Todo with id 999 not found"
# }
```

### Unauthorized Access (401)

```bash
# Alice creates a todo
curl -X POST "http://localhost:8000/todos" \
  -H "api-key: alice-key" \
  -d '{"title": "Alice Todo", "priority": "high"}'

# Bob tries to access it
curl "http://localhost:8000/todos/1" \
  -H "api-key: bob-key"

# Response:
# {
#   "error": "Unauthorized",
#   "message": "You don't have access to this todo"
# }
```

### Validation Error (422)

```bash
curl -X POST "http://localhost:8000/todos" \
  -H "api-key: alice-key" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "",
    "priority": "invalid"
  }'

# Response includes validation errors for both fields
```

## Authentication & Authorization

### API Keys

```python
valid_api_keys = {
    "alice-key": "alice",
    "bob-key": "bob",
    "admin-key": "admin"
}
```

- **Alice & Bob**: Regular users, can only see/modify their own todos
- **Admin**: Can see and modify all todos

### Authorization Logic

```python
def get_todo(todo_id: int, user: str = Depends(get_current_user)):
    todo = todos_db[todo_id]
    
    # Users can only access their own todos (except admin)
    if user != "admin" and todo["created_by"] != user:
        raise UnauthorizedError("You don't have access to this todo")
    
    return todo
```

## Filtering & Search

### By Completion Status

```bash
curl "http://localhost:8000/todos?completed=true" -H "api-key: alice-key"
```

### By Priority

```bash
curl "http://localhost:8000/todos?priority=high" -H "api-key: alice-key"
```

### Search in Title/Description

```bash
curl "http://localhost:8000/todos?search=important" -H "api-key: alice-key"
```

### Combine Filters

```bash
curl "http://localhost:8000/todos?completed=false&priority=high&search=urgent" \
  -H "api-key: alice-key"
```

## Data Models

### TodoCreate (Input)

```python
{
  "title": str,                  # Required, 1-200 chars
  "description": str | None,     # Optional, max 1000 chars
  "priority": "low|medium|high", # Default: medium
  "due_date": datetime | None    # Optional
}
```

### TodoUpdate (Input)

All fields optional - only provided fields are updated.

### TodoResponse (Output)

```python
{
  "id": int,
  "title": str,
  "description": str | None,
  "priority": str,
  "completed": bool,
  "created_at": datetime,
  "updated_at": datetime,
  "created_by": str,
  "due_date": datetime | None
}
```

## Best Practices Demonstrated

1. **Separation of Concerns**
   - Models separate from business logic
   - Dependencies handle cross-cutting concerns
   - Exception handlers centralize error handling

2. **Security**
   - API key authentication
   - Authorization checks (users own their data)
   - Admin role for privileged operations

3. **User Experience**
   - Comprehensive error messages
   - Flexible filtering and search
   - Pagination for large datasets
   - Convenience endpoints (complete/uncomplete)

4. **API Design**
   - RESTful endpoints
   - Proper HTTP methods and status codes
   - Consistent response format
   - Clear documentation

5. **Code Quality**
   - Type hints everywhere
   - Docstrings for all endpoints
   - Logical grouping with tags
   - Reusable dependencies

## Interactive Documentation

Visit `http://localhost:8000/docs` for:
- Full API documentation
- Try out each endpoint
- See request/response examples
- Test authentication
- View all filters and options

## What You've Learned

By completing this tutorial, you now understand:

✅ FastAPI basics (routes, parameters)  
✅ Request handling (bodies, validation)  
✅ Response modeling (structured output)  
✅ Status codes (semantic HTTP)  
✅ Advanced operations (enums, tags, metadata)  
✅ Dependencies (DI, auth, reusability)  
✅ Error handling (custom exceptions, handlers)  
✅ Real-world patterns (CRUD, filtering, pagination)  

## Next Steps

To continue learning:

1. **Add a Database**: Replace in-memory storage with SQLAlchemy
2. **Add JWT Authentication**: Move from API keys to JWT tokens
3. **Add Tests**: Write unit and integration tests
4. **Add Background Tasks**: For async operations
5. **Add WebSockets**: For real-time updates
6. **Deploy**: Use Docker and deploy to production

Congratulations on completing the FastAPI tutorial! 🎉
