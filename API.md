"""Complete API examples and usage guide."""

# Code Evaluation Platform - API Reference

## Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## Authentication

Currently, the API uses user IDs passed as path parameters. For production, implement:

- JWT tokens
- OAuth 2.0
- API keys

## Common Response Codes

- `200 OK` - Successful GET/PUT/PATCH
- `201 Created` - Successful POST
- `202 Accepted` - Job queued (async processing)
- `400 Bad Request` - Invalid input
- `404 Not Found` - Resource not found
- `409 Conflict` - Resource already exists
- `500 Internal Server Error` - Server error

## Endpoints

### Health & Status

#### GET /health

Health check endpoint.

**Response:**

```json
{
  "status": "healthy",
  "service": "code-evaluation-api"
}
```

**Example:**

```bash
curl http://localhost:8000/health
```

---

### Users

#### POST /users

Create a new user.

**Request:**

```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "github_username": "johndoe",
  "is_instructor": false
}
```

**Response:** `201 Created`

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "github_username": "johndoe",
  "is_instructor": false,
  "created_at": "2024-12-16T10:30:00Z",
  "updated_at": "2024-12-16T10:30:00Z"
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "github_username": "johndoe",
    "is_instructor": false
  }'
```

---

#### GET /users/{user_id}

Get user by ID.

**Response:** `200 OK`

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "github_username": "johndoe",
  "is_instructor": false,
  "created_at": "2024-12-16T10:30:00Z",
  "updated_at": "2024-12-16T10:30:00Z"
}
```

**Example:**

```bash
curl http://localhost:8000/users/550e8400-e29b-41d4-a716-446655440000
```

---

### Repositories

#### POST /repositories

Register a GitHub repository for assignments.

**Required Parameters:**

- `user_id` (query param): ID of the instructor creating the repository

**Request:**

```json
{
  "github_url": "https://github.com/example/assignment-repo",
  "default_branch": "main",
  "test_command": "pytest -v --tb=short",
  "timeout_seconds": 300,
  "max_memory_mb": 1024,
  "description": "Python assignment - implement quicksort"
}
```

**Response:** `201 Created`

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "github_url": "https://github.com/example/assignment-repo",
  "default_branch": "main",
  "test_command": "pytest -v --tb=short",
  "timeout_seconds": 300,
  "max_memory_mb": 1024,
  "description": "Python assignment - implement quicksort",
  "is_active": 1,
  "created_at": "2024-12-16T10:35:00Z",
  "updated_at": "2024-12-16T10:35:00Z"
}
```

**Example:**

```bash
curl -X POST http://localhost:8000/repositories?user_id=550e8400-e29b-41d4-a716-446655440000 \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/example/assignment-repo",
    "default_branch": "main",
    "test_command": "pytest -v --tb=short",
    "timeout_seconds": 300,
    "max_memory_mb": 1024,
    "description": "Python assignment"
  }'
```

---

#### GET /repositories/{repo_id}

Get repository configuration.

**Response:** `200 OK`

```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "github_url": "https://github.com/example/assignment-repo",
  "default_branch": "main",
  "test_command": "pytest -v --tb=short",
  "timeout_seconds": 300,
  "max_memory_mb": 1024,
  "description": "Python assignment",
  "is_active": 1,
  "created_at": "2024-12-16T10:35:00Z",
  "updated_at": "2024-12-16T10:35:00Z"
}
```

**Example:**

```bash
curl http://localhost:8000/repositories/660e8400-e29b-41d4-a716-446655440000
```

---

### Submissions

#### POST /submissions

Submit a solution for evaluation. Returns immediately (202 Accepted) - processing happens asynchronously.

**Required Parameters:**

- `user_id` (query param): ID of the student submitting

**Request:**

```json
{
  "repository_id": "660e8400-e29b-41d4-a716-446655440000",
  "submission_url": "https://github.com/johndoe/my-solution",
  "branch": "main",
  "commit_sha": "abc1234567890def"
}
```

**Response:** `202 Accepted`

```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "repository_id": "660e8400-e29b-41d4-a716-446655440000",
  "status": "queued",
  "submitted_at": "2024-12-16T10:40:00Z",
  "started_at": null,
  "completed_at": null,
  "score": null,
  "passed_tests": null,
  "total_tests": null,
  "error_message": null,
  "created_at": "2024-12-16T10:40:00Z",
  "updated_at": "2024-12-16T10:40:00Z"
}
```

**Example:**

```bash
curl -X POST "http://localhost:8000/submissions?user_id=550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_id": "660e8400-e29b-41d4-a716-446655440000",
    "submission_url": "https://github.com/johndoe/my-solution",
    "branch": "main"
  }'
