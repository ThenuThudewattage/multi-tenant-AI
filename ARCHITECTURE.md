"""Architecture and design documentation."""

# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                      External Clients                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Nginx Reverse Proxy                          │
│         (Rate Limiting, SSL/TLS, Request Routing)               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  FastAPI Application (3+ instances)             │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Tenant Middleware                           │  │
│  │    (X-Tenant-ID extraction & validation)                │  │
│  └──────────────────────────────────────────────────────────┘  │
│                          │                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  API Routes (v1)                         │  │
│  │  ┌──────────────────────────────────────────────────┐   │  │
│  │  │  /health  /workflows  /agents  /tools            │   │  │
│  │  └──────────────────────────────────────────────────┘   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                          │                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │               Service Layer                             │  │
│  │  ┌────────────────────────────────────────────────┐    │  │
│  │  │ DatabaseService  RedisService  TenantService   │    │  │
│  │  └────────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                          │                                      │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            Agent Layer (Workflow Engine)                │  │
│  │  ┌────────────────────────────────────────────────┐    │  │
│  │  │ WorkflowBuilder → ResearchAndVerifyWorkflow    │    │  │
│  │  │   └─► RepearchNode → ReviewNode                │    │  │
│  │  │ ToolRegistry (Built-in + Custom)              │    │  │
│  │  └────────────────────────────────────────────────┘    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
        │                   │                      │
        │                   │                      │
        ▼                   ▼                      ▼
  ┌──────────────┐  ┌──────────────┐       ┌──────────────┐
  │ PostgreSQL   │  │ Redis Cache  │       │  External    │
  │ with pgvector│  │ & State      │       │  LLM APIs    │
  │              │  │              │       │  (OpenAI)    │
  │ (Workflows,  │  │ Fast R/W     │       │              │
  │  Agents,     │  │ TTL support  │       │              │
  │  Tools,      │  │              │       │              │
  │  Execution)  │  │              │       │              │
  └──────────────┘  └──────────────┘       └──────────────┘
```

## Component Architecture

### 1. API Layer (`app/api/v1/`)
- **Health Endpoints**: Application and dependency status
- **Workflow Routes**: CRUD + execution
- **Agent Routes**: Management and querying
- **Tool Routes**: Registry and invocation

### 2. Middleware Layer (`app/middleware/`)
- **TenantMiddleware**: Extracts X-Tenant-ID header
  - Validates tenant existence
  - Stores in request state for dependency injection
  - Implements tenant context propagation

### 3. Service Layer (`app/services/`)
- **DatabaseService**: AsyncSQL session management
  - Connection pooling
  - Auto-migration support
- **RedisService**: Singleton cache manager
  - JSON serialization/deserialization
  - TTL support
  - Atomic operations
- **TenantService**: Multi-tenant operations
  - RLS mock implementation
  - Soft delete handling
  - Query filtering

### 4. Agent Layer (`app/agents/`)
- **WorkflowBuilder**: Factory pattern for workflow creation
- **ResearchAndVerifyWorkflow**: LangGraph-inspired state machine
  - Researcher Node: Initial analysis generation
  - Reviewer Node: Brand voice validation
  - State management via Redis
- **ToolRegistry**: Dynamic tool registration and invocation
  - Built-in tools (search, calculate, time)
  - Custom tool registration
  - Async/sync invocation support

### 5. Schema Layer (`app/schemas/`)
- Pydantic v2 models for strict validation
- Nested models for complex inputs
- Response schemas with from_attributes

### 6. Model Layer (`app/models/`)
- SQLAlchemy ORM models
- Multitenancy with tenant_id foreign key
- Indexes for query optimization
- Audit timestamps

## Multi-Tenancy Implementation

### RLS (Row-Level Security) Mock

The platform implements RLS at the application level:

```
Request with X-Tenant-ID Header
    │
    ├─► TenantMiddleware
    │   └─ Extract tenant_id
    │
    ├─► Request State
    │   └─ Store tenant_id
    │
    ├─► Endpoint Handler
    │   └─ Inject via get_tenant_id() dependency
    │
    ├─► TenantService
    │   └─ Apply query filters
    │
    └─► Database Query
        └─ WHERE tenant_id = {extracted_id}
