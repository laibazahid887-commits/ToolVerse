from .database_service import DatabaseService, database_service
from .registry_service import ToolRegistryService
from .categories_service import CategoriesService
from .telemetry_service import TelemetryService
from .auth_service import AuthService, auth_service
from .page_settings_service import PageSettingsService, page_settings_service
from .tool_dispatcher import ToolDispatcherService, tool_dispatcher
from .email_service import EmailService, email_service

from .blog_service import BlogService, blog_service
from .ai_article_engine import AIArticleEngine, ai_article_engine

# Application service singletons backed by real database
# Re-export shared database_service singleton
tool_registry = ToolRegistryService(database_service)
categories_service = CategoriesService(database_service)
telemetry_service = TelemetryService(database_service)

# Run initial discovery scan on startup
tool_registry.discover_and_register()

__all__ = [
    "database_service",
    "tool_registry",
    "categories_service",
    "telemetry_service",
    "auth_service",
    "page_settings_service",
    "tool_dispatcher",
    "blog_service",
    "email_service",
    "DatabaseService",
    "ToolRegistryService",
    "CategoriesService",
    "TelemetryService",
    "AuthService",
    "PageSettingsService",
    "ToolDispatcherService",
    "BlogService",
    "EmailService"
]
