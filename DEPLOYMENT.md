"""Deployment guide and best practices."""

# Agentic AI Orchestrator - Deployment Guide

## Pre-Deployment Checklist

- [ ] Set production environment variables (.env)
- [ ] Update SECRET_KEY to a secure random value
- [ ] Configure OPENAI_API_KEY
- [ ] Setup external PostgreSQL backup
- [ ] Enable Redis persistence
- [ ] Configure SSL/TLS certificates
- [ ] Setup monitoring and logging
- [ ] Create database backup
- [ ] Load test the application

## Environment Configuration

### Production Variables

```bash
# Application
ENV=production
DEBUG=false
LOG_LEVEL=INFO
APP_WORKERS=4  # Set based on CPU cores

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@rds-endpoint:5432/db
DATABASE_ECHO=false
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://redis-endpoint:6379/0
REDIS_CACHE_TTL=3600

# Security (MUST change in production)
SECRET_KEY=<generate-with-secrets.token_urlsafe(32)>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# LLM
OPENAI_API_KEY=sk-your-api-key
LLM_MODEL=gpt-4

# Multi-tenancy
ENABLE_TENANT_ISOLATION=true
```

## Docker Deployment

### Building for Production

```bash
# Build image with tag
docker build -t agentic-ai:1.0.0 .

# Tag for registry
docker tag agentic-ai:1.0.0 registry.example.com/agentic-ai:1.0.0

# Push to registry
docker push registry.example.com/agentic-ai:1.0.0
```

### Docker Compose (Limited Scale)

For small deployments (< 10 tenants):

```bash
# Start with env file
docker-compose --env-file .env.production up -d

# View logs
docker-compose logs -f app

# Update image
docker-compose pull
docker-compose up -d
```

## Kubernetes Deployment

For production deployments (10+ tenants):

### Helm Chart Structure

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: agentic-ai-app
spec:
  replicas: 3
  selector:
    matchLabels:
      app: agentic-ai
  template:
    metadata:
      labels:
        app: agentic-ai
    spec:
      containers:
      - name: app
        image: registry.example.com/agentic-ai:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: agentic-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: agentic-secrets
              key: redis-url
        livenessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
```

### Service

```yaml
# service.yaml
apiVersion: v1
kind: Service
metadata:
  name: agentic-ai-service
spec:
  selector:
    app: agentic-ai
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Deploy

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f hpa.yaml

# Check status
kubectl get deployments
kubectl get pods
kubectl logs deployment/agentic-ai-app
```

## Database Scaling

### PostgrSQL Read Replicas

```bash
# Create read replica in AWS RDS
aws rds create-db-instance-read-replica \
  --db-instance-identifier agentic-ai-read-1 \
  --source-db-instance-identifier agentic-ai-primary

# Connect read replicas for analytics
# PRIMARY: postgresql://user:pass@primary.rds.amazonaws.com/db
# READ: postgresql://user:pass@read.rds.amazonaws.com/db
```

### Connection Pooling with PgBouncer

```ini
# pgbouncer.ini
[databases]
agentic_ai = host=rds-endpoint port=5432 dbname=agentic_ai