```

### Tenant Isolation Guarantees

1. **Header Validation**: X-Tenant-ID must be present
2. **Query Filtering**: All queries scoped to tenant
3. **Soft Deletes**: Inactive tenants return 404
4. **Cache Isolation**: Redis keys include tenant_id
5. **Audit Trail**: All operations include tenant context

## Workflow State Machine

### Research-and-Verify Workflow

```
State Transitions:

    ┌──────────────┐
    │   PENDING    │  (Initial state)
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │ RESEARCHING  │  (Researcher node executing)
    └──────┬───────┘
           │
           ▼
    ┌──────────────┐
    │  REVIEWING   │  (Reviewer node executing)
    └──────┬───────┘
           │
      ┌────┴────┐
      │          │
      ▼          ▼
┌──────────┐ ┌─────────┐
│COMPLETED │ │ FAILED  │
└──────────┘ └─────────┘
```

### State Data
```json
{
  "query": "Market research question",
  "research_output": "Generated research content",
  "review_output": {
    "is_approved": true,
    "score": 0.85,
    "feedback": ["Feedback items..."],
    "brand_voice_alignment": 0.85
  },
  "is_verified": true,
  "verification_score": 0.85,
  "error": null
}
```

## Data Flow for Workflow Execution

```
Client Request
│
├─► Middleware: Extract X-Tenant-ID
│
├─► Endpoint: /workflows/{id}/execute
│   └─► get_tenant_id() dependency
│   └─► get_db() dependency
│
├─► Service: TenantService.get_tenant()
│   └─► Verify tenant exists & active
│
├─► Agent: WorkflowBuilder.create("research_and_verify")
│   └─► ResearchAndVerifyWorkflow.execute(query)
│
├─► Agent: ResearchNode.execute()
│   └─► LLM call → research_output
│   └─► Cache result
│
├─► Agent: ReviewNode.execute()
│   └─► Load Brand Voice
│   └─► LLM validation → review_output
│   └─► Cache result
│
├─► Database: Save WorkflowExecution
│   └─► INSERT with tenant_id
│
└─► Response: Final state + execution_id
```

## Tool Registry Pattern

### Registration Flow

```
Tool Definition
│
├─► Option 1: Direct Registration
│   ToolRegistry.register("name", function)
│
├─► Option 2: Module Import
│   ToolRegistry.register_from_module("module.path", "function_name")
│
└─► Option 3: Database Load
    await ToolRegistry.load_tenant_tools(session, tenant_id)
```

### Invocation Flow

```
Agent needs to call tool
│
├─► ToolRegistry.invoke_tool("tool_name", **kwargs)
│   ├─► Get tool from registry
│   ├─► Detect if async
│   ├─► Call with arguments
│   └─► Return result
│
└─► Tool result integrated in workflow
```

## Performance Considerations

### Query Optimization

1. **Indexes**: Strategic indexes on tenant_id, state, created_at
2. **Connection Pooling**: AsyncPg with pooling
3. **Lazy Loading**: N+1 query prevention
4. **Query Batching**: Redis pipelining

### Caching Strategy

- **Workflow Results**: 24 hours TTL
- **Tenant Info**: 24 hours TTL
- **Agent Config**: 1 hour TTL
- **Tool Registry**: 1 hour TTL

### Scalability

- **Stateless App**: No session state in memory
- **Read Replicas**: For analytics queries
- **Redis Cluster**: For distributed caching
- **Database Sharding**: By tenant_id for ultra-scale

## Security Model

### Authentication
- JWT tokens for API clients
- Token validation via `decode_access_token()`
- Configurable token expiration

### Authorization
- Tenant context from header
- Role-based access control (RBAC) ready
- Middleware-enforced tenant isolation

### Encryption
- Password hashing with bcrypt
- JWT signing with HS256
- Database encryption at rest (configurable)
- TLS for transit (Nginx termination)

## Error Handling

### Error Levels

1. **Validation**: 422 Unprocessable Entity
2. **Not Found**: 404 Not Found
3. **Unauthorized**: 401 Unauthorized
4. **Forbidden**: 403 Forbidden (tenant mismatch)
5. **Server Error**: 500 Internal Server Error

### Error Response Model

```json
{
  "detail": "Human-readable error message",
  "error_code": "ERROR_CODE",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Deployment Architectures

### Small Scale (Docker Compose)
- Single app instance
- PostgreSQL single instance
- Redis single instance
- Nginx as LB/proxy

### Medium Scale (Kubernetes)
- 3+ app replicas
- PostgreSQL with read replicas
- Redis cluster mode
- Horizontal Pod Autoscaler

### Enterprise Scale (Cloud)
- Multi-region deployment
- RDS Aurora (PostgreSQL)
- ElastiCache Redis
- ALB/NLB load balancing
- CloudFront CDN
- S3 for asset storage
