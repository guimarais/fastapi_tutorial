from fastapi import FastAPI

app = FastAPI()

# Hello world endpoint
@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
