# 🛠️ Development Setup Guide

## Prerequisites

- Python 3.9+
- pip
- virtualenv (recommended)

## Installation

### 1. Clone/Download Project
```bash
cd bundling_app
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Development Dependencies
```bash
pip install pytest pytest-cov black flake8 mypy
```

## Running the Application

### Development Mode
```bash
streamlit run main.py
```

### With Auto-reload
```bash
streamlit run main.py --server.runOnSave true
```

### Custom Port
```bash
streamlit run main.py --server.port 8080
```

## Code Quality Tools

### Code Formatting (Black)
```bash
# Format all Python files
black .

# Check without modifying
black --check .
```

### Linting (Flake8)
```bash
# Check all files
flake8 .

# Ignore specific rules
flake8 --ignore=E501,W503 .
```

### Type Checking (MyPy)
```bash
# Check types
mypy modules/ components/

# Strict mode
mypy --strict modules/
```

## Testing

### Run All Tests
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=modules --cov=components --cov-report=html
```

### Run Specific Test File
```bash
pytest tests/test_bundling.py
```

### Run Specific Test
```bash
pytest tests/test_bundling.py::TestAHP::test_calculate_ahp_weights_2x2
```

### Verbose Mode
```bash
pytest -v
```

## Project Structure Best Practices

### Adding New Module

1. Create file in `modules/`
```bash
touch modules/new_module.py
```

2. Implement functions
```python
# modules/new_module.py
"""
New Module Description
"""

def new_function():
    """Function docstring"""
    pass
```

3. Update `modules/__init__.py`
```python
from .new_module import new_function

__all__ = [
    # ... existing
    'new_function'
]
```

4. Write tests
```python
# tests/test_new_module.py
from modules.new_module import new_function

def test_new_function():
    result = new_function()
    assert result is not None
```

### Adding New Component

1. Create file in `components/`
```bash
touch components/new_component.py
```

2. Implement UI component
```python
# components/new_component.py
import streamlit as st

def render_new_component():
    """Render new UI component"""
    st.write("New Component")
```

3. Update `components/__init__.py`

4. Use in main.py
```python
from components import render_new_component
render_new_component()
```

## Code Style Guidelines

### Naming Conventions

- **Files**: `snake_case.py`
- **Classes**: `PascalCase`
- **Functions**: `snake_case()`
- **Constants**: `UPPER_SNAKE_CASE`
- **Private**: `_leading_underscore()`

### Docstrings

```python
def function_name(param1, param2):
    """
    Brief description
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ValueError: When something is wrong
    """
    pass
```

### Imports Order

```python
# 1. Standard library
import os
import sys

# 2. Third-party
import streamlit as st
import pandas as pd

# 3. Local
from modules import calculate_ahp_weights
from config import APP_TITLE
```

## Debugging

### Streamlit Debug Mode
```bash
streamlit run main.py --logger.level=debug
```

### Python Debugger
```python
import pdb

def problematic_function():
    pdb.set_trace()  # Breakpoint
    # ... code
```

### Print Session State
```python
# In main.py atau any page
st.write("DEBUG: Session State")
st.write(st.session_state)
```

## Performance Profiling

### Profile Function
```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Your code here
result = expensive_function()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumtime')
stats.print_stats(10)
```

### Memory Profiling
```bash
pip install memory_profiler

# Add @profile decorator
from memory_profiler import profile

@profile
def memory_intensive_function():
    pass

# Run
python -m memory_profiler your_script.py
```

## Git Workflow

### Initial Setup
```bash
git init
git add .
git commit -m "Initial commit: Modular bundling app"
```

### Feature Development
```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes
git add .
git commit -m "Add: New feature description"

# Merge back
git checkout main
git merge feature/new-feature
```

### Commit Message Convention
```
Type: Brief description

- Detailed change 1
- Detailed change 2

Types: Add, Update, Fix, Refactor, Docs, Test
```

## Common Issues & Solutions

### Issue: ModuleNotFoundError
```
Solution: Check sys.path or use relative imports
```

### Issue: Session State Lost
```python
# Solution: Initialize in main.py
from modules.utils import initialize_session_state
initialize_session_state()
```

### Issue: Cache Not Working
```python
# Solution: Use hash_funcs for unhashable types
@st.cache_data(hash_funcs={pd.DataFrame: lambda x: x.shape})
def process_data(df):
    return result
```

### Issue: Import Circular Dependency
```python
# Solution: Use lazy import
def function_that_needs_module():
    from modules import something  # Import inside function
    return something()
```

## Deployment Checklist

- [ ] All tests passing (`pytest`)
- [ ] Code formatted (`black .`)
- [ ] No linting errors (`flake8`)
- [ ] Type hints checked (`mypy`)
- [ ] Documentation updated
- [ ] requirements.txt complete
- [ ] .gitignore configured
- [ ] Environment variables set
- [ ] Sample data tested
- [ ] Error handling robust

## VS Code Configuration

Create `.vscode/settings.json`:
```json
{
    "python.formatting.provider": "black",
    "python.linting.enabled": true,
    "python.linting.flake8Enabled": true,
    "python.testing.pytestEnabled": true,
    "editor.formatOnSave": true,
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true
    }
}
```

## Useful Commands Cheatsheet

```bash
# Run app
streamlit run main.py

# Test
pytest -v

# Format code
black .

# Lint
flake8 .

# Type check
mypy modules/

# Coverage report
pytest --cov=. --cov-report=html

# Clean cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Install all dev dependencies
pip install -r requirements.txt pytest black flake8 mypy
```

## Resources

- [Streamlit Docs](https://docs.streamlit.io)
- [Pandas Docs](https://pandas.pydata.org/docs/)
- [pytest Docs](https://docs.pytest.org/)
- [Black Formatter](https://black.readthedocs.io/)

---

Happy Coding! 🚀
