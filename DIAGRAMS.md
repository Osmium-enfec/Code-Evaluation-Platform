"""Project Overview Diagrams and Visual Guides."""

# Code Evaluation Platform - Visual Guides

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          STUDENT / INSTRUCTOR                           │
│                          (Web Browser / CLI)                            │
└────────────────────────────┬────────────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │ Load Balancer   │
                    │ (Production)    │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───▼───┐            ┌───▼───┐           ┌───▼───┐
    │ API-1 │            │ API-2 │     ...   │ API-N │  (FastAPI)
    │ :8000 │            │ :8000 │           │ :8000 │  Stateless
    └───┬───┘            └───┬───┘           └───┬───┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   Redis Queue   │  ← Job Queue
                    │   (Broker)      │     + Cache
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───▼───┐            ┌───▼───┐           ┌───▼───┐
    │Worker │            │Worker │     ...   │Worker │  (Celery)
    │  #1   │            │  #2   │           │  #N   │  Scalable
    └───┬───┘            └───┬───┘           └───┬───┘
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───▼──────┐        ┌───▼──────┐       ┌────▼───────┐
    │ Sandbox  │        │ Sandbox  │  ... │ Sandbox    │
    │ Docker-1 │        │ Docker-2 │      │ Docker-N   │
    │(Isolated)│        │(Isolated)│      │ (Isolated) │
    └───┬──────┘        └───┬──────┘      └────┬───────┘
        │                    │                   │
        └────────────────────┼───────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
    ┌───▼──────────┐   ┌────▼─────┐        ┌────▼──────┐
    │ PostgreSQL   │   │   S3     │        │  Logs/   │
    │ Database     │   │ Storage  │        │  Results │
    │ (Master/Rep) │   │(MinIO)   │        │(Archived)│
    └──────────────┘   └──────────┘        └──────────┘
```

---

## Submission Processing Flow

```
┌────────────────────────────────────────────────────────────────┐
│ STUDENT SUBMITS SOLUTION                                       │
└────────────────────────┬───────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────┐
        │ API: POST /submissions              │
        │ Input: repository_id, github_url   │
        └────────────┬───────────────────────┘
                     │
          ┌──────────▼──────────┐
          │ Validate GitHub URL │
          └──────────┬──────────┘
                     │
          ┌──────────▼──────────┐
          │ Check User Exists   │
          └──────────┬──────────┘
                     │
          ┌──────────▼──────────┐
          │ Create Submission   │
          │ Status: QUEUED      │
          └──────────┬──────────┘
                     │
          ┌──────────▼──────────────┐
          │ Queue Celery Task      │
          │ → Push to Redis        │
          └──────────┬──────────────┘
                     │
          ┌──────────▼──────────┐
          │ Return 202 Accepted │
          │ submission_id       │
          └──────────┬──────────┘
                     │
        ┌────────────▼────────────────────────────────────────┐
        │ (BACKGROUND PROCESSING BEGINS)                      │
        └────────────┬───────────────────────────────────────┘
                     │
             ┌───────▼────────┐
             │ Worker Picks   │
             │ Up Task from   │
             │ Redis Queue    │
             └───────┬────────┘
                     │
        ┌────────────▼────────────────┐
        │ Update Submission Status    │
        │ QUEUED → RUNNING            │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Clone GitHub Repository    │
        │ git clone --branch main    │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Create Docker Container    │
        │ with Resource Limits:      │
        │ • Memory: 1GB              │
        │ • Timeout: 5 minutes       │
        │ • CPU limited              │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Run Test Command           │
        │ pytest -v --tb=short       │
        │ Capture stdout/stderr      │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Parse Test Results         │
        │ Extract:                   │
        │ • Passed tests count       │
        │ • Failed tests count       │
        │ • Error messages           │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Calculate Score            │
        │ score = (passed/total)*100 │
        │ Range: 0-100               │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Generate Feedback          │
        │ • Test summary             │
        │ • Failed test list         │
        │ • Error details            │
        │ • Congratulation (if 100%) │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Upload Logs to S3          │
        │ submissions/{id}/logs.txt  │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Update Database            │
        │ • submission.score         │
        │ • submission.status        │
        │ • result.feedback          │
        │ • result.logs_url          │
        └────────────┬────────────────┘
                     │
        ┌────────────▼────────────────┐
        │ Clean Up Resources         │
        │ • Remove Docker container  │
        │ • Delete temp files        │
        │ • Free memory              │
        └────────────┬────────────────┘
                     │
