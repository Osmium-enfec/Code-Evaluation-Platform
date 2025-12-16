"""Project File Index and Quick Reference."""

# Code Evaluation Platform - File Index

## Quick Navigation

### 📖 Documentation

| File              | Purpose                                          |
| ----------------- | ------------------------------------------------ |
| `README.md`       | Overview, features, quick start, troubleshooting |
| `SUMMARY.md`      | Project summary and getting started (START HERE) |
| `API.md`          | API reference with curl examples                 |
| `ARCHITECTURE.md` | System design, data flow, scaling                |
| `DEPLOYMENT.md`   | Production deployment guide                      |
| `CONTRIBUTING.md` | Contribution guidelines                          |

### 🚀 Getting Started

1. **Read**: `SUMMARY.md` (5 min overview)
2. **Setup**: Run `./quickstart.sh` (automatic)
3. **Test**: `curl http://localhost:8000/health`
4. **Explore**: Visit `http://localhost:8000/docs`
5. **Reference**: Use `API.md` for endpoint examples

---

## Project Structure

### Root Configuration Files

```
.env.example          → Environment variables template
.flake8              → Code linting configuration
.gitignore           → Git ignore patterns
docker-compose.yml   → Local development orchestration
Makefile             → Development commands
pyproject.toml       → Python project configuration
pytest.ini           → Test runner configuration
requirements.txt     → Python dependencies
quickstart.sh        → Quick setup script
```

---

### API Service (`/api`)

**Purpose**: FastAPI web server for REST endpoints

```
api/
├── __init__.py              → API module initialization
├── main.py                  → FastAPI app factory (START HERE)
│   ├── create_app()        → Create and configure FastAPI app
│   └── uvicorn entry point
│
├── config/
│   ├── __init__.py
│   └── settings.py         → Environment configuration (Settings class)
│
├── dependencies/
│   └── __init__.py          → Dependency injection (get_db)
│
├── routers/                 → API endpoint handlers
│   ├── __init__.py
│   ├── health.py           → GET /health
│   ├── users.py            → POST /users, GET /users/{id}
│   ├── repositories.py      → POST /repositories, GET /repositories/{id}
│   └── submissions.py       → POST/GET /submissions, job queuing
│
└── schemas/                 → Pydantic request/response models
    ├── __init__.py
    ├── user.py             → UserCreate, UserResponse
    ├── repository.py       → RepositoryCreate, RepositoryResponse
    ├── submission.py       → SubmissionCreate, SubmissionResponse
    └── result.py           → ResultResponse
```

**Key Files to Read**:

- `main.py` - Application setup
- `routers/submissions.py` - Job queuing logic
- `config/settings.py` - Configuration management

---

### Worker Service (`/worker`)

**Purpose**: Celery worker for async job processing

```
worker/
├── __init__.py             → Worker module initialization
├── celery.py               → Celery app and task definitions (START HERE)
│   ├── celery_app          → Celery instance
│   └── evaluate_submission → Main task
│
├── tasks/
│   ├── __init__.py
│   └── submission_processor.py  → End-to-end submission evaluation
│       ├── Clone repo
│       ├── Run sandbox
│       ├── Parse results
│       ├── Calculate score
│       ├── Upload logs
│       └── Update database
│
└── sandbox/
    ├── __init__.py
    ├── runner.py           → Docker container execution
    │   ├── SandboxRunner   → Orchestrates test execution
    │   └── run()           → Execute tests in Docker
    │
    └── git_handler.py      → Repository cloning
        └── clone_repository → Git clone operations
```

**Key Files to Read**:

- `celery.py` - Task definitions
- `tasks/submission_processor.py` - Submission processing workflow
- `sandbox/runner.py` - Test execution logic

---

### Core Modules (`/core`)

**Purpose**: Shared utilities, models, and integrations

