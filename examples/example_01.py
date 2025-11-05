"""
Example 01: Hello World
Your first FastAPI application
"""

from fastapi import FastAPI

# Create a FastAPI instance
app = FastAPI()


# Define a route with a path operation decorator
@app.get("/")
def read_root():
    """
    Root endpoint that returns a simple greeting.
    The @app.get("/") decorator tells FastAPI this function handles GET requests to "/"
    """
    return {"message": "Hello World"}


@app.get("/hello/{name}")
def greet_name(name: str):
    """
    Simple endpoint that greets a specific name.
    Introduces the concept of path parameters.
    """
    return {"message": f"Hello {name}"}