┌────────────────────▼───────────────────────────────────┐
│ PROCESSING COMPLETE - Ready for Student to View      │
│                                                        │
│ GET /submissions/{id} → Returns score & status       │
│ GET /submissions/{id}/result → Returns full results  │
└────────────────────────────────────────────────────────┘
```

---

## Database Schema

```
┌─────────────────────────────────────────────────┐
│                    USERS                         │
├─────────────────────────────────────────────────┤
│ id (UUID, PK)                                   │
│ username (VARCHAR, UNIQUE)                      │
│ email (VARCHAR, UNIQUE)                         │
│ github_username (VARCHAR, NULLABLE)             │
│ is_instructor (BOOLEAN)                         │
│ created_at (TIMESTAMP)                          │
│ updated_at (TIMESTAMP)                          │
└─────────────────────────────────────────────────┘
           │
           │ 1:N (created_by)
           ▼
┌─────────────────────────────────────────────────┐
│              REPOSITORIES                        │
├─────────────────────────────────────────────────┤
│ id (UUID, PK)                                   │
│ owner_id (UUID, FK → users.id)                  │
│ github_owner (VARCHAR)                          │
│ github_repo (VARCHAR)                           │
│ github_url (VARCHAR, UNIQUE, INDEXED)           │
│ default_branch (VARCHAR)                        │
│ test_command (VARCHAR)                          │
│ timeout_seconds (INTEGER)                       │
│ max_memory_mb (INTEGER)                         │
│ description (TEXT, NULLABLE)                    │
│ is_active (BOOLEAN)                             │
│ created_at (TIMESTAMP)                          │
│ updated_at (TIMESTAMP)                          │
└─────────────────────────────────────────────────┘
           │
           │ 1:N
           ▼
┌──────────────────────────────────────────────────────────┐
│                   SUBMISSIONS                             │
├──────────────────────────────────────────────────────────┤
│ id (UUID, PK)                                            │
│ user_id (UUID, FK → users.id, INDEXED)                  │
│ repository_id (UUID, FK → repositories.id)              │
│ submission_url (VARCHAR)                                │
│ branch (VARCHAR)                                        │
│ commit_sha (VARCHAR, NULLABLE)                          │
│ status (ENUM, INDEXED) [queued|running|completed|...]  │
│ score (FLOAT, NULLABLE) [0-100]                         │
│ passed_tests (INTEGER, NULLABLE)                        │
│ total_tests (INTEGER, NULLABLE)                         │
│ error_message (TEXT, NULLABLE)                          │
│ submitted_at (TIMESTAMP, INDEXED)                       │
│ started_at (TIMESTAMP, NULLABLE)                        │
│ completed_at (TIMESTAMP, NULLABLE)                      │
│ created_at (TIMESTAMP)                                  │
│ updated_at (TIMESTAMP)                                  │
└──────────────────────────────────────────────────────────┘
           │
           │ 1:1 (unique)
           ▼
┌────────────────────────────────────────────────────┐
│                    RESULTS                         │
├────────────────────────────────────────────────────┤
│ id (UUID, PK)                                      │
│ submission_id (UUID, FK, UNIQUE, INDEXED)          │
│ stdout (TEXT, NULLABLE)                            │
│ stderr (TEXT, NULLABLE)                            │
│ exit_code (VARCHAR, NULLABLE)                      │
│ test_results (JSON, NULLABLE)                      │
│   {                                                │
│     "tests": [                                     │
│       {                                            │
│         "name": "test_foo",                        │
│         "passed": true,                            │
│         "duration": 0.5,                           │
│         "error_message": null                      │
│       }                                            │
│     ]                                              │
│   }                                                │
│ feedback (TEXT, NULLABLE)                          │
│ execution_time_seconds (VARCHAR, NULLABLE)        │
│ logs_url (VARCHAR, NULLABLE) [S3 URL]              │
│ created_at (TIMESTAMP)                             │
│ updated_at (TIMESTAMP)                             │
└────────────────────────────────────────────────────┘
```

---

## API Endpoint Structure

```
/
├── /health
│   └── GET → {"status": "healthy"}
│
├── /users
│   ├── POST → Create user
│   │         {"id": "...", "username": "...", "email": "..."}
│   └── /{user_id}
│       └── GET → {"id": "...", "username": "...", ...}
│
├── /repositories
│   ├── POST → Register assignment repo
│   │         {"id": "...", "github_url": "...", "test_command": "..."}
│   └── /{repo_id}
│       └── GET → {"id": "...", "github_url": "..."}
│
└── /submissions
    ├── POST → Queue submission for evaluation
    │         Returns: {"id": "...", "status": "queued"}
    ├── /{submission_id}
    │   └── GET → {"id": "...", "status": "completed", "score": 85.5}
    ├── /{submission_id}/result
    │   └── GET → {"stdout": "...", "stderr": "...", "feedback": "..."}
    └── /user/{user_id}
        └── GET → {"total": 3, "submissions": [...]}