```

---

#### GET /submissions/{submission_id}

Get submission status and basic results.

**Response:** `200 OK`

```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "repository_id": "660e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "submitted_at": "2024-12-16T10:40:00Z",
  "started_at": "2024-12-16T10:40:15Z",
  "completed_at": "2024-12-16T10:41:30Z",
  "score": 85.5,
  "passed_tests": 17,
  "total_tests": 20,
  "error_message": null,
  "created_at": "2024-12-16T10:40:00Z",
  "updated_at": "2024-12-16T10:41:30Z"
}
```

**Example:**

```bash
curl http://localhost:8000/submissions/770e8400-e29b-41d4-a716-446655440000
```

**Status Values:**

- `queued` - Waiting to be processed
- `running` - Currently being evaluated
- `completed` - Finished successfully
- `failed` - Evaluation error
- `timeout` - Execution exceeded time limit

---

#### GET /submissions/{submission_id}/result

Get detailed test results and feedback.

**Response:** `200 OK`

```json
{
  "id": "880e8400-e29b-41d4-a716-446655440000",
  "submission_id": "770e8400-e29b-41d4-a716-446655440000",
  "stdout": "test_quicksort.py::test_empty PASSED [ 5%]\ntest_quicksort.py::test_single_element PASSED [ 10%]\n...",
  "stderr": "",
  "exit_code": "0",
  "test_results": {
    "tests": [
      {
        "name": "test_quicksort.py::test_empty",
        "passed": true,
        "duration": 0.001,
        "error_message": null
      },
      {
        "name": "test_quicksort.py::test_single_element",
        "passed": true,
        "duration": 0.002,
        "error_message": null
      },
      {
        "name": "test_quicksort.py::test_sorted_array",
        "passed": false,
        "duration": 0.005,
        "error_message": "AssertionError: assert [1, 2, 3] == [1, 3, 2]"
      }
    ]
  },
  "feedback": "Test Results: 17/20 tests passed\nScore: 85.0%\n\n❌ Failed Tests:\n  - test_quicksort.py::test_sorted_array\n    AssertionError: assert [1, 2, 3] == [1, 3, 2]\n  - test_quicksort.py::test_large_array\n    AssertionError: ...",
  "execution_time_seconds": "1.23",
  "logs_url": "http://localhost:9000/code-eval-results/submissions/770e8400-e29b-41d4-a716-446655440000/logs.txt",
  "created_at": "2024-12-16T10:41:30Z",
  "updated_at": "2024-12-16T10:41:30Z"
}
```

**Example:**

```bash
curl http://localhost:8000/submissions/770e8400-e29b-41d4-a716-446655440000/result
```

---

#### GET /submissions/user/{user_id}

List all submissions by a user with pagination.

**Query Parameters:**

- `skip` (int, default=0): Number of records to skip
- `limit` (int, default=50): Maximum number of records

**Response:** `200 OK`

```json
{
  "total": 3,
  "submissions": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440000",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "repository_id": "660e8400-e29b-41d4-a716-446655440000",
      "status": "completed",
      "score": 85.5,
      "passed_tests": 17,
      "total_tests": 20,
      "submitted_at": "2024-12-16T10:40:00Z",
      "completed_at": "2024-12-16T10:41:30Z",
      "created_at": "2024-12-16T10:40:00Z",
      "updated_at": "2024-12-16T10:41:30Z"
    },
    {
      "id": "771e8400-e29b-41d4-a716-446655440001",
      "user_id": "550e8400-e29b-41d4-a716-446655440000",
      "repository_id": "660e8400-e29b-41d4-a716-446655440000",
      "status": "completed",
      "score": 95.0,
      "passed_tests": 19,
      "total_tests": 20,
      "submitted_at": "2024-12-16T11:20:00Z",
      "completed_at": "2024-12-16T11:21:45Z",
      "created_at": "2024-12-16T11:20:00Z",
      "updated_at": "2024-12-16T11:21:45Z"
    }
  ]
}
```

**Example:**

```bash
# Get first 10 submissions
curl "http://localhost:8000/submissions/user/550e8400-e29b-41d4-a716-446655440000?skip=0&limit=10"

# Get next 10
curl "http://localhost:8000/submissions/user/550e8400-e29b-41d4-a716-446655440000?skip=10&limit=10"
```

---

## Error Responses

### 400 Bad Request

```json
{
  "detail": "Invalid GitHub URL format"
}
```

### 404 Not Found

```json
{
  "detail": "User not found"
}
```

### 409 Conflict

```json
{
  "detail": "User with this username or email already exists"
}
```

### 500 Internal Server Error

```json
{
  "detail": "Internal server error"
}
```

---

## Complete Workflow Example

### 1. Instructor creates account

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "prof_smith",
    "email": "smith@university.edu",
    "is_instructor": true
  }'
# → Returns user_id: "prof-uuid"
```

### 2. Instructor registers assignment repository

```bash
curl -X POST "http://localhost:8000/repositories?user_id=prof-uuid" \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/university/assignment-1",
    "test_command": "pytest -v --json-report",
    "timeout_seconds": 300,
    "max_memory_mb": 1024
  }'
# → Returns repo_id: "repo-uuid"
```

### 3. Student creates account

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "alice_wonder",
    "email": "alice@student.edu",
    "github_username": "alice-wonder",
    "is_instructor": false
  }'
# → Returns user_id: "student-uuid"
```

### 4. Student submits solution

```bash
curl -X POST "http://localhost:8000/submissions?user_id=student-uuid" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_id": "repo-uuid",
    "submission_url": "https://github.com/alice-wonder/assignment-1-solution",
    "branch": "main"
  }'
# → Returns submission_id: "sub-uuid" with status: "queued"
```

### 5. Check submission status (immediately)

```bash
curl http://localhost:8000/submissions/sub-uuid
# → Status: "queued" (still processing)
```

### 6. Wait 30 seconds, check again

```bash
curl http://localhost:8000/submissions/sub-uuid
# → Status: "completed", score: 88.5
```

### 7. Get detailed results

```bash
curl http://localhost:8000/submissions/sub-uuid/result
# → Full test output, feedback, and logs URL
```

### 8. View all submissions

```bash
curl "http://localhost:8000/submissions/user/student-uuid"
# → List of all submissions with scores
```

---

## Rate Limiting (Future)

Once implemented, the API will support:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1671177600
```

---

## Webhooks (Future)

```
POST your-domain.com/webhooks/submission-complete
Content-Type: application/json

{
  "event": "submission.completed",
  "submission_id": "...",
  "status": "completed",
  "score": 88.5,
  "timestamp": "2024-12-16T10:41:30Z"
}
```

---

## OpenAPI Documentation

View interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI JSON: `http://localhost:8000/openapi.json`
