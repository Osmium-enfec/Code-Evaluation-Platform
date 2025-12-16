# Code Evaluation Platform

A cloud-native automated code evaluation system similar to GitHub Classroom and CodeGrade. Automatically evaluates GitHub repositories submitted by students by running tests in secure, isolated Docker sandbox environments.

## Features

- ✅ **GitHub Integration**: Accept and validate GitHub repository URLs
- ✅ **Async Processing**: Background job processing with Celery + Redis
- ✅ **Sandbox Execution**: Isolated Docker containers for secure code execution
- ✅ **Resource Limits**: CPU and memory constraints on test execution
- ✅ **Test Result Parsing**: Structured test output and scoring
- ✅ **Result Storage**: S3-compatible object storage for logs and artifacts
- ✅ **RESTful API**: Complete FastAPI endpoints for submissions and results
- ✅ **Database Persistence**: PostgreSQL with SQLAlchemy ORM and Alembic migrations
- ✅ **Production-Ready**: Docker containerization, health checks, logging

## Tech Stack

### Core Services

- **API Service**: FastAPI (async web framework)
- **Worker Service**: Celery (distributed task queue)
- **Queue**: Redis (job queue and caching)
- **Database**: PostgreSQL (persistent storage)
- **ORM**: SQLAlchemy + Alembic (migrations)

### Infrastructure

- **Containerization**: Docker & Docker Compose
- **Sandbox Execution**: Ephemeral Docker containers
- **Object Storage**: S3-compatible (MinIO for development)

### Languages & Libraries

- **Python 3.11+**
- **Async**: asyncio, httpx
- **Git**: subprocess-based repository cloning

## Architecture

```
┌─────────────────┐
│  FastAPI (API)  │ ← Accepts submissions
└────────┬────────┘
         │ Queue
         ↓
┌─────────────────┐
│  Redis Queue    │ ← Job queue
└────────┬────────┘
         │ Poll
         ↓
┌─────────────────┐
│ Celery Worker   │ ← Processes submissions
└────────┬────────┘
         │ Run
         ↓
┌─────────────────┐
│ Docker Sandbox  │ ← Isolated execution
└────────┬────────┘
         │ Results
         ↓
┌─────────────────┐
│  PostgreSQL     │ ← Store results
│  S3 Storage     │ ← Archive logs
└─────────────────┘
```

## Project Structure

```
.
├── api/                        # FastAPI application
│   ├── main.py                # App initialization
│   ├── routers/               # API endpoints
│   │   ├── submissions.py     # Submission endpoints
│   │   ├── users.py          # User management
│   │   └── repositories.py    # Repository configuration
│   ├── schemas/              # Pydantic request/response models
│   └── config/               # Settings and configuration
├── worker/                     # Celery worker tasks
│   ├── celery.py             # Celery app configuration
│   ├── tasks/                # Task definitions
│   │   └── submission_processor.py
│   └── sandbox/              # Sandbox execution
│       ├── runner.py         # Docker sandbox runner
│       └── git_handler.py    # Repository cloning
├── core/                       # Shared utilities and models
│   ├── models/               # SQLAlchemy ORM models
│   ├── db/                   # Database configuration
│   ├── github/               # GitHub API integration
│   ├── scoring/              # Test result parsing and scoring
│   ├── storage/              # S3 storage client
│   └── utils/                # Helper functions
├── docker/                     # Dockerfiles
│   ├── api.Dockerfile
│   ├── worker.Dockerfile
│   └── sandbox.Dockerfile
├── migrations/                 # Alembic database migrations
├── tests/                      # Unit and integration tests
├── docker-compose.yml         # Local development orchestration
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Git

### Development Setup

1. **Clone and setup**:

```bash
cd /Users/enfecsolutions/Desktop/testing\ platform
cp .env.example .env
```

2. **Start services**:

```bash
docker-compose up -d
```

This starts:

- PostgreSQL on port 5432
- Redis on port 6379
- MinIO (S3) on port 9000
- FastAPI on port 8000
- Celery worker in background

3. **Initialize database**:

```bash
docker-compose exec api python -c "from core.db import engine, Base; Base.metadata.create_all(bind=engine)"
```

Or with Alembic:

```bash
docker-compose exec api alembic upgrade head
```

4. **Test the API**:

```bash
# Health check
curl http://localhost:8000/health

# Create a user
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"username":"student1","email":"student@example.com","is_instructor":false}'
```

## API Endpoints

### Users

- `POST /users` - Create user
- `GET /users/{user_id}` - Get user

### Repositories

- `POST /repositories` - Register repository
- `GET /repositories/{repo_id}` - Get repository details

### Submissions

- `POST /submissions` - Submit repository for evaluation (returns 202 Accepted)
- `GET /submissions/{submission_id}` - Get submission status
- `GET /submissions/{submission_id}/result` - Get detailed results
- `GET /submissions/user/{user_id}` - List user's submissions

## Example Workflow

### 1. Create User

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "github_username": "johndoe",
    "is_instructor": false
  }'
# Response: {"id": "user-uuid", ...}
```

### 2. Register Repository (Instructor)

```bash
curl -X POST http://localhost:8000/repositories \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/example/assignment-repo",
    "default_branch": "main",
    "test_command": "pytest -v --tb=short",
    "timeout_seconds": 300,
    "max_memory_mb": 1024
  }'
# Response: {"id": "repo-uuid", ...}
```

### 3. Submit Solution (Student)