```
core/
├── __init__.py             → Module initialization
│
├── models/                 → SQLAlchemy ORM models
│   ├── __init__.py
│   ├── user.py             → User model
│   ├── repository.py       → Repository model
│   ├── submission.py       → Submission model (SubmissionStatus enum)
│   └── result.py           → Result model
│
├── db/                     → Database configuration
│   ├── __init__.py
│   └── database.py         → SQLAlchemy setup, SessionLocal, get_db()
│
├── github/                 → GitHub API integration
│   ├── __init__.py
│   └── client.py           → GitHubClient class
│       ├── parse_github_url → URL parsing
│       ├── repository_exists → Validate repo
│       └── get_repository_info → Fetch metadata
│
├── scoring/                → Test result analysis
│   ├── __init__.py
│   └── engine.py           → ScoringEngine class
│       ├── parse_pytest_json → Test output parsing
│       ├── calculate_score  → Percentage calculation
│       └── generate_feedback → Human-readable feedback
│
├── storage/                → S3-compatible storage
│   ├── __init__.py
│   └── client.py           → StorageClient class
│       ├── upload_logs     → Upload to S3
│       ├── upload_results  → Store JSON results
│       └── retrieve_logs   → Download from S3
│
└── utils/                  → Helper utilities
    ├── __init__.py
    └── helpers.py          → Utility functions
        ├── validate_github_url
        ├── sanitize_command
        ├── get_logger
        └── truncate_string
```

**Key Files to Read**:

- `models/` - Database schema
- `github/client.py` - GitHub integration
- `scoring/engine.py` - Test result processing

---

### Docker Configuration (`/docker`)

**Purpose**: Container definitions for services

```
docker/
├── api.Dockerfile         → FastAPI API service image
│   ├── Python 3.11 slim
│   ├── Install dependencies
│   ├── Health check
│   └── Run uvicorn
│
├── worker.Dockerfile      → Celery worker service image
│   ├── Python 3.11 slim
│   ├── Install dependencies
│   └── Run celery worker
│
└── sandbox.Dockerfile     → Test execution sandbox image
    ├── Python 3.11 slim
    ├── pytest and plugins
    ├── Non-root user
    └── Resource limits
```

---

### Database Migrations (`/migrations`)

**Purpose**: Alembic database schema management

```
migrations/
├── env.py                 → Alembic environment configuration
└── script.py.mako         → Migration template
```

**Usage**:

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Revert migration
alembic downgrade -1
```

---

### Tests (`/tests`)

**Purpose**: Unit and integration test suite

```
tests/
├── __init__.py
├── conftest.py            → Test fixtures and configuration
│   ├── SessionLocal       → Test database
│   ├── client            → TestClient fixture
│   └── db                → Database session fixture
│
├── test_api.py            → API endpoint tests
│   ├── test_health_check
│   ├── test_create_user
│   └── test_create_repository
│
├── test_models.py         → Database model tests
│   ├── test_user_creation
│   └── test_submission_status
│
└── test_utils.py          → Utility function tests
    ├── test_validate_github_url
    └── test_sanitize_command
```

**Run Tests**:

```bash
make test                  # Run all tests with coverage
pytest tests/test_api.py   # Run specific test file
pytest -k test_health      # Run matching tests
```

---

## File Purpose Summary

### Data Models

| File                        | Contains                     |
| --------------------------- | ---------------------------- |
| `core/models/user.py`       | User, User relationships     |
| `core/models/repository.py` | Repository configuration     |
| `core/models/submission.py` | Submission, SubmissionStatus |
| `core/models/result.py`     | Evaluation results           |

### API Endpoints

| File                          | Implements           |
| ----------------------------- | -------------------- |
| `api/routers/health.py`       | GET /health          |
| `api/routers/users.py`        | User endpoints       |
| `api/routers/repositories.py` | Repository endpoints |
| `api/routers/submissions.py`  | Submission endpoints |

### Schemas/Validation

| File                        | Defines            |
| --------------------------- | ------------------ |
| `api/schemas/user.py`       | User schemas       |
| `api/schemas/repository.py` | Repository schemas |
| `api/schemas/submission.py` | Submission schemas |
| `api/schemas/result.py`     | Result schemas     |

### Processing

| File                                   | Does                 |
| -------------------------------------- | -------------------- |
| `worker/celery.py`                     | Task registration    |
| `worker/tasks/submission_processor.py` | Full submission flow |
| `worker/sandbox/runner.py`             | Docker execution     |
| `worker/sandbox/git_handler.py`        | Git operations       |

### Integrations

| File                     | Integrates   |
| ------------------------ | ------------ |
| `core/github/client.py`  | GitHub API   |
| `core/scoring/engine.py` | Test parsing |
| `core/storage/client.py` | S3 storage   |

### Configuration

| File                     | Configures            |
| ------------------------ | --------------------- |
| `api/config/settings.py` | Environment settings  |
| `core/db/database.py`    | Database connection   |
| `docker-compose.yml`     | Service orchestration |
| `.env.example`           | Environment template  |

---

## Code Flow Examples

### Request Flow: Submit Solution

```
POST /submissions
  ↓
