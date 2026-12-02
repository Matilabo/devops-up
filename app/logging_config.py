"""Logs estructurados en JSON: una línea por evento, lista para la plataforma de monitoreo."""

from pythonjsonlogger.core import RESERVED_ATTRS
from pythonjsonlogger.json import JsonFormatter


class AppJsonFormatter(JsonFormatter):
    """Formato JSON con los nombres de campo de la app.

    Los atributos que se pasan con `extra=` (method, path, status_code, duration_ms,
    in_flight, etc.) se copian solos al JSON: no hace falta listarlos.
    """

    def __init__(self) -> None:
        super().__init__(
            fmt="%(levelname)s %(name)s %(message)s",
            rename_fields={
                "levelname": "level",
                "name": "logger",
                "exc_info": "exception",
            },
            timestamp=True,
            json_ensure_ascii=False,
            # uvicorn agrega una plantilla con colores (ANSI) que no aporta nada al log.
            reserved_attrs=(*RESERVED_ATTRS, "color_message"),
        )


def build_log_config(level: str) -> dict:
    """Configuración para `logging.config.dictConfig`: la app y uvicorn loguean en JSON."""
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"json": {"()": AppJsonFormatter}},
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