```bash
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "repository_id": "repo-uuid",
    "submission_url": "https://github.com/johndoe/my-solution",
    "branch": "main"
  }'
# Response: 202 Accepted with submission-uuid
```

### 4. Check Status

```bash
curl http://localhost:8000/submissions/submission-uuid
# Response: {"status": "queued|running|completed|failed", "score": null|0-100, ...}
```

### 5. Get Results (When Completed)

```bash
curl http://localhost:8000/submissions/submission-uuid/result
# Response: {"stdout": "...", "stderr": "...", "feedback": "...", ...}
```

## Database Models

### User

```python
- id (UUID)
- username (unique, indexed)
- email (unique, indexed)
- github_username (optional)
- is_instructor (boolean)
- created_at, updated_at
```

### Repository

```python
- id (UUID)
- owner_id (FK to User)
- github_url (unique, indexed)
- default_branch
- test_command
- timeout_seconds
- max_memory_mb
- description
```

### Submission

```python
- id (UUID)
- user_id (FK to User)
- repository_id (FK to Repository)
- submission_url
- branch
- commit_sha
- status (queued, running, completed, failed, timeout)
- score (0-100)
- passed_tests, total_tests
- submitted_at, started_at, completed_at
```

### Result

```python
- id (UUID)
- submission_id (FK to Submission, unique)
- stdout, stderr
- exit_code
- test_results (JSON)
- feedback (text)
- execution_time_seconds
- logs_url
```

## Worker Task Flow

The `evaluate_submission` task processes submissions end-to-end:

1. **Fetch submission** from database
2. **Clone repository** via Git
3. **Prepare sandbox** Docker container
4. **Run tests** with configured timeout and memory limits
5. **Parse output** (pytest JSON format)
6. **Calculate score** (percentage of passed tests)
7. **Generate feedback** with detailed test results
8. **Upload logs** to S3
9. **Update submission** with status and results
10. **Handle errors** with retry logic

## Security Considerations

- ✅ Code runs in **isolated Docker containers** (no host access)
- ✅ **Read-only filesystem** mounts for repository code
- ✅ **Resource limits** (CPU, memory, timeout)
- ✅ **Non-root user** in all containers
- ✅ **Environment variable secrets** never passed to sandbox
- ✅ **Health checks** for service monitoring

## Configuration

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/code_eval

# Redis
REDIS_URL=redis://localhost:6379/0

# GitHub API
GITHUB_API_TOKEN=ghp_xxxxxxxxxxxx

# S3 Storage
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=code-eval-results
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin

# Sandbox
SANDBOX_IMAGE=code-eval-sandbox:latest

# App
ENVIRONMENT=development|production
```

## Development Commands

### Run API locally

```bash
cd /Users/enfecsolutions/Desktop/testing\ platform
export PYTHONPATH=$(pwd)
uvicorn api.main:app --reload
```

### Run Celery worker locally

```bash
celery -A worker.celery worker --loglevel=info
```

### Build Docker images

```bash
docker build -f docker/api.Dockerfile -t code-eval-api .
docker build -f docker/worker.Dockerfile -t code-eval-worker .
docker build -f docker/sandbox.Dockerfile -t code-eval-sandbox .
```

### Run tests

```bash
pytest tests/ -v --cov=.
```

### Database migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Revert migration
alembic downgrade -1
```

### Code quality

```bash
black . && isort . && flake8 . && mypy .
```

## Extending the Platform

### Add Support for New Test Frameworks

1. Create parser in `core/scoring/` for test output format
2. Update `submission_processor.py` to select parser based on test command
3. Return results in standardized format

### Add Language Support

1. Create language-specific sandbox image in `docker/`
2. Update worker to select correct sandbox image
3. Configure test command for language

### Add Storage Backends

1. Implement `StorageClient` interface in `core/storage/`
2. Support GCS, Azure Blob, etc. by extending `client.py`

### Scale Horizontally

- Run multiple worker instances (docker-compose scale worker=4)
- Use separate Redis Cluster for queue
- Use managed PostgreSQL database
- Deploy to Kubernetes with Helm charts

## Troubleshooting

### Submissions stuck in "queued"

- Check Redis connection: `redis-cli ping`
- Check worker logs: `docker-compose logs worker`
- Verify Celery task is registered: `celery -A worker.celery inspect active_queues`

### Test timeouts

- Increase timeout_seconds in repository configuration
- Check sandbox image has required dependencies
- Monitor container memory usage

### Database connection errors

- Verify PostgreSQL is running: `docker-compose logs postgres`
- Check DATABASE_URL in environment
- Run migrations: `alembic upgrade head`

### GitHub API errors

- Verify GITHUB_API_TOKEN is valid
- Check GitHub API rate limits: `https://api.github.com/rate_limit`
- Validate repository URLs are accessible

## Future Enhancements

- [ ] WebSocket support for real-time submission status
- [ ] Support for multiple test frameworks (Jest, Go testing, etc.)
- [ ] Advanced scoring rubrics and partial credit
- [ ] Plagiarism detection integration
- [ ] Student feedback templates
- [ ] Submission resubmission limits and deadlines
- [ ] Instructor dashboard and reporting
- [ ] Webhook notifications
- [ ] Slack/Discord integration
- [ ] Kubernetes deployment templates

## License

MIT License - See LICENSE file for details

## Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## Support

For issues, questions, or suggestions, please open a GitHub issue or contact the team.
