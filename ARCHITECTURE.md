"""Architecture and design documentation."""

# Architecture Overview

## System Design

The Code Evaluation Platform uses a microservices-based architecture with clear separation of concerns:

```
┌──────────────────────────────────────────────────────────────┐
│                      Client / Browser                         │
└──────────────────────────────────────────────────────────────┘
                              │
                              ↓
┌──────────────────────────────────────────────────────────────┐
│                      Load Balancer / Reverse Proxy            │
│                    (nginx, HAProxy, ALB)                      │
└──────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ↓                           ↓
    ┌───────────────────────┐  ┌───────────────────────┐
    │   API Service (x N)   │  │ API Service (x N)     │
    │   - FastAPI           │  │ - Stateless           │
    │   - Validations       │  │ - Health checks       │
    │   - REST endpoints    │  │ - User management     │
    └───────────────────────┘  └───────────────────────┘
                │                           │
                └─────────────┬─────────────┘
                              │
                              ↓
                    ┌──────────────────┐
                    │   Redis Queue    │
                    │ - Job queue      │
                    │ - Caching        │
                    │ - Pub/Sub        │
                    └──────────────────┘
                              │
                ┌─────────────┴─────────────┐
                ↓                           ↓
    ┌───────────────────────┐  ┌───────────────────────┐
    │ Worker (x M)          │  │ Worker (x M)          │
    │ - Celery tasks        │  │ - Process submissions │
    │ - Orchestration       │  │ - Clone repos         │
    │ - Error handling      │  │ - Run tests           │
    └───────────────────────┘  └───────────────────────┘
                │                           │
                └─────────────┬─────────────┘
                              │
                    ┌─────────┴──────────┐
                    ↓                    ↓
        ┌──────────────────┐  ┌──────────────────┐
        │  Docker Sandbox  │  │ Docker Sandbox   │
        │  - Test execution│  │ - Isolation      │
        │  - Resource ctrl │  │ - Auto cleanup   │
        │  - Timeouts      │  │                  │
        └──────────────────┘  └──────────────────┘
                    │                    │
                    └─────────┬──────────┘
                              │
                    ┌─────────┴──────────┐
                    ↓                    ↓
        ┌──────────────────┐  ┌──────────────────┐
        │   PostgreSQL     │  │  S3 Storage      │
        │ - Data storage   │  │ - Log archival   │
        │ - Persistence    │  │ - Result storage │
        │ - Replication    │  │ - Backups        │
        └──────────────────┘  └──────────────────┘
```

## Components

### 1. API Service (FastAPI)

**Responsibilities:**

- Accept HTTP requests
- Validate input data
- Manage user sessions
- Queue background jobs
- Return submission status

**Technology:**

- FastAPI for async HTTP server
- Pydantic for validation
- SQLAlchemy for ORM
- asyncio for concurrency

**Scalability:**

- Stateless design
- Horizontal scaling via load balancer
- Connection pooling to database

**Example Request Flow:**

```
POST /submissions
  → Validate GitHub URL
  → Check user exists
  → Query repository config
  → Create submission record
  → Queue Celery task
  → Return 202 Accepted
```

### 2. Redis Queue

**Responsibilities:**

- Store job definitions
- Manage task distribution
- Cache frequently accessed data
- Pub/Sub for notifications

**Technology:**

- Redis Sorted Sets for job priority
- Redis Streams for job history
- Redis Pub/Sub for notifications

**Usage Patterns:**

```python
# Enqueue job
celery_app.send_task(
    'worker.tasks.evaluate_submission',
    args=[submission_id],
    queue='default',
    priority=5
)

# Consume job
@celery_app.task(bind=True)
def evaluate_submission(self, submission_id: str):
    ...
```

### 3. Celery Worker

**Responsibilities:**

- Fetch jobs from queue
- Clone repositories
- Execute sandbox
- Parse results
- Update database
- Implement retry logic

**Task Flow:**

```
1. Fetch submission from DB
2. Clone GitHub repo
3. Run Docker sandbox
4. Parse test output
5. Calculate score
6. Generate feedback
7. Upload logs
8. Update submission
9. Cleanup temp files
```

**Error Handling:**

```python
@task(bind=True, max_retries=3)
def evaluate_submission(self, submission_id: str):
    try:
        # Main logic
        process_submission(submission_id)
    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))
```

### 4. Docker Sandbox

**Responsibilities:**

- Isolate code execution
- Enforce resource limits
- Run tests safely
- Capture output
- Clean up after execution

**Security Features:**

- Read-only filesystem
- No network access
- CPU/memory limits
- Process isolation
- No root user

**Execution Model:**

```python
class SandboxRunner:
    def run(self, repo_path: str, test_command: str) -> dict:
        container = client.containers.run(
            image="code-eval-sandbox:latest",
            command=test_command,
            volumes={repo_path: {'bind': '/submission', 'mode': 'ro'}},
            mem_limit="1024m",
            timeout=300,
            detach=True,
        )
        # Wait for completion
        # Capture output
        # Return results
```

### 5. PostgreSQL Database

**Schema:**

```
users
├── id (PK)
├── username (unique)
├── email (unique)
└── github_username

repositories
├── id (PK)
├── owner_id (FK)
├── github_url (unique)
├── test_command
└── timeout_seconds

submissions
├── id (PK)
├── user_id (FK)
├── repository_id (FK)
├── status (indexed)
├── score
├── submitted_at (indexed)
└── completed_at

results
├── id (PK)
├── submission_id (FK, unique)
├── stdout
├── stderr
├── test_results (JSON)
└── feedback
```

**Indexing Strategy:**