[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 25
min_pool_size = 10
```

## Redis Clustering

```bash
# Enable Redis Cluster mode
aws elasticache create-replication-group \
  --replication-group-description "Agentic AI Cache" \
  --engine redis \
  --engine-version 7.0 \
  --cache-node-type cache.r6g.xlarge \
  --num-cache-clusters 3 \
  --automatic-failover-enabled \
  --multi-az-enabled
```

## Monitoring & Observability

### CloudWatch Metrics

```python
# Log to CloudWatch
import watchtower
import logging

logger = logging.getLogger(__name__)
logger.addHandler(watchtower.CloudWatchLogHandler())

# Custom metrics
cloudwatch = boto3.client('cloudwatch')
cloudwatch.put_metric_data(
    Namespace='AgenticAI',
    MetricData=[
        {
            'MetricName': 'WorkflowExecutionTime',
            'Value': execution_time,
            'Unit': 'Seconds'
        }
    ]
)
```

### Application Monitoring

```bash
# APM with New Relic
pip install newrelic
NEW_RELIC_CONFIG_FILE=newrelic.ini newrelic-admin run-python asgi:app

# APM with DataDog
pip install ddtrace
ddtrace-run uvicorn asgi:app
```

## Backup & Recovery

### Database Backups

```bash
# Automated backups (RDS)
aws rds create-db-snapshot \
  --db-instance-identifier agentic-ai \
  --db-snapshot-identifier agentic-ai-backup-$(date +%Y%m%d)

# Point-in-time recovery
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier agentic-ai-restore \
  --db-snapshot-identifier agentic-ai-backup-20240101
```

### Redis Persistence

```bash
# Enables AOF persistence
redis-cli CONFIG SET appendonly yes
redis-cli CONFIG SET appendfsync everysec

# Backup Redis
BGSAVE
scp /var/lib/redis/dump.rdb backup-location/
```

## Performance Tuning

### Database Query Optimization

```sql
-- Analyze slow queries
EXPLAIN ANALYZE SELECT * FROM workflows WHERE tenant_id = 'xxx' AND state = 'pending';

-- Add indexes for common queries
CREATE INDEX idx_workflows_tenant_created 
  ON workflows(tenant_id, created_at DESC);

-- Vacuum and analyze
VACUUM ANALYZE workflows;
```

### Application Caching

```python
# Cache workflow results for 1 hour
await RedisService.set(
    f"workflow:{workflow_id}",
    result,
    ttl=3600
)

# Cache tenant info
await RedisService.set(
    f"tenant:{tenant_id}",
    tenant_data,
    ttl=86400  # 24 hours
)
```

## Scaling Strategies

### Horizontal Scaling

1. **Load Balancer**: Distribute traffic across multiple app instances
2. **Stateless Design**: No session state in app memory
3. **Shared Cache**: Use Redis for state across instances
4. **Database Connection Pooling**: Share DB connections

### Vertical Scaling

1. Increase CPU and memory allocations
2. Optimize database queries
3. Implement caching layers
4. Use read replicas for analytics

### Async Operations

```python
# Long-running tasks with background workers
from celery import Celery

app = Celery('agentic_ai', broker='redis://redis:6379')

@app.task
def execute_workflow_async(workflow_id, query):
    # Long-running task
    result = execute_workflow(workflow_id, query)
    # Store result in cache/database
    return result
```

## Security Best Practices

### Network Security

- Use VPC with private subnets for database
- Enable VPC Security Groups/Network ACLs
- Use AWS Secrets Manager for credentials
- Enable encryption in transit (TLS/SSL)

### Database Security

- Enable encryption at rest
- Use strong, rotated passwords
- Implement database firewall rules
- Enable audit logging

### Application Security

- Rotate JWT secrets regularly
- Implement rate limiting
- Use security headers (CORS, CSP, HSTS)
- Keep dependencies updated
- Run regular security scans

## Incident Response

### Application Errors

```bash
# Check logs
docker-compose logs app | grep ERROR
kubectl logs deployment/agentic-ai-app | grep ERROR

# Set alert thresholds
# - Error rate > 1% 
# - Response time > 1000ms
# - Database connection failures
```

### Database Issues

```bash
# Monitor connections
SELECT count(*) FROM pg_stat_activity;

# Kill long-running queries
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state = 'active' AND query_start < now() - interval '10 minutes';

# Reindex tables
REINDEX TABLE workflows;
```

### Recovery Steps

1. Check application and database health
2. Review recent logs
3. Rollback to previous version if necessary
4. Scale up resources if needed
5. Execute incident postmortem

## Rollout & Rollback

### Blue-Green Deployment

```bash
# Deploy new version to green environment
docker tag agentic-ai:1.1.0 agentic-ai-green:latest
docker run -d --name agentic-ai-green agentic-ai-green:latest

# Test new version
curl http://green.example.com/api/v1/health

# Switch traffic (update DNS/LB)
# If issues: Switch back to blue
```

### Canary Deployments

```yaml
# Kubernetes Canary with traffic split
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: agentic-ai
spec:
  hosts:
  - agentic-ai.example.com
  http:
  - match:
    - uri:
        prefix: "/"
    route:
    - destination:
        host: agentic-ai-v1.0
      weight: 90
    - destination:
        host: agentic-ai-v1.1
      weight: 10
```

## Additional Resources

- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Kubernetes Best Practices](https://kubernetes.io/docs/concepts/configuration/overview/)
- [PostgreSQL Replication](https://www.postgresql.org/docs/current/warm-standby.html)
- [Redis Cluster](https://redis.io/docs/management/scaling/)
