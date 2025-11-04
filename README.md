# Small tutorial for FastAPI

## What is FastAPI?

FastAPI is a modern, fast (high-performance) web framework for building APIs with Python 3.7+ based on standard Python type hints. It's designed to be easy to use, fast to code, and production-ready.

## Installation

First, install FastAPI and an ASGI(Asynchronous Server Gateway Interface) server, in this case, Uvicorn:

Using pip:
```bash
pip install fastapi uvicorn
```

Or using uv:
```bash
uv add fastapi uvicorn
```

## Creating a Simple API

Create a new Python file, e.g., `main.py`, and add the following code:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
```

This code creates a simple FastAPI application with a single endpoint that returns a JSON response.

## Running the Application

To run the FastAPI application, use Uvicorn. Open your terminal and run the following command:

```bash
uvicorn main:app --reload
```

or, if you are using uv:

```bash
uv run uvicorn main:app --reload
```

The `--reload` flag makes the server restart after code changes, which is useful during development.

The application will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Exploring Your API

FastAPI automatically generates interactive API documentation:

Swagger UI: Visit http://127.0.0.1:8000/docs
ReDoc: Visit http://127.0.0.1:8000/redoc

These interfaces let you test your endpoints directly in the browser!
