"""Logs estructurados en JSON: una línea por evento, lista para la plataforma de monitoreo."""

from pythonjsonlogger.core import RESERVED_ATTRS
from pythonjsonlogger.json import JsonFormatter as _BaseJsonFormatter

# Nombres de salida que pide el checklist (timestamp, level, logger, message).
RENAME_FIELDS = {
    "levelname": "level",
    "name": "logger",
    "exc_info": "exception",
}

# uvicorn pasa `color_message` como extra: es el mismo mensaje con códigos de color ANSI.
SKIPPED_FIELDS = [*RESERVED_ATTRS, "color_message"]


class JsonFormatter(_BaseJsonFormatter):
    """Formatter JSON basado en python-json-logger.

    Los campos que el middleware pasa con `extra=` (method, path, status_code,
    duration_ms) se incluyen solos: python-json-logger agrega los extras.
    """

    def __init__(self, *args, **kwargs):
        # `fmt` indica qué atributos base del LogRecord entran al JSON.
        kwargs.setdefault("fmt", "%(levelname)s %(name)s %(message)s")
        kwargs.setdefault("rename_fields", RENAME_FIELDS)
        kwargs.setdefault("reserved_attrs", SKIPPED_FIELDS)
        kwargs.setdefault("timestamp", True)
        super().__init__(*args, **kwargs)


def build_log_config(level: str) -> dict:
    """Configuración para `logging.config.dictConfig`: la app y uvicorn loguean en JSON."""
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"json": {"()": JsonFormatter}},
        "handlers": {
            "stdout": {
                "class": "logging.StreamHandler",
                "formatter": "json",
                "stream": "ext://sys.stdout",
            }
        },
        # Los loggers de uvicorn no tienen handler propio: propagan al root.
        "loggers": {"uvicorn": {"handlers": [], "propagate": True}},
        "root": {"handlers": ["stdout"], "level": level},
    }
