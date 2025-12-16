# Deployment Guide

## Production Deployment

This guide covers deploying the Code Evaluation Platform to production environments.

## Prerequisites

- Docker & Docker Compose or Kubernetes cluster
- PostgreSQL 13+ (managed or self-hosted)
- Redis 6+ (managed or self-hosted)
- S3-compatible storage (AWS S3, MinIO, DigitalOcean Spaces)
- GitHub personal access token with repo scope

## Environment Configuration

### 1. Create Production .env File

```bash
# Database
DATABASE_URL=postgresql://user:password@postgres-prod.example.com:5432/code_eval

# Redis
REDIS_URL=redis://redis-prod.example.com:6379/0

# GitHub
GITHUB_API_TOKEN=ghp_your_token_here

# S3 Storage
S3_ENDPOINT=https://s3.amazonaws.com
S3_BUCKET=your-company-code-eval
S3_ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
S3_SECRET_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY

# Application
ENVIRONMENT=production
```

## Deployment Options

### Option 1: Docker Compose (Single Server)

**Suitable for**: Small to medium deployments (< 100 concurrent submissions)

1. **Prepare server**:

```bash
# Install Docker and Docker Compose
curl -fsSL https://get.docker.com | sh
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose
```

2. **Deploy**:

```bash
git clone <repo-url> /opt/code-eval
cd /opt/code-eval
cp .env.example .env
# Edit .env with production values

# Build images
docker-compose build

# Start services
docker-compose up -d

# Initialize database
docker-compose exec api alembic upgrade head

# Check status
docker-compose ps
docker-compose logs -f
```

3. **Monitor**:

```bash
# View logs
docker-compose logs -f api
docker-compose logs -f worker

# Health check
curl http://localhost:8000/health

# Monitor Redis
docker-compose exec redis redis-cli INFO
```

### Option 2: Kubernetes (Scalable)

**Suitable for**: Large deployments (> 100 concurrent submissions)

1. **Create Kubernetes manifests**:

```yaml
# api-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: code-eval-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: code-eval-api
  template:
    metadata:
      labels:
        app: code-eval-api
    spec:
      containers:
        - name: api
          image: code-eval-api:latest
          ports:
            - containerPort: 8000
          env:
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: code-eval-secrets
                  key: database-url
            - name: REDIS_URL
              valueFrom:
                secretKeyRef:
                  name: code-eval-secrets
                  key: redis-url
          livenessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 30
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health
              port: 8000
            initialDelaySeconds: 10
            periodSeconds: 5
          resources:
            requests:
              memory: "256Mi"
              cpu: "250m"
            limits:
              memory: "512Mi"
              cpu: "500m"

---
# api-service.yaml
apiVersion: v1
kind: Service
metadata:
  name: code-eval-api
spec:
  selector:
    app: code-eval-api
  ports:
    - protocol: TCP
      port: 80
      targetPort: 8000
  type: LoadBalancer

---
# worker-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: code-eval-worker
spec:
  replicas: 5
  selector:
    matchLabels:
      app: code-eval-worker
  template:
    metadata:
      labels:
        app: code-eval-worker
    spec:
      containers:
        - name: worker
          image: code-eval-worker:latest
          env:
            - name: CELERY_BROKER_URL
              valueFrom:
                secretKeyRef:
                  name: code-eval-secrets
                  key: redis-url
            - name: DATABASE_URL
              valueFrom:
                secretKeyRef:
                  name: code-eval-secrets
                  key: database-url
          resources:
            requests:
              memory: "512Mi"
              cpu: "500m"
            limits:
              memory: "1Gi"
              cpu: "1000m"
```

2. **Deploy to Kubernetes**:

```bash
# Create namespace
kubectl create namespace code-eval

# Create secrets
kubectl create secret generic code-eval-secrets \
  --from-literal=database-url=$DATABASE_URL \
  --from-literal=redis-url=$REDIS_URL \
  --from-literal=github-token=$GITHUB_API_TOKEN \
  -n code-eval

# Deploy
kubectl apply -f k8s/ -n code-eval

# Check status
kubectl get pods -n code-eval
kubectl logs -n code-eval deployment/code-eval-api
```

## Database Migrations

### Alembic Setup

1. **Initialize Alembic** (already done in repo):

```bash
alembic init migrations
```

2. **Create migration**:

```bash
alembic revision --autogenerate -m "Initial schema"
```

3. **Apply migrations**:

```bash
# Development
alembic upgrade head

# Production (Docker)
docker-compose exec api alembic upgrade head

# Production (K8s)
kubectl exec -it deployment/code-eval-api -n code-eval -- alembic upgrade head
```

4. **Downgrade migration**:

```bash
alembic downgrade -1  # Revert last migration
```

## Monitoring and Logging

### Application Monitoring

```bash
# Check API health
curl http://your-domain.com/health

# Monitor worker queue
docker-compose exec redis redis-cli
  > LLEN celery
  > LRANGE celery 0 -1
```

### Log Aggregation

```bash
# Collect logs
docker-compose logs > logs.txt

# Stream logs
docker-compose logs -f --tail=100
```

### Metrics Collection

