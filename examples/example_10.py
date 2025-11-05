"""
Example 10: Complete CRUD API - Todo List Application
This brings together all concepts from examples 1-9 into a real-world application.

Features:
- Full CRUD operations
- Authentication with API keys
- Input validation
- Error handling
- Response models
- Dependencies
- Filtering and pagination
- Status codes
"""

from fastapi import FastAPI, Depends, HTTPException, status, Query, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ============================================================================
# APPLICATION SETUP
# ============================================================================

app = FastAPI(
    title="Todo List API",
    description="A complete REST API for managing todos",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# ============================================================================
# MODELS
# ============================================================================

class Priority(str, Enum):
    """Todo priority levels."""
    low = "low"
    medium = "medium"
    high = "high"


class TodoCreate(BaseModel):
    """Model for creating a new todo."""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Priority = Priority.medium
    due_date: Optional[datetime] = None


class TodoUpdate(BaseModel):
    """Model for updating a todo (all fields optional)."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = None
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None


class TodoResponse(BaseModel):
    """Model for todo responses."""
    id: int
    title: str
    description: Optional[str]
    priority: Priority
    completed: bool
    created_at: datetime
    updated_at: datetime
    created_by: str
    due_date: Optional[datetime]


class TodoSummary(BaseModel):
    """Minimal todo information."""
    id: int
    title: str
    completed: bool
    priority: Priority


class StatsResponse(BaseModel):
    """Statistics about todos."""
    total: int
    completed: int
    pending: int
    by_priority: dict


# ============================================================================
# CUSTOM EXCEPTIONS
# ============================================================================

class TodoNotFoundError(Exception):
    """Raised when a todo is not found."""
    def __init__(self, todo_id: int):
        self.todo_id = todo_id
        self.message = f"Todo with id {todo_id} not found"


class UnauthorizedError(Exception):
    """Raised for unauthorized access."""
    def __init__(self, message: str = "Unauthorized"):
        self.message = message


# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(TodoNotFoundError)
async def todo_not_found_handler(request, exc: TodoNotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"error": "Not Found", "message": exc.message}
    )


@app.exception_handler(UnauthorizedError)
async def unauthorized_handler(request, exc: UnauthorizedError):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"error": "Unauthorized", "message": exc.message}
    )


# ============================================================================
# DATABASE (Simulated)
# ============================================================================

todos_db = {}
todo_id_counter = 1

# Simulated users and API keys
valid_api_keys = {
    "alice-key": "alice",
    "bob-key": "bob",
    "admin-key": "admin"
}


# ============================================================================
# DEPENDENCIES
# ============================================================================

def get_current_user(api_key: str = Header(..., description="API key for authentication")) -> str:
    """
    Dependency: Extract and validate API key, return username.
    """
    user = valid_api_keys.get(api_key)
    if not user:
        raise UnauthorizedError("Invalid API key")
    return user


def get_todo(todo_id: int, user: str = Depends(get_current_user)) -> dict:
    """
    Dependency: Get a todo and verify ownership.
    """
    if todo_id not in todos_db:
        raise TodoNotFoundError(todo_id)
    
    todo = todos_db[todo_id]
    
    # Users can only access their own todos (except admin)
    if user != "admin" and todo["created_by"] != user:
        raise UnauthorizedError("You don't have access to this todo")
    
    return todo


class PaginationParams:
    """Dependency for pagination."""
    def __init__(
        self,
        skip: int = Query(0, ge=0, description="Number of todos to skip"),
        limit: int = Query(10, ge=1, le=100, description="Maximum todos to return")
    ):
        self.skip = skip
        self.limit = limit


class TodoFilters:
    """Dependency for filtering todos."""
    def __init__(
        self,
        completed: Optional[bool] = Query(None, description="Filter by completion status"),
        priority: Optional[Priority] = Query(None, description="Filter by priority"),
        search: Optional[str] = Query(None, description="Search in title and description")
    ):
        self.completed = completed
        self.priority = priority
        self.search = search
    
    def apply(self, todos: List[dict]) -> List[dict]:
        """Apply filters to a list of todos."""
        if self.completed is not None:
            todos = [t for t in todos if t["completed"] == self.completed]
        
        if self.priority is not None:
            todos = [t for t in todos if t["priority"] == self.priority]
        
        if self.search:
            search_lower = self.search.lower()
            todos = [
                t for t in todos
                if search_lower in t["title"].lower()
                or (t["description"] and search_lower in t["description"].lower())
            ]
        
        return todos


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
def read_root():
    """API information and available endpoints."""
    return {
        "message": "Todo List API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "todos": "/todos",
            "stats": "/stats"
        }
    }


@app.post(
    "/todos",
    response_model=TodoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Todos"],
    summary="Create a new todo"
)
def create_todo(
    todo: TodoCreate,
    user: str = Depends(get_current_user)
):
    """
    Create a new todo item.
    
    Requires authentication via API key.
    """
    global todo_id_counter
    
    todo_id = todo_id_counter
    todo_id_counter += 1
    
    now = datetime.now()
    
    todo_data = {
        "id": todo_id,
        **todo.model_dump(),
        "completed": False,
        "created_at": now,
        "updated_at": now,
        "created_by": user
    }
    
    todos_db[todo_id] = todo_data
    return todo_data


@app.get(
    "/todos",
    response_model=List[TodoResponse],
    tags=["Todos"],
    summary="List all todos"
)
def list_todos(
    user: str = Depends(get_current_user),
    pagination: PaginationParams = Depends(),
    filters: TodoFilters = Depends()
):
    """
    List todos with filtering and pagination.
    
    Users see only their own todos (except admin who sees all).
    """
    # Get todos for this user
    if user == "admin":
        todos = list(todos_db.values())
    else:
        todos = [t for t in todos_db.values() if t["created_by"] == user]
    
    # Apply filters
    todos = filters.apply(todos)
    
    # Sort by creation date (newest first)
    todos.sort(key=lambda x: x["created_at"], reverse=True)
    
    # Apply pagination
    return todos[pagination.skip : pagination.skip + pagination.limit]


@app.get(
    "/todos/summary",
    response_model=List[TodoSummary],
    tags=["Todos"],
    summary="Get todos summary"
)
def list_todos_summary(
    user: str = Depends(get_current_user),
    filters: TodoFilters = Depends()
):
    """
    Get a minimal summary of todos (useful for lists).
    """
    # Get todos for this user
    if user == "admin":
        todos = list(todos_db.values())
    else:
        todos = [t for t in todos_db.values() if t["created_by"] == user]
    
    # Apply filters
    todos = filters.apply(todos)
    
    return todos


@app.get(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Get a specific todo"
)
def get_todo_by_id(todo: dict = Depends(get_todo)):
    """
    Get a single todo by ID.
    
    Users can only access their own todos.
    """
    return todo


@app.put(
    "/todos/{todo_id}",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Update a todo"
)
def update_todo(
    todo_update: TodoUpdate,
    todo: dict = Depends(get_todo),
    user: str = Depends(get_current_user)
):
    """
    Update a todo (partial update).
    
    Only provided fields will be updated.
    Users can only update their own todos.
    """
    # Update only provided fields
    update_data = todo_update.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        todo[field] = value
    
    todo["updated_at"] = datetime.now()
    
    return todo


@app.patch(
    "/todos/{todo_id}/complete",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Mark todo as complete"
)
def complete_todo(todo: dict = Depends(get_todo)):
    """
    Mark a todo as completed.
    
    Convenience endpoint for the common action of completing a todo.
    """
    todo["completed"] = True
    todo["updated_at"] = datetime.now()
    return todo


@app.patch(
    "/todos/{todo_id}/uncomplete",
    response_model=TodoResponse,
    tags=["Todos"],
    summary="Mark todo as incomplete"
)
def uncomplete_todo(todo: dict = Depends(get_todo)):
    """Mark a todo as not completed."""
    todo["completed"] = False
    todo["updated_at"] = datetime.now()
    return todo


@app.delete(
    "/todos/{todo_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Todos"],
    summary="Delete a todo"
)
def delete_todo(todo_id: int, todo: dict = Depends(get_todo)):
    """
    Delete a todo.
    
    Users can only delete their own todos.
    """
    del todos_db[todo_id]


@app.get(
    "/stats",
    response_model=StatsResponse,
    tags=["Statistics"],
    summary="Get todo statistics"
)
def get_stats(user: str = Depends(get_current_user)):
    """
    Get statistics about todos.
    
    Shows counts by completion status and priority.
    """
    # Get todos for this user
    if user == "admin":
        todos = list(todos_db.values())
    else:
        todos = [t for t in todos_db.values() if t["created_by"] == user]
    
    total = len(todos)
    completed = sum(1 for t in todos if t["completed"])
    
    by_priority = {}
    for priority in Priority:
        by_priority[priority.value] = sum(
            1 for t in todos if t["priority"] == priority
        )
    
    return {
        "total": total,
        "completed": completed,
        "pending": total - completed,
        "by_priority": by_priority
    }


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "total_todos": len(todos_db)
    }
