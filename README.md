# Demo Chat Vibe Coding

A demo chat application built with FastAPI.

## Installation

1. Clone the repository:

```bash
git clone https://github.com/rodrigo2019/demo_chat_vibe_coding.git
cd demo_chat_vibe_coding
```

2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the virtual environment:

```bash
# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -e .
```

## Development

Install development dependencies:

```bash
pip install -e ".[dev]"
```

## Project Structure

```text
demo_chat_vibe_coding/
├── pyproject.toml
├── README.md
└── .gitignore
```

## Dependencies

- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI applications
- **Pydantic**: Data validation using Python type hints

## Development Dependencies

- **pytest**: Testing framework
- **pytest-asyncio**: AsyncIO support for pytest
- **httpx**: HTTP client for testing
- **black**: Code formatter
- **flake8**: Code linter
- **mypy**: Static type checker