```python
# Example: Prometheus integration (add to api/main.py)
from prometheus_client import Counter, Histogram, generate_latest
from prometheus_client.exposition import REGISTRY

submission_counter = Counter(
    'submissions_total',
    'Total submissions processed',
    ['status']
)

submission_duration = Histogram(
    'submission_duration_seconds',
    'Submission processing time',
)

@app.get("/metrics")
def metrics():
    return generate_latest(REGISTRY)
```

## Backup and Recovery

### PostgreSQL Backup

```bash
# Full backup
docker-compose exec postgres pg_dump -U user code_eval > backup.sql

# Restore
docker-compose exec -T postgres psql -U user code_eval < backup.sql

# Automated backup (crontab)
0 2 * * * docker-compose exec postgres pg_dump -U user code_eval | gzip > /backups/code_eval_$(date +\%Y\%m\%d).sql.gz
```

### S3 Backup

```bash
# Sync S3 bucket
aws s3 sync s3://code-eval-results ./backups/s3-backup --delete

# Restore
aws s3 sync ./backups/s3-backup s3://code-eval-results
```

## Scaling Strategies

### Horizontal Scaling

1. **Multiple API Instances**:

   - Run multiple API containers behind load balancer
   - Stateless design allows unlimited replicas
   - Use docker-compose scale or Kubernetes replicas

2. **Multiple Worker Instances**:

   - Scale workers based on queue depth
   - Celery automatically distributes tasks
   - Monitor queue length and adjust replicas

3. **Database Scaling**:
   - Use read replicas for read-heavy queries
   - Connection pooling with PgBouncer
   - Consider managed PostgreSQL (RDS, CloudSQL)

### Vertical Scaling

Increase resources per instance:

```yaml
# K8s resource limits
resources:
  requests:
    memory: "1Gi"
    cpu: "2000m"
  limits:
    memory: "2Gi"
    cpu: "4000m"
```

## Security Hardening

### Network Security

```bash
# Use HTTPS
- Configure reverse proxy (nginx/HAProxy)
- Use Let's Encrypt for SSL certificates
- Enable HSTS headers

# Firewall rules
- Restrict database access to app servers only
- Restrict Redis access to workers only
- Allow GitHub API outbound only
```

### Secret Management

```bash
# Use secret management services
- AWS Secrets Manager
- HashiCorp Vault
- Kubernetes Secrets (encrypted at rest)

# Environment variables
export DATABASE_URL=$(aws secretsmanager get-secret-value --secret-id db-url --query SecretString --output text)
```

### Rate Limiting

```python
# Add to submissions router
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@router.post("")
@limiter.limit("10/minute")
async def create_submission(...):
    pass
```

## Troubleshooting

### High Worker Queue Depth

```bash
# Check queue size
docker-compose exec redis redis-cli LLEN celery

# Scale workers
docker-compose up -d --scale worker=8

# Monitor worker tasks
docker-compose exec worker celery -A worker.celery inspect active
```

### Database Connection Errors

```bash
# Check connection pool
# Set in docker-compose.yml
environment:
  SQLALCHEMY_POOL_SIZE: 20
  SQLALCHEMY_POOL_RECYCLE: 3600

# Or use connection pooler
# PgBouncer, pgpool-II
```

### Disk Space Issues

```bash
# Clean up old Docker images
docker image prune -a

# Clean up volumes
docker volume prune

# Check S3 bucket size
aws s3 ls s3://code-eval-results --summarize --human-readable --recursive
```

## Disaster Recovery

### Backup Strategy

- Daily automated PostgreSQL backups
- Hourly S3 bucket snapshots
- Point-in-time recovery plan
- Test restores monthly

### High Availability Setup

- Multi-zone deployments
- Database replication
- Redis Sentinel for failover
- Automated health checks and recovery

## Performance Optimization

### Database Optimization

```sql
-- Create indexes on frequently queried columns
CREATE INDEX idx_submission_user_id ON submissions(user_id);
CREATE INDEX idx_submission_status ON submissions(status);
CREATE INDEX idx_submission_created_at ON submissions(created_at DESC);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM submissions WHERE user_id = $1;
```

### Caching Strategy

```python
# Cache GitHub API responses
@cache.cached(timeout=3600, key_prefix='github_repo:')
async def get_repository_info(owner: str, repo: str):
    ...

# Cache frequently accessed submissions
redis.setex(f"submission:{submission_id}", 300, submission_json)
```

### Async Optimization

```python
# Use connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,
)
```

## Support and Maintenance

For issues or questions:

1. Check logs: `docker-compose logs`
2. Review README.md and this guide
3. Open GitHub issue with error details
4. Contact DevOps team for infrastructure issues

## Checklist for Production

- [ ] Environment variables configured
- [ ] Database migrations applied
- [ ] S3 bucket created and accessible
- [ ] GitHub API token valid
- [ ] SSL/TLS certificates installed
- [ ] Monitoring and alerting configured
- [ ] Backup strategy implemented
- [ ] Disaster recovery tested
- [ ] Load balancer configured
- [ ] Rate limiting enabled
- [ ] Security audit completed
- [ ] Documentation updated
