# Contributing to Tzaruf

First off, thank you for considering contributing to Tzaruf! It's people like you that make Tzaruf a great tool.

## 🌟 Ways to Contribute

- **Report bugs** - Found a bug? Open an issue
- **Suggest features** - Have an idea? We'd love to hear it
- **Improve documentation** - Help others understand Tzaruf better
- **Write code** - Fix bugs or implement features
- **Write tests** - Improve test coverage
- **Share Tzaruf** - Star the repo, write blog posts, tweet about it

## 🚀 Getting Started

### 1. Fork and Clone

```bash
git clone https://github.com/YOUR_USERNAME/tzaruf.git
cd tzaruf
```

### 2. Install Dependencies

```bash
# Install Poetry if you haven't
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Install pre-commit hooks
poetry run pre-commit install
```

### 3. Create a Branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

## 💻 Development Workflow

### Running Tests

```bash
# All tests
poetry run pytest

# With coverage
poetry run pytest --cov=tzaruf

# Specific test file
poetry run pytest tests/unit/test_forge.py

# Watch mode
poetry run pytest-watch
```

### Code Quality

We use several tools to maintain code quality:

```bash
# Format code
poetry run black src tests
poetry run isort src tests

# Lint
poetry run ruff check src tests

# Type checking
poetry run mypy src

# Security scan
poetry run bandit -r src
```

### Pre-commit Hooks

Pre-commit hooks run automatically before each commit:

```bash
# Run manually
poetry run pre-commit run --all-files
```

## 📝 Code Style

- **Python 3.11+** - Use modern Python features
- **Type hints** - All functions should have type hints
- **Docstrings** - All public APIs should have docstrings (Google style)
- **100 chars** - Line length limit
- **Black** - Auto-formatting
- **isort** - Import sorting

### Example

```python
from pathlib import Path
from typing import Optional

import structlog

logger = structlog.get_logger(__name__)


async def convert_document(
    input_path: Path,
    output_path: Path,
    *,
    quality: int = 85,
) -> bool:
    """Convert a document to PDF.

    Args:
        input_path: Path to input file
        output_path: Path to output file
        quality: Compression quality (1-100)

    Returns:
        True if successful, False otherwise

    Examples:
        >>> await convert_document(
        ...     Path("input.docx"),
        ...     Path("output.pdf"),
        ...     quality=90
        ... )
    """
    logger.info("Converting document", input=str(input_path))
    # Implementation here
    return True
```

## 🧪 Writing Tests

- **Coverage** - Aim for 90%+ test coverage
- **Pytest** - Use pytest for all tests
- **Fixtures** - Use fixtures for common test data
- **Markers** - Use markers for slow tests

```python
import pytest
from pathlib import Path

def test_conversion_success():
    """Test successful document conversion."""
    # Arrange
    input_path = Path("test.docx")
    output_path = Path("test.pdf")

    # Act
    result = convert(input_path, output_path)

    # Assert
    assert result.success is True
    assert output_path.exists()

@pytest.mark.slow
def test_large_file_conversion():
    """Test conversion of large files."""
    # Test implementation
    pass
```

## 📚 Documentation

### Docstrings

Use Google-style docstrings:

```python
def function(arg1: str, arg2: int) -> bool:
    """Short description.

    Longer description explaining the function's purpose and behavior.

    Args:
        arg1: Description of arg1
        arg2: Description of arg2

    Returns:
        Description of return value

    Raises:
        ValueError: Description of when this is raised

    Examples:
        >>> function("hello", 42)
        True
    """
```

### README and Guides

- Keep it concise and clear
- Use examples
- Test all code examples

## 🐛 Reporting Bugs

Use the GitHub issue tracker:

1. **Search first** - Check if the bug is already reported
2. **Use template** - Fill out the bug report template
3. **Be specific** - Provide minimal reproducible example
4. **Include info** - OS, Python version, Tzaruf version

## 💡 Suggesting Features

1. **Check existing** - Look at open issues and discussions
2. **Explain use case** - Why is this needed?
3. **Propose solution** - How should it work?
4. **Consider scope** - Is it in scope for Tzaruf?

## 🔀 Pull Request Process

1. **Update tests** - Add tests for new features
2. **Update docs** - Update README and docstrings
3. **Run checks** - Ensure all checks pass
4. **Small PRs** - Keep PRs focused and manageable
5. **Description** - Explain what and why

### PR Checklist

- [ ] Tests added/updated and passing
- [ ] Documentation updated
- [ ] Code formatted (black, isort)
- [ ] Type hints added
- [ ] No linting errors
- [ ] CHANGELOG.md updated (for features)
- [ ] Commit messages are clear

### Commit Messages

Use conventional commits:

```
feat: add support for EPUB format
fix: correct OCR confidence calculation
docs: improve installation instructions
test: add tests for merge operation
refactor: simplify converter factory
```

## 🎯 Project Goals

Keep these in mind when contributing:

1. **Cross-platform** - Must work on Linux, macOS, Windows
2. **No Office required** - Pure Python, no Microsoft Office
3. **Production ready** - Reliable, tested, documented
4. **Developer friendly** - Easy to use and extend
5. **Fast** - Optimized for performance

## 🤔 Questions?

- **GitHub Discussions** - Ask questions
- **Discord** - Join our community
- **Email** - Contact maintainers

## 📜 Code of Conduct

Be respectful, inclusive, and professional. We're all here to make Tzaruf better.

---

**Thank you for contributing to Tzaruf! 🙏**

