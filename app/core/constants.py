"""Application constants."""

# HTTP Headers
TENANT_ID_HEADER = "X-Tenant-ID"
REQUEST_ID_HEADER = "X-Request-ID"

# Workflow States
class WorkflowState:
    """Workflow state constants."""

    PENDING = "pending"
    RESEARCHING = "researching"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    FAILED = "failed"


# Role-Based Access Control
class Roles:
    """Role constants."""

    ADMIN = "admin"
    TENANT_ADMIN = "tenant_admin"
    USER = "user"
    SERVICE = "service"


# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache Keys
CACHE_KEY_WORKFLOWS = "workflows:{tenant_id}"
CACHE_KEY_AGENTS = "agents:{tenant_id}"
CACHE_KEY_TOOLS = "tools:{tenant_id}"