api/routers/submissions.py::create_submission()
  ├─ Validate GitHub URL (core/github/client.py)
  ├─ Check repository exists (async)
  ├─ Create Submission record (core/models/submission.py)
  ├─ Queue Celery task (worker/celery.py)
  └─ Return 202 Accepted

(Background Processing)
  ↓
worker/celery.py::evaluate_submission()
  ↓
worker/tasks/submission_processor.py::process_submission()
  ├─ Clone repo (worker/sandbox/git_handler.py)
  ├─ Run sandbox (worker/sandbox/runner.py)
  ├─ Parse results (core/scoring/engine.py)
  ├─ Generate feedback (core/scoring/engine.py)
  ├─ Upload logs (core/storage/client.py)
  └─ Update database (core/models/submission.py)
```

### Database Flow

```
core/db/database.py
  ├─ Create engine and session factory
  ├─ Define get_db() dependency
  └─ Session used in: api/dependencies/__init__.py

api/dependencies/__init__.py → FastAPI route dependency

api/routers/*.py
  ├─ Use db: Session = Depends(get_db)
  ├─ Query models (core/models/*)
  └─ Return Pydantic schemas (api/schemas/*)
```

---

## Key Concepts

### Submission Lifecycle

```
QUEUED → RUNNING → COMPLETED/FAILED/TIMEOUT
```

### Job Processing

```
Redis Queue → Celery Worker → Docker Sandbox → Database Update
```

### Data Persistence

```
PostgreSQL: Schema
Redis: Job queue
S3: Logs and artifacts
```

### Validation Layers

```
Pydantic (api/schemas) → SQLAlchemy (core/models) → Database constraints
```

---

## Important Classes

| Class                          | File                        | Purpose                  |
| ------------------------------ | --------------------------- | ------------------------ |
| `Settings`                     | `api/config/settings.py`    | Configuration management |
| `GitHubClient`                 | `core/github/client.py`     | GitHub API operations    |
| `ScoringEngine`                | `core/scoring/engine.py`    | Test result analysis     |
| `StorageClient`                | `core/storage/client.py`    | S3 operations            |
| `SandboxRunner`                | `worker/sandbox/runner.py`  | Docker execution         |
| `Submission`                   | `core/models/submission.py` | ORM model                |
| `User`, `Repository`, `Result` | `core/models/*.py`          | ORM models               |

---

## Development Workflow

```
1. Create/modify code
   └─ api/, worker/, core/

2. Run code quality checks
   └─ make lint

3. Run tests
   └─ make test

4. Create database migration (if schema change)
   └─ alembic revision --autogenerate

5. Commit with conventional message
   └─ git commit -m "feat(...): description"

6. Push and create PR
```

---

## Useful Commands

```bash
# Setup
./quickstart.sh                          # One-command setup
make install                             # Install dependencies

# Development
make dev                                 # Start dev environment
docker-compose logs -f                   # View logs
docker-compose exec api bash             # Shell into API container

# Testing
make test                                # Run tests with coverage
pytest tests/ -v                         # Run tests verbose

# Code Quality
make lint                                # Check code quality
black .                                  # Format code
isort .                                  # Sort imports

# Database
docker-compose exec api alembic revision --autogenerate -m "Description"
docker-compose exec api alembic upgrade head

# Cleanup
make clean                               # Remove containers and volumes
docker-compose down -v                   # Down with volume cleanup
```

---

## Next Steps

1. **Read**: Start with `SUMMARY.md`
2. **Setup**: Run `./quickstart.sh`
3. **Explore**: Visit http://localhost:8000/docs
4. **Learn**: Read `API.md` for examples
5. **Understand**: Review `ARCHITECTURE.md`
6. **Deploy**: Follow `DEPLOYMENT.md`
7. **Contribute**: Check `CONTRIBUTING.md`

---

## Support Resources

| Topic             | File            |
| ----------------- | --------------- |
| General questions | README.md       |
| How to use API    | API.md          |
| System design     | ARCHITECTURE.md |
| Deployment        | DEPLOYMENT.md   |
| Contributing      | CONTRIBUTING.md |
| Quick overview    | SUMMARY.md      |

**Total Files Created: 62**
**Total Lines of Code: ~5000+**
**Documentation: ~3000 lines**
