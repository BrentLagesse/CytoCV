"""App configuration for the core Django app."""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configuration for the core application."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self) -> None:
        from . import checks  # noqa: F401  Register deployment checks.
