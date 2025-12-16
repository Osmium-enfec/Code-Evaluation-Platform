"""CONTRIBUTING guide for the project."""

# Contributing to Code Evaluation Platform

We welcome contributions! Please follow these guidelines.

## Development Setup

1. **Fork and clone the repository**:

```bash
git clone https://github.com/YOUR-USERNAME/code-evaluation-platform.git
cd code-evaluation-platform
```

2. **Setup development environment**:

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

3. **Setup Docker (optional but recommended)**:

```bash
./quickstart.sh
```

## Code Standards

### Formatting

- Use **Black** for code formatting
- Use **isort** for import sorting
- Use **flake8** for linting
- Use **mypy** for type checking

Run all checks:

```bash
make lint
```

Auto-fix formatting:

```bash
black .
isort .
```

### Type Hints

All functions must have type hints:

```python
def process_submission(submission_id: str) -> dict[str, Any]:
    """Process a submission."""
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def calculate_score(passed: int, total: int) -> float:
    """
    Calculate percentage score from test results.

    Args:
        passed: Number of passed tests
        total: Total number of tests

    Returns:
        Score as percentage (0-100)
    """
    pass
```

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run specific test file
pytest tests/test_api.py -v

# Run specific test
pytest tests/test_api.py::test_health_check -v
```

### Writing Tests

```python
def test_my_feature(client: TestClient, db: Session):
    """Test description."""
    # Arrange
    user = User(username="test", email="test@example.com")
    db.add(user)
    db.commit()

    # Act
    response = client.post("/submissions", json={...})

    # Assert
    assert response.status_code == 201
```

Test coverage must be > 80% for new code.

## Commit Messages

Use conventional commit format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

Examples:

```
feat(api): add submission scoring endpoint
fix(worker): handle timeout in sandbox runner
docs: update deployment guide
```

## Pull Request Process

1. **Create feature branch**:

```bash
git checkout -b feature/my-feature
```

2. **Make changes and test**:

```bash
make lint
make test
```

3. **Commit with conventional messages**:

```bash
git commit -m "feat(worker): improve sandbox isolation"
```

4. **Push and create PR**:

```bash
git push origin feature/my-feature
```

5. **PR Checklist**:
   - [ ] Tests pass locally
   - [ ] New tests added
   - [ ] Code formatted with Black
   - [ ] Type hints added
   - [ ] Docstrings updated
   - [ ] CHANGELOG.md updated
   - [ ] No hard-coded secrets

## Code Review Process

- Minimum 1 approval required
- CI checks must pass
- Coverage must not decrease
- No blocking conversations

## Project Structure

Respect the existing structure:

```
├── api/              # FastAPI application
├── worker/           # Celery tasks
├── core/            # Shared logic
├── docker/          # Containerization
├── migrations/      # Database migrations
└── tests/           # Test suite
```

## Adding Features

### New API Endpoint

1. Create schema in `api/schemas/`
2. Create router in `api/routers/`
3. Include router in `api/main.py`
4. Add tests in `tests/`
5. Update API documentation

### New Database Model

1. Create model in `core/models/`
2. Import in `core/models/__init__.py`
3. Create migration: `alembic revision --autogenerate`
4. Add to `Base.metadata` in migrations
5. Update schemas and routers

### New Worker Task

1. Create task in `worker/tasks/`
2. Register in `worker/celery.py`
3. Add retry logic and error handling
4. Test with Celery test utilities
5. Add monitoring and logging

## Documentation

- Update README.md for user-facing changes
- Update DEPLOYMENT.md for infrastructure changes
- Add inline comments for complex logic
- Keep docstrings up-to-date

## Performance

- Profile before optimizing
- Use database indexes wisely
- Cache when appropriate
- Batch operations when possible
- Monitor resource usage

## Security

- Never commit secrets
- Validate all inputs
- Use parameterized queries
- Sanitize user data
- Follow OWASP guidelines

## Reporting Issues

When reporting bugs:

1. Check if issue already exists
2. Include minimal reproduction
3. Specify Python version and OS
4. Attach logs/error messages
5. Describe expected behavior

## Getting Help

- Check documentation in README.md
- Search closed issues
- Ask questions in discussions
- Contact maintainers

## License

By contributing, you agree your code will be licensed under MIT License.

## Recognition

Contributors will be recognized in:

- CONTRIBUTORS.md
- Release notes
- GitHub contributors page

Thank you for contributing! 🎉
