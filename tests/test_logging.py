import json
import logging
import sys

from app.logging_config import JsonFormatter


def make_record(**extra):
    record = logging.LogRecord(
        name="app.requests",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="GET %s -> %s",
        args=("/containers", 200),
        exc_info=None,
    )
    record.__dict__.update(extra)
    return record


def test_formatea_el_evento_como_json():
    record = make_record(method="GET", path="/containers", status_code=200, duration_ms=3.2)

    event = json.loads(JsonFormatter().format(record))

    assert event["level"] == "INFO"
    assert event["logger"] == "app.requests"
    assert event["message"] == "GET /containers -> 200"
    assert event["method"] == "GET"
    assert event["path"] == "/containers"
    assert event["status_code"] == 200
    assert event["duration_ms"] == 3.2
    assert event["timestamp"].endswith("+00:00")


def test_incluye_las_claves_requeridas_por_el_checklist():
    event = json.loads(JsonFormatter().format(make_record()))

    assert {"timestamp", "level", "logger", "message"} <= set(event)
    assert "levelname" not in event
    assert "name" not in event


def test_omite_campos_que_no_vienen_en_el_evento():
    event = json.loads(JsonFormatter().format(make_record()))

    assert "status_code" not in event


def test_omite_el_mensaje_con_colores_de_uvicorn():
    record = make_record(color_message="Started server process [\x1b[36m%d\x1b[0m]")

    event = json.loads(JsonFormatter().format(record))

    assert "color_message" not in event
    assert event["message"] == "GET /containers -> 200"


def test_incluye_la_excepcion_si_existe():
    try:
        raise ValueError("boom")
    except ValueError:
        exc_info = sys.exc_info()

    record = make_record()
    record.exc_info = exc_info
    record.levelno = logging.ERROR
    record.levelname = "ERROR"

    event = json.loads(JsonFormatter().format(record))

    assert "exception" in event
    assert "ValueError: boom" in event["exception"]
