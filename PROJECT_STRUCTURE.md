# FastAPI Tutorial - Project Structure

## Directory Layout

```
fastapi-tutorial/
│
├── README.md                    # Main tutorial overview
├── PROJECT_STRUCTURE.md         # This file
├── pyproject.toml               # Project dependencies (uv)
├── .gitignore                   # Git ignore file
│
├── examples/                    # All tutorial examples
│   ├── example_01.py            # Hello World
│   ├── example_01.md            # Explanation for example 01
│   ├── example_02.py            # Path Parameters
│   ├── example_02.md
│   ├── example_03.py            # Query Parameters
│   ├── example_03.md
│   ├── example_04.py            # Request Body
│   ├── example_04.md
│   ├── example_05.py            # Response Models
│   ├── example_05.md
│   ├── example_06.py            # Status Codes
│   ├── example_06.md
│   ├── example_07.py            # Path Operations
│   ├── example_07.md
│   ├── example_08.py            # Dependencies
│   ├── example_08.md
│   ├── example_09.py            # Error Handling
│   ├── example_09.md
│   ├── example_10.py            # Complete Todo API
│   └── example_10.md
│
└── tests/                       # Unit tests (optional)
    ├── __init__.py
    ├── test_example_01.py
    ├── test_example_02.py
    └── ...
```

## Setup Instructions

### 1. Clone or Create Repository

```bash
# If starting from scratch
mkdir fastapi-tutorial
cd fastapi-tutorial
git init
```

### 2. Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verify installation
uv --version
```

### 3. Initialize Project

```bash
# Create pyproject.toml and install dependencies
uv init
uv add fastapi uvicorn[standard]
```

### 4. Project Structure

Create the following structure:

```bash
# Create directories
mkdir examples tests

# Copy all example files to examples/
# Copy all .md files to examples/
```

### 5. Running Examples

Each example can be run independently:

```bash
# Run example 01
uv run uvicorn examples.example_01:app --reload

# Run example 10 (complete app)
uv run uvicorn examples.example_10:app --reload

# The --reload flag auto-restarts the server when code changes
```

Then visit:
- **Application**: `http://localhost:8000`
- **Interactive docs**: `http://localhost:8000/docs`
- **Alternative docs**: `http://localhost:8000/redoc`

### 6. Running Tests (Optional)

If you create tests:

```bash
# Install test dependencies
uv add --dev pytest httpx pytest-asyncio

# Run tests
uv run pytest
```

## File Organization

### Python Files (.py)

All example files follow this pattern:

```python
"""
Example XX: Title
Brief description of what this example demonstrates.
"""

# Imports
from fastapi import FastAPI

# Application setup
app = FastAPI()

# Code examples
@app.get("/")
def root():
    return {"message": "Example"}
```

### Markdown Files (.md)

Each example has an accompanying markdown file with:

1. **Overview** - What's new in this example
2. **Key Concepts** - Main ideas explained
3. **Code Examples** - Highlighted code snippets
4. **Testing** - How to test the example
5. **Best Practices** - Tips and recommendations
6. **Next Steps** - What to learn next

## Learning Path

Follow the examples in order:

1. **Basics (01-03)**: Learn routes, parameters
2. **Request Handling (04-06)**: Bodies, responses, status codes
3. **Advanced (07-09)**: Operations, dependencies, errors
4. **Real-World (10)**: Complete application

## Git Setup

Create a `.gitignore` file:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.venv/
ENV/
build/
dist/
*.egg-info/

# uv
.uv/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Testing
.pytest_cache/
.coverage
htmlcov/
```

Then:

```bash
git add .
git commit -m "Initial commit: FastAPI tutorial"
```

## Tips

1. **Start Fresh**: Run each example independently to see it in isolation
2. **Read Documentation**: Each .md file explains the concepts in detail
3. **Experiment**: Modify examples to test your understanding
4. **Use Docs**: Visit `/docs` for each example to see the interactive API
5. **Build On It**: Use example 10 as a starting point for your own projects

## Common Commands

```bash
# Start an example
uv run uvicorn examples.example_XX:app --reload

# Add a new dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name

# Remove a dependency
uv remove package-name

# Update dependencies
uv lock --upgrade

# Run tests
uv run pytest

# Run with specific Python version
uv run --python 3.11 uvicorn examples.example_01:app
```

## Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
# macOS/Linux
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use a different port
uv run uvicorn examples.example_01:app --port 8001
```

### Module Not Found

```bash
# Make sure you're in the project root
cd fastapi-tutorial

# Reinstall dependencies
uv sync
```

### Import Errors

```bash
# Run from project root, not from examples/
# Correct:
uv run uvicorn examples.example_01:app --reload

# Wrong:
cd examples
uvicorn example_01:app --reload  # This won't work
```

## Next Steps

After completing the tutorial:

1. **Database Integration**: Learn SQLAlchemy with FastAPI
2. **Authentication**: Implement JWT tokens
3. **Testing**: Write comprehensive tests
4. **Deployment**: Deploy with Docker
5. **Advanced Topics**: WebSockets, background tasks, middleware

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [uv Documentation](https://github.com/astral-sh/uv)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