```sql
-- Critical indexes for performance
CREATE INDEX idx_submission_user_id ON submissions(user_id);
CREATE INDEX idx_submission_status ON submissions(status);
CREATE INDEX idx_submission_created_at ON submissions(created_at DESC);
CREATE INDEX idx_repository_url ON repositories(github_url);
```

### 6. S3 Storage

**Purposes:**

- Archive test output logs
- Store test result artifacts
- Long-term audit trail
- Compliance requirements

**Lifecycle:**

```
Submission completed
  ↓
Generate logs (stdout + stderr)
  ↓
Upload to S3: submissions/{submission_id}/logs.txt
  ↓
Store URL in result record
  ↓
Return to user via API
```

## Data Flow Patterns

### Submission Lifecycle

```
State: QUEUED
└─ Created: create_submission() API endpoint
└─ Action: Validate GitHub URL, create record
└─ Next: Job enqueued to Redis

State: RUNNING
└─ Triggered: Worker picks up job
└─ Action: Clone repo, run tests
└─ Next: Results available

State: COMPLETED
└─ Set by: Worker on success
└─ Data: Score, feedback, logs URL
└─ Available: User can view results

State: FAILED
└─ Set by: Worker on exception
└─ Data: Error message
└─ Retriable: Can retry submission
```

### Test Result Processing

```
Test execution (pytest)
  ↓ stdout/stderr captured
  ↓
JSON Report Parsing
  ├─ Extract test cases
  ├─ Determine passed/failed
  └─ Extract error messages
  ↓
Scoring Calculation
  └─ passed_count / total_count * 100
  ↓
Feedback Generation
  ├─ Summary statistics
  ├─ Failed test list
  └─ Congratulations message
  ↓
Result Persistence
  ├─ Update submission record
  ├─ Create result record
  └─ Upload logs to S3
```

## Concurrency and Async Patterns

### API Level (FastAPI)

```python
# Async endpoint for I/O bound operations
@router.post("/submissions")
async def create_submission(
    data: SubmissionCreate,
    db: Session = Depends(get_db),
):
    # Can run multiple I/O operations concurrently
    repo_exists = await client.repository_exists(owner, repo)
    # Don't block on database operations
    submission = db.add(...)
```

### Worker Level (Celery)

```python
# Distributed task processing
@app.task()
def evaluate_submission(submission_id: str):
    # Long-running operation
    # Can run in parallel across workers
    # Retry with exponential backoff

# Scale by adding workers
# docker-compose scale worker=10
```

### Database Level (Connection Pooling)

```python
# SQLAlchemy connection pool
engine = create_engine(
    DATABASE_URL,
    pool_size=20,          # Min connections to maintain
    max_overflow=40,       # Additional temp connections
    pool_pre_ping=True,    # Verify connection before use
    pool_recycle=3600,     # Recycle connections hourly
)
```

## Error Handling Strategy

### API Layer

```python
try:
    # Validate input
    validate_github_url(url)

    # Check resources exist
    user = db.query(User).filter(...).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

except ValueError as e:
    raise HTTPException(status_code=400, detail=str(e))
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
    raise HTTPException(status_code=500, detail="Internal error")
```

### Worker Layer

```python
@task(bind=True, max_retries=3, default_retry_delay=60)
def evaluate_submission(self, submission_id: str):
    try:
        # Fetch submission
        submission = db.query(Submission).get(submission_id)

        # Process
        process_submission(submission)

    except NetworkError as e:
        # Retry for network errors
        raise self.retry(exc=e, countdown=60)

    except ValidationError as e:
        # Don't retry for validation errors
        submission.status = SubmissionStatus.FAILED
        submission.error_message = str(e)
        db.commit()

    except Exception as e:
        # Log and fail
        logger.exception(f"Unexpected error in submission {submission_id}")
        submission.status = SubmissionStatus.FAILED
        db.commit()
```

## Monitoring and Observability

### Key Metrics

```
API Layer:
- Request count (by endpoint)
- Request latency (p50, p95, p99)
- Error rate (by status code)
- Queue depth
- Active connections

Worker Layer:
- Task count (by status)
- Task duration
- Retry count
- Error rate

Infrastructure:
- CPU utilization
- Memory usage
- Disk I/O
- Network bandwidth
```

### Logging Strategy

```python
# Structured logging
logger.info(
    "Submission processed",
    extra={
        "submission_id": submission_id,
        "status": "completed",
        "score": 95.5,
        "duration_seconds": 45,
    }
)
```

## Scaling Considerations

### Horizontal Scaling

1. **API Layer**: Stateless, scale via load balancer
2. **Worker Layer**: Stateless, add more instances for queue depth
3. **Database**: Add read replicas for read-heavy queries
4. **Redis**: Use Sentinel for HA, Cluster for throughput

### Vertical Scaling

- Increase container resource limits
- More CPU for workers to run in parallel
- More memory for batch operations

### Rate Limiting

```python
# Prevent abuse
limiter = Limiter(key_func=get_remote_address)

@router.post("")
@limiter.limit("10/minute")
async def create_submission(...):
    pass
```

## Future Architecture Enhancements

1. **Event Streaming** (Kafka)

   - Real-time metrics
   - Audit logs
   - Webhooks

2. **Caching Layer** (Redis/Memcached)

   - GitHub API response cache
   - Submission result cache
   - User session cache

3. **Async Job Runner** (AsyncIO)

   - Replace Celery for simpler setup
   - Use asyncio native concurrency

4. **GraphQL API**

   - Complex query support
   - Real-time subscriptions

5. **Kubernetes Operators**
   - Self-healing pods
   - Automatic scaling
   - Rolling updates