```

---

## Technology Stack

```
┌─────────────────────────────────────────────────────┐
│                  CLIENT TIER                        │
│  Web Browser / Mobile App / CLI                     │
└────────────────────┬────────────────────────────────┘
                     │ HTTP/HTTPS
                     ▼
┌─────────────────────────────────────────────────────┐
│                   API TIER                          │
│  ┌──────────────────────────────────────────────┐  │
│  │ FastAPI (Async Web Framework)                │  │
│  │ • Type hints + Pydantic validation           │  │
│  │ • Auto-generated OpenAPI docs                │  │
│  │ • ASGI (async)                               │  │
│  └──────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
    ┌───────┐   ┌───────┐   ┌────────┐
    │PostgreSQL│Redis   │   │ GitHub │
    │Database  │Queue   │   │ API    │
    └─────────┘└───────┘   └────────┘
        │            │
        └────────────┼────────────┬─────────┐
                     │            │         │
                     ▼            ▼         ▼
           ┌────────────┐   ┌─────────┐  ┌─────────┐
           │ Celery     │   │ Docker  │  │   S3    │
           │ Worker     │   │Sandbox  │  │Storage  │
           └────────────┘   └─────────┘  └─────────┘
```

---

## Request/Response Flow

```
1. CLIENT REQUEST
   ├─ Method: POST
   ├─ URL: /submissions
   ├─ Headers: Content-Type: application/json
   └─ Body: {"repository_id": "...", "submission_url": "..."}

2. API VALIDATION (Pydantic)
   ├─ Schema: SubmissionCreate
   ├─ Validates: Type, format, required fields
   └─ Raises: 400 Bad Request if invalid

3. DATABASE CHECK
   ├─ Query: User exists?
   ├─ Query: Repository exists?
   └─ Raises: 404 Not Found if missing

4. EXTERNAL VALIDATION
   ├─ GitHub API: Repository accessible?
   └─ Raises: 400 Bad Request if not found

5. CREATE RECORD
   ├─ SQL INSERT: CREATE submission record
   └─ DB: status = 'queued'

6. QUEUE JOB
   ├─ Redis: RPUSH celery queue
   ├─ Data: submission_id
   └─ Celery: Listen for job

7. API RESPONSE
   ├─ Status Code: 202 Accepted
   ├─ Headers: Content-Type: application/json
   └─ Body: {"id": "...", "status": "queued", ...}

8. CLIENT (Immediately returns to UI)
   └─ Status: QUEUED (user sees "Processing...")

9. WORKER (Background)
   ├─ Picks up job from Redis
   ├─ Processes submission
   ├─ Updates database
   └─ Process complete

10. CLIENT POLLING
    └─ GET /submissions/{id}
       ├─ Status: RUNNING (if still processing)
       ├─ Status: COMPLETED (when done)
       └─ Score: 85.5 (result available)

11. CLIENT DETAILED RESULTS
    └─ GET /submissions/{id}/result
       ├─ stdout: Test output
       ├─ stderr: Errors
       ├─ feedback: Human-readable
       └─ logs_url: Full logs in S3
```

---

## Error Handling Flow

```
API Request
    │
    ├─→ [VALIDATION] → Invalid input?
    │   ├─ Yes → 400 Bad Request
    │   └─ No ↓
    │
    ├─→ [AUTHENTICATION] → User exists?
    │   ├─ No → 404 Not Found
    │   └─ Yes ↓
    │
    ├─→ [AUTHORIZATION] → User has permission?
    │   ├─ No → 403 Forbidden
    │   └─ Yes ↓
    │
    ├─→ [BUSINESS LOGIC] → Resource conflict?
    │   ├─ Yes → 409 Conflict (duplicate)
    │   └─ No ↓
    │
    ├─→ [EXTERNAL API] → GitHub accessible?
    │   ├─ No → 400/408 Bad Request/Timeout
    │   └─ Yes ↓
    │
    ├─→ [DATABASE] → Transaction succeeds?
    │   ├─ No → Rollback, 500 Internal Error
    │   └─ Yes ↓
    │
    └─→ [SUCCESS] → 200/201/202 OK/Created/Accepted
