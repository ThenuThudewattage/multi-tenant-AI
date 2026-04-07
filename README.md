# Agentic AI Orchestrator - Production Grade

A comprehensive, production-ready FastAPI platform for multi-tenant agentic AI orchestration.

## Features

### 🏗️ Architecture
- **Multi-Tenancy**: X-Tenant-ID header extraction with Row-Level Security (RLS) mock
- **Async-First**: Fully asynchronous database queries and AI operations
- **Layered Design**: Clean separation of concerns (API, services, agents, models)
- **Scalability**: Redis caching, connection pooling, stateless design

### 🤖 Agentic Workflow
- **LangGraph-Inspired State Machine**: Research-and-Verify workflow
- **Researcher Node**: Generates research/analysis
- **Reviewer Node**: Validates output against Brand Voice guidelines
- **Tool Registry**: Extensible pattern for registering custom tools

### 🗄️ Data & Storage
- **PostgreSQL + AsyncPg**: High-performance async database access
- **pgvector**: Vector similarity for embeddings (ready for production)
- **Redis**: State management, caching, and audit trails
- **Pydantic v2**: Strict validation for all AI inputs/outputs

### 🔐 Security
- **Multi-Tenant Isolation**: Tenant-scoped queries with RLS simulation
- **JWT Authentication**: Token-based security infrastructure
- **Password Hashing**: Bcrypt for secure password management
- **Request Validation**: Input/output schema validation

### 📦 Docker & Deployment
- **Multi-Stage Build**: Optimized Docker images (~300MB)
- **Docker Compose**: Full stack with PostgreSQL, Redis, Nginx
- **Health Checks**: Built-in monitoring and auto-healing
- **Rate Limiting**: Nginx-based request throttling

## Project Structure

```
agentic-ai/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app factory
│   ├── asgi.py                 # ASGI entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── health.py       # Health check endpoints
│   │       ├── workflows.py    # Workflow CRUD & execution
│   │       └── agents.py       # Agent management
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Settings management
│   │   ├── constants.py        # Constants & enums
│   │   └── security.py         # JWT & password utilities
│   ├── services/
│   │   ├── __init__.py
│   │   ├── database.py         # AsyncSQL setup
│   │   ├── redis_service.py    # Cache operations
│   │   └── tenant_service.py   # Tenant operations & RLS
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── workflow.py         # LangGraph state machine
│   │   ├── nodes.py            # Researcher & Reviewer nodes
│   │   ├── tool_registry.py    # Tool registry pattern
│   │   └── brand_voice.txt     # Brand guidelines
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── workflow.py         # Workflow schemas
│   │   ├── agent.py            # Agent state schemas
│   │   └── tenant.py           # Tenant context
│   ├── middleware/
│   │   ├── __init__.py
│   │   └── tenant_middleware.py# Multi-tenant extraction
│   └── models/
│       ├── __init__.py
│       └── database.py         # SQLAlchemy models
├── pyproject.toml              # Dependencies & build config
├── docker-compose.yml          # Full stack orchestration
├── Dockerfile                  # Multi-stage build
├── nginx.conf                  # Reverse proxy config
├── init-db.sql                 # Database initialization
├── .env.example                # Environment template
└── .gitignore
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- PostgreSQL 15+ (or use Docker)

### Setup with Docker

1. Clone and navigate:
```bash
cd agentic-ai
```

2. Create `.env` from template:
```bash
cp .env.example .env
```

3. Start all services:
```bash
docker-compose up -d
```

4. Verify health:
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

5. Access API docs:
```
http://localhost:8000/docs
```

### Local Development Setup

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -e ".[dev]"
```

3. Setup local environment:
```bash
cp .env.example .env
# Edit .env for local PostgreSQL and Redis
```

4. Initialize database:
```bash
alembic upgrade head
```

5. Run locally:
```bash
uvicorn asgi:app --reload
```

## API Usage

### Health Check
```bash
curl -X GET "http://localhost:8000/api/v1/health"
```

### Create Workflow
```bash
curl -X POST "http://localhost:8000/api/v1/workflows" \
  -H "X-Tenant-ID: default-tenant" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Market Research",
    "description": "Analyze market trends"
  }'
```

### Execute Workflow
```bash
curl -X POST "http://localhost:8000/api/v1/workflows/{workflow_id}/execute" \
  -H "X-Tenant-ID: default-tenant" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Is AI adoption accelerating in enterprises?",
    "max_tokens": 2000
  }'
```

### List Agents
```bash
curl -X GET "http://localhost:8000/api/v1/agents" \
  -H "X-Tenant-ID: default-tenant"
```

## Tool Registry Pattern

### Register Built-in Tools
Tools are automatically available:
- `search_web(query, max_results)` - Mock web search
- `calculate(expression)` - Math evaluation
- `get_current_time()` - Current timestamp

### Register Custom Tools

```python
from app.agents import ToolRegistry

# Option 1: Direct registration
async def my_custom_tool(param1: str) -> dict:
    """Custom tool implementation."""
    return {"result": param1}

ToolRegistry.register("my_tool", my_custom_tool)

# Option 2: Register from module
ToolRegistry.register_from_module("app.tools.custom", "my_function")

# Option 3: Load tenant tools from database
await ToolRegistry.load_tenant_tools(session, tenant_id)

# Invoke tool
result = await ToolRegistry.invoke_tool("my_tool", param1="value")
```

## Multi-Tenancy

### RLS (Row-Level Security) Mock

The platform simulates PostgreSQL RLS at the application level:

```python
# Automatic tenant filtering
from app.services import TenantService

tenant = await TenantService.get_tenant(session, tenant_id)
# Returns None if tenant is inactive (soft delete)

# Manual query filtering
from app.services.tenant_service import TenantService
filtered_query = TenantService.apply_tenant_filter(query, Model, tenant_id)
```

### Headers
All API requests require:
```
X-Tenant-ID: {tenant_id}
```

## Workflow State Machine

The Research-and-Verify workflow has two stages:

```
Input (Query)
    ↓
[Researcher Node] → Generates research output
    ↓
[Reviewer Node] → Validates against brand voice
    ↓
Output (Result + Verification Score)
```

States:
- `pending`: Awaiting execution
- `researching`: Researcher node executing
- `reviewing`: Reviewer node executing
- `completed`: Workflow finished
- `failed`: Workflow encountered error

## Production Deployment

### Scaling Considerations

1. **Database**: 
   - Use AWS RDS PostgreSQL with read replicas
   - Enable automatic backups
   - Monitor slow queries

2. **Cache**:
   - Use AWS ElastiCache Redis (cluster mode)
   - Set appropriate TTL policies
   - Monitor memory usage

3. **Application**:
   - Deploy with Kubernetes or ECS
   - Use load balancer (ALB/NLB)
   - Auto-scale based on CPU/memory

4. **Monitoring**:
   - CloudWatch/DataDog for metrics
   - Structured logging with ELK
   - Alert on error rates & latency

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db

# Cache
REDIS_URL=redis://host:6379/0

# LLM
OPENAI_API_KEY=sk-...

# Security
SECRET_KEY=your-secure-key-min-32-chars
ALGORITHM=HS256

# Application
ENV=production
DEBUG=false
LOG_LEVEL=INFO
```

## Testing

Run test suite:
```bash
pytest tests/ -v --cov=app
```

## Contributing

1. Create feature branch: `git checkout -b feature/my-feature`
2. Make changes and commit: `git commit -am 'Add feature'`
3. Push: `git push origin feature/my-feature`
4. Create pull request

## License

MIT - See LICENSE file

## Support

For issues and questions, open a GitHub issue or contact the team.
