"""API routers."""
from .submissions import router as submissions_router
from .users import router as users_router
from .repositories import router as repositories_router
from .health import router as health_router

__all__ = [
    "submissions_router",
    "users_router",
    "repositories_router",
    "health_router",
]