```

---

## Scaling Architecture

```
Current (Single Server)
───────────────────────
   Load
    │
    ▼
┌────────┐
│  API   │
│ (1000) │
└────┬───┘
     │
  ┌──┴──┐
  ▼     ▼
Redis  DB

Scaled (Distributed)
────────────────────
      Load
        │
        ▼
┌──────────────┐
│Load Balancer │
└──────┬───────┘
       │
   ┌───┼────┬────┐
   ▼   ▼    ▼    ▼
 API1 API2 API3 API4  (Stateless, horizontal scale)
   │   │    │    │
   └───┴────┴────┘
        │
        ▼
   ┌────────┐
   │ Redis  │  (Shared, single)
   │Cluster │  (Or Redis Sentinel for HA)
   └────────┘
        │
   ┌────┴─────┬──────┬────────┐
   ▼          ▼      ▼        ▼
Worker1  Worker2 Worker3  Worker4 (Scale with queue depth)
   │        │      │        │
   └────────┴──────┴────────┘
        │
   ┌────────────┐
   │ PostgreSQL │  (Master/Replica)
   └────────────┘  (Or managed RDS/CloudSQL)
        │
   ┌────────────────────────────────────┐
   │ S3 / MinIO (Object Storage)         │
   │ (Unlimited scale)                  │
   └────────────────────────────────────┘
```

---

## Development to Production Pipeline

```
┌──────────────────────────────────────────────────────────┐
│ LOCAL DEVELOPMENT                                        │
│ ├─ Write code                                            │
│ ├─ Run tests: make test                                 │
│ ├─ Lint: make lint                                      │
│ ├─ Manual testing: curl http://localhost:8000           │
│ └─ Commit: git commit -m "feat(...): description"       │
└─────────────────┬──────────────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────┐
│ CODE REVIEW                                              │
│ ├─ Create Pull Request                                  │
│ ├─ Code review                                          │
│ ├─ Automated tests run                                 │
│ ├─ Coverage checks pass                                │
│ └─ Approval from maintainer                            │
└─────────────────┬──────────────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────┐
│ CI/CD PIPELINE (GitHub Actions)                          │
│ ├─ Run full test suite                                  │
│ ├─ Code quality checks                                 │
│ ├─ Security scanning                                   │
│ ├─ Build Docker images                                 │
│ └─ Push to registry                                    │
└─────────────────┬──────────────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────┐
│ STAGING DEPLOYMENT                                       │
│ ├─ Pull latest images                                   │
│ ├─ Run migrations                                       │
│ ├─ Deploy to staging environment                        │
│ ├─ Smoke tests                                          │
│ └─ Manual QA testing                                    │
└─────────────────┬──────────────────────────────────────┘
                  │
                  ▼
┌──────────────────────────────────────────────────────────┐
│ PRODUCTION DEPLOYMENT                                    │
│ ├─ Blue-green deployment                                │
│ ├─ Health checks                                        │
│ ├─ Monitor metrics                                      │
│ ├─ Gradual rollout if needed                           │
│ └─ Automated rollback on failure                        │
└──────────────────────────────────────────────────────────┘
```

---

## Monitoring and Observability

```
APPLICATION METRICS
├─ Request count (by endpoint)
├─ Request latency (p50, p95, p99)
├─ Error rate
├─ Success rate
└─ Queue depth

INFRASTRUCTURE METRICS
├─ CPU utilization
├─ Memory usage
├─ Disk I/O
├─ Network bandwidth
└─ Database connections

LOGS
├─ API logs (request/response)
├─ Worker logs (task processing)
├─ Database logs (queries)
├─ Error logs (exceptions)
└─ Audit logs (user actions)

TRACING
├─ Request ID (correlation)
├─ Service call graph
├─ Latency breakdown
└─ Error propagation

ALERTS
├─ High error rate (> 5%)
├─ High latency (p99 > 1s)
├─ Queue depth (> 1000)
├─ Database issues
└─ Resource exhaustion
```

---

This visual guide helps understand the system at a glance!
