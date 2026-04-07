"""Quick start guide for the agentic AI orchestrator."""

# Quick Start Guide

## 5-Minute Setup

### Option 1: Docker Compose (Recommended)

```bash
# 1. Clone and navigate
cd agentic-ai

# 2. Copy environment file
cp .env.example .env

# 3. Start services
docker-compose up -d

# 4. Verify
curl http://localhost:8000/api/v1/health

# 5. View docs
open http://localhost:8000/docs
```

### Option 2: Local Development

```bash
# 1. Python environment
python -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -e ".[dev]"

# 3. Start PostgreSQL & Redis (requires Docker)
docker run -d --name postgres -e POSTGRES_PASSWORD=password -p 5432:5432 postgres:15
docker run -d --name redis -p 6379:6379 redis:7

# 4. Set environment
export DATABASE_URL=postgresql+asyncpg://postgres:password@localhost/agentic_ai
export REDIS_URL=redis://localhost:6379

# 5. Run app
uvicorn asgi:app --reload

# 6. Docs
open http://localhost:8000/docs
```

## Common Tasks

### Create a Tenant

```bash
# Database/CLI approach
docker-compose exec postgres psql -U agentic_user -d agentic_ai

INSERT INTO tenants (id, name, slug, is_active)
VALUES (
  'my-tenant',
  'My Tenant',
  'my-tenant',
  true
);
```

### Create a Workflow

```bash
curl -X POST http://localhost:8000/api/v1/workflows \
  -H "X-Tenant-ID: my-tenant" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Market Research",
    "description": "Analyze market trends"
  }'
```

### Execute a Workflow

```bash
WORKFLOW_ID="<from-previous-response>"

curl -X POST http://localhost:8000/api/v1/workflows/$WORKFLOW_ID/execute \
  -H "X-Tenant-ID: my-tenant" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the latest trends in AI adoption?",
    "max_tokens": 2000
  }'
```

### List Agents

```bash
curl -X GET http://localhost:8000/api/v1/agents \
  -H "X-Tenant-ID: my-tenant"
```

### Register a Custom Tool

```python
# In your code
from app.agents import ToolRegistry

async def my_tool(param: str) -> dict:
    """My custom tool."""
    return {"input": param, "status": "success"}

ToolRegistry.register("my_tool", my_tool)

# Then call it
result = await ToolRegistry.invoke_tool("my_tool", param="test")
```

## Useful Commands

### Using Make

```bash
make help              # Show all commands
make install           # Install dependencies
make dev              # Install dev dependencies
make run              # Run locally
make test             # Run tests
make lint             # Check code quality
make format           # Format code
make docker-up        # Start Docker stack
make docker-down      # Stop Docker stack
make db-shell         # Access database
make redis-shell      # Access Redis
make check-health     # Health check
make docs-local       # Open API docs
make all              # Run full check
```

### Docker Commands

```bash
# View logs
docker-compose logs -f app
docker-compose logs -f postgres
docker-compose logs -f redis

# Execute commands
docker-compose exec app bash
docker-compose exec postgres psql -U agentic_user -d agentic_ai

# Cleanup
docker-compose down      # Stop services
docker-compose down -v   # Stop and remove volumes (caution!)
docker system prune      # Clean up unused resources
```

## Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL connection | `postgresql://user:pass@localhost/db` |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | Must be 32+ chars |
| `OPENAI_API_KEY` | LLM API key | `sk-...` |
| `ENV` | Environment | `development` or `production` |
| `DEBUG` | Debug mode | `true` or `false` |
| `LOG_LEVEL` | Logging level | `INFO`, `DEBUG`, `ERROR` |

## Project Structure Overview

```
agentic-ai/
├── app/                    # Main application
│   ├── api/               # API routes
│   ├── agents/            # Workflow & agent logic
│   ├── core/              # Config & security
│   ├── middleware/        # Request processing
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   └── services/          # Business logic
├── tests/                  # Test files
├── scripts/               # Utility scripts
├── docker-compose.yml     # Docker configuration
├── Dockerfile            # Application image
├── pyproject.toml        # Project metadata
├── README.md             # Documentation
├── DEPLOYMENT.md         # Deployment guide
└── ARCHITECTURE.md       # Architecture docs
```

## Common Issues

### Port Already in Use
```bash
# Find process on port 8000
lsof -i :8000
# Kill process
kill -9 <PID>
```

### Database Connection Error
```bash
# Verify PostgreSQL is running
docker-compose ps postgres

# Check database URL
echo $DATABASE_URL

# Test connection
docker-compose exec postgres psql -U agentic_user -d agentic_ai -c "SELECT 1"
```

### Redis Connection Error
```bash
# Verify Redis is running
docker-compose ps redis

# Test connection
redis-cli ping

# Should return: PONG
```

### Missing Tenant in Header
```
Error: Missing required header: X-Tenant-ID
Solution: Add header to all API requests
-H "X-Tenant-ID: your-tenant-id"
```

## Next Steps

1. **Read Documentation**
   - [README.md](README.md) - Full documentation
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design
   - [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment

2. **Explore API**
   - Visit `http://localhost:8000/docs` for interactive docs
   - Try endpoints with sample data

3. **Customize Tools**
   - Add custom tools in `app/agents/custom_tools_example.py`
   - Register tools in `ToolRegistry`

4. **Deploy**
   - Follow [DEPLOYMENT.md](DEPLOYMENT.md)
   - Choose deployment platform (Docker, K8s, Cloud)

## Support

- Check logs: `docker-compose logs app`
- Run tests: `pytest tests/ -v`
- Check health: `curl http://localhost:8000/api/v1/health`

Happy building! 🚀
