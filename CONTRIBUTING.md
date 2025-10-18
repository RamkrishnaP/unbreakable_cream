# 🤝 Contributing to Slurpp Sales AI Agent

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Submitting Changes](#submitting-changes)
- [Adding New Features](#adding-new-features)

## 📜 Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- Git
- Google Gemini API key
- Basic understanding of:
  - Python programming
  - Pydantic
  - SQL
  - LLM concepts

### First Contribution

1. **Fork the repository**
   ```bash
   # Click "Fork" on GitHub
   ```

2. **Clone your fork**
   ```bash
   git clone https://github.com/YOUR_USERNAME/slurpp-sales-agent.git
   cd slurpp-sales-agent
   ```

3. **Set up development environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

4. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 🛠️ Development Setup

### Install Development Dependencies

Create `requirements-dev.txt`:
```txt
pytest>=7.0.0
pytest-cov>=4.0.0
black>=23.0.0
flake8>=6.0.0
mypy>=1.0.0
ipython>=8.0.0
```

Install:
```bash
pip install -r requirements-dev.txt
```

### Pre-commit Checks

Before committing, run:

```bash
# Format code
black *.py

# Check style
flake8 *.py --max-line-length=100

# Type checking
mypy *.py --ignore-missing-imports

# Run tests
pytest test_agent.py -v
```

## 📁 Project Structure

```
slurpp-sales-agent/
├── main.py              # Main orchestrator
├── perception.py        # Perception layer
├── memory.py           # Memory layer
├── decision.py         # Decision layer
├── action.py           # Action layer
├── mcp_server.py       # MCP server
├── models.py           # Pydantic models
├── test_agent.py       # Unit tests
├── demo.py             # Demo script
├── generate_data.py    # Data generator
├── README.md           # Main documentation
├── ARCHITECTURE.md     # Architecture docs
├── CONTRIBUTING.md     # This file
└── requirements.txt    # Dependencies
```

### File Responsibilities

| File | Responsibility | Modify When |
|------|---------------|-------------|
| `models.py` | Data structures | Adding new data types |
| `perception.py` | Input understanding | Changing entity extraction |
| `memory.py` | Context management | Changing memory strategy |
| `decision.py` | SQL generation | Changing reasoning logic |
| `action.py` | Query execution | Adding new actions |
| `mcp_server.py` | Tool interfaces | Adding new tools |
| `main.py` | Orchestration | Changing flow logic |

## 💻 Coding Standards

### Python Style Guide

Follow **PEP 8** with these specific rules:

```python
# ✅ Good
def extract_facts(user_input: str) -> PerceptionOutput:
    """
    Extract key facts from user input.

    Args:
        user_input: Raw user question

    Returns:
        Structured PerceptionOutput
    """
    logger.info(f"Extracting from: {user_input[:50]}")
    # ... implementation
    return output

# ❌ Bad - no types, no docstring
def extract_facts(input):
    return something
```

### Naming Conventions

- **Classes**: `PascalCase` (e.g., `PerceptionLayer`)
- **Functions**: `snake_case` (e.g., `extract_facts`)
- **Variables**: `snake_case` (e.g., `user_input`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `MAX_TURNS`)
- **Private**: Prefix with `_` (e.g., `_internal_method`)

### Documentation

#### Docstrings

Use Google-style docstrings:

```python
def process_query(self, user_input: str, context: Dict) -> ActionResult:
    """
    Process user query through cognitive pipeline.

    Args:
        user_input: User's natural language question
        context: Additional context dictionary

    Returns:
        ActionResult containing execution outcome

    Raises:
        ValueError: If user_input is empty

    Example:
        >>> result = agent.process_query("What are sales?")
        >>> print(result.message)
    """
```

#### Inline Comments

```python
# Good - Explain WHY, not WHAT
# Use keyword matching as vector DB not yet implemented
scored_facts = [(overlap * fact.importance, fact) for fact in self.facts]

# Bad - Obvious what the code does
# Loop through facts
for fact in self.facts:
    ...
```

### Pydantic Models

Always use Pydantic for data structures:

```python
from pydantic import BaseModel, Field
from typing import Optional

class MyModel(BaseModel):
    """Description of what this model represents."""

    required_field: str
    optional_field: Optional[int] = None
    validated_field: float = Field(ge=0.0, le=1.0, description="Must be 0-1")

    class Config:
        json_schema_extra = {
            "example": {
                "required_field": "test",
                "validated_field": 0.5
            }
        }
```

### Logging

Use structured logging:

```python
import logging
logger = logging.getLogger(__name__)

# Good - Informative, structured
logger.info(f"Processing query: user_id={user_id}, query_len={len(query)}")
logger.error(f"Database error: {e}", exc_info=True)

# Bad - Not informative
logger.info("Processing")
logger.error("Error")
```

## 🧪 Testing Guidelines

### Writing Tests

Every new feature must include tests:

```python
# test_new_feature.py
import pytest
from models import MyNewModel

class TestNewFeature:
    """Test suite for new feature."""

    def setup_method(self):
        """Setup before each test."""
        self.model = MyNewModel()

    def test_basic_functionality(self):
        """Test basic operation."""
        result = self.model.process("input")
        assert result is not None
        assert result.success is True

    def test_edge_case(self):
        """Test edge case handling."""
        with pytest.raises(ValueError):
            self.model.process("")

    def test_with_mock(self, mocker):
        """Test with mocked dependencies."""
        mock_llm = mocker.patch('module.llm_call')
        mock_llm.return_value = "mocked response"
        # ... test with mock
```

### Test Coverage

Aim for >80% coverage:

```bash
pytest --cov=. --cov-report=html
open htmlcov/index.html
```

### Test Categories

1. **Unit Tests**: Test individual functions/classes
2. **Integration Tests**: Test layer interactions
3. **End-to-End Tests**: Test complete workflows

## 📤 Submitting Changes

### Commit Messages

Follow conventional commits:

```bash
# Format: <type>(<scope>): <subject>

# Examples:
feat(perception): add multi-language entity extraction
fix(memory): resolve memory leak in conversation history
docs(readme): update installation instructions
test(decision): add tests for context-aware queries
refactor(action): simplify query execution logic
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `style`: Formatting
- `perf`: Performance improvement

### Pull Request Process

1. **Create PR**
   ```bash
   git push origin feature/your-feature-name
   # Then create PR on GitHub
   ```

2. **PR Template**
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update

   ## Testing
   - [ ] Unit tests added/updated
   - [ ] All tests passing
   - [ ] Manual testing completed

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Docstrings added/updated
   - [ ] README updated (if needed)
   - [ ] No console.log or debug prints
   ```

3. **Review Process**
   - Wait for maintainer review
   - Address feedback
   - Update PR as needed
   - Once approved, it will be merged

## ✨ Adding New Features

### Adding a New Cognitive Layer

1. **Create new file**: `your_layer.py`
2. **Define interface**:
   ```python
   class YourLayer:
       def __init__(self, dependencies):
           self.logger = logging.getLogger(__name__)

       def process(self, input_data) -> OutputModel:
           """Process logic here."""
           pass
   ```
3. **Add Pydantic models** in `models.py`
4. **Write tests** in `test_agent.py`
5. **Integrate** in `main.py`
6. **Update documentation**

### Adding MCP Tools

1. **Add tool handler** in `mcp_server.py`:
   ```python
   def your_new_tool(self, arg1: str, arg2: int) -> Dict:
       """
       Tool description.

       Args:
           arg1: Description
           arg2: Description

       Returns:
           Tool result dictionary
       """
       # Implementation
       return {"result": "..."}
   ```

2. **Register tool**:
   ```python
   def _register_tools(self):
       return {
           # ... existing tools
           "your_new_tool": {
               "description": "What this tool does",
               "parameters": {
                   "arg1": "string - Description",
                   "arg2": "int - Description"
               },
               "handler": self.your_new_tool
           }
       }
   ```

3. **Add tests**
4. **Update README**

### Extending Perception

To add new entity types:

1. Update prompt in `perception.py`
2. Add fields to `PerceptionOutput` in `models.py`
3. Update extraction logic
4. Add tests

### Customizing Memory Strategy

1. Subclass `MemoryLayer`
2. Override `recall()` method
3. Add new storage mechanisms
4. Maintain interface compatibility

## 🐛 Reporting Bugs

Use GitHub Issues with this template:

```markdown
**Describe the bug**
Clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Run command '...'
2. Enter query '...'
3. See error

**Expected behavior**
What you expected to happen.

**Actual behavior**
What actually happened.

**Environment:**
- OS: [e.g., macOS 12]
- Python version: [e.g., 3.10]
- Package versions: [from pip list]

**Logs**
```
Paste relevant logs here
```

**Additional context**
Any other relevant information.
```

## 💡 Feature Requests

Use GitHub Issues:

```markdown
**Feature Description**
Clear description of the proposed feature.

**Use Case**
Why is this feature needed? What problem does it solve?

**Proposed Solution**
How you envision this working.

**Alternatives Considered**
Other approaches you've thought about.

**Additional Context**
Mockups, examples, references, etc.
```

## 📞 Getting Help

- **Documentation**: Check README, ARCHITECTURE, SETUP docs
- **Issues**: Search existing GitHub issues
- **Discussions**: Use GitHub Discussions for questions
- **Email**: [your-email@example.com]

## 🏆 Recognition

Contributors will be:
- Listed in README
- Mentioned in release notes
- Given credit in documentation

## 📄 License

By contributing, you agree that your contributions will be licensed under the same license as the project (MIT License).

---

Thank you for contributing to Slurpp Sales AI Agent! 🎉
