from .auth import router as auth_router
from .assets import router as assets_router
from .departments import router as departments_router
from .categories import router as categories_router
from .employees import router as employees_router
from .movements import router as movements_router
from .disposals import router as disposals_router
from .statistics import router as statistics_router
from .depreciation import router as depreciation_router
from .analytics import router as analytics_router

__all__ = [
    "auth_router",
    "assets_router",
    "departments_router",
    "categories_router",
    "employees_router",
    "movements_router",
    "disposals_router",
    "statistics_router",
    "depreciation_router",
    "analytics_router",
]
