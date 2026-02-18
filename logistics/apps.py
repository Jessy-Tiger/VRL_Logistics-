from django.apps import AppConfig


class LogisticsConfig(AppConfig):
    name = 'logistics'

    def ready(self):
        # Import signals to ensure they are registered when app is ready
        try:
            import logistics.signals  # noqa: F401
        except Exception:
            # Avoid raising on import errors during migrations or tests
            pass
