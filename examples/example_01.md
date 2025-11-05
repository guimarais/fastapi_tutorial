# Example 01: Hello World

## Overview

This is your first FastAPI application. It demonstrates the absolute basics of creating a web API.

## Key Concepts

### 1. FastAPI Instance

```python
app = FastAPI()
```

The `app` object is your application. It's the core of FastAPI and handles all routing and requests.

### 2. Path Operation Decorator

```python
@app.get("/")
```

This is a **decorator** that tells FastAPI:
- `@app` - Use this FastAPI instance
- `.get` - This handles HTTP GET requests
- `("/")` - The path/route is the root URL

### 3. Path Operation Function

```python
def read_root():
    return {"message": "Hello World"}
```

This function runs when someone visits the route. FastAPI automatically converts the dictionary to JSON.

### 4. Path Parameters

```python
@app.get("/hello/{name}")
def greet_name(name: str):
```

`{name}` in the path is a **path parameter**. FastAPI extracts it from the URL and passes it to your function.

## Running the Application

```bash
uv run uvicorn example_01:app --reload
```

- `example_01:app` - Import the `app` object from `example_01.py`
- `--reload` - Auto-restart when code changes (development only)

## Testing

Visit these URLs:
- `http://localhost:8000/` - Returns: `{"message": "Hello World"}`
- `http://localhost:8000/hello/Alice` - Returns: `{"message": "Hello Alice"}`
- `http://localhost:8000/docs` - Interactive API documentation

## What's Happening Behind the Scenes?

1. FastAPI receives an HTTP request
2. It matches the URL path to a route
3. It calls the corresponding function
4. It converts the return value to JSON
5. It sends the JSON response back to the client

## Next Steps

In Example 02, we'll explore path parameters in more detail and learn about data validation.
