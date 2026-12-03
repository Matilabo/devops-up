import json
import logging
import sys

from app.logging_config import AppJsonFormatter


def make_record(msg="GET %s -> %s", args=("/containers", 200), exc_info=None, **extra):
    record = logging.LogRecord(
        name="app.requests",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=msg,
        args=args,
        exc_info=exc_info,
    )
    record.__dict__.update(extra)
    return record


def test_formatea_el_evento_como_json():
    record = make_record(method="GET", path="/containers", status_code=200, duration_ms=3.2)

    event = json.loads(AppJsonFormatter().format(record))

    assert event["level"] == "INFO"
    assert event["logger"] == "app.requests"
    assert event["message"] == "GET /containers -> 200"
    assert event["path"] == "/containers"
    assert event["status_code"] == 200
    assert event["duration_ms"] == 3.2
    assert event["timestamp"].endswith("+00:00")


def test_omite_campos_que_no_vienen_en_el_evento():
    event = json.loads(AppJsonFormatter().format(make_record()))

    assert "status_code" not in event


def test_conserva_las_tildes_sin_escapar():
    line = AppJsonFormatter().format(make_record(msg="respuesta ñandú", args=()))

    assert "ñandú" in line


def test_incluye_la_traza_en_el_campo_exception():
    try:
        raise ValueError("falló")
    except ValueError:
        record = make_record(msg="error", args=(), exc_info=sys.exc_info())

    event = json.loads(AppJsonFormatter().format(record))

    assert "ValueError: falló" in event["exception"]


def test_no_vuelca_la_plantilla_con_colores_de_uvicorn():
    record = make_record(msg="Uvicorn running on %s", args=(), color_message="\x1b[1m%s")

    event = json.loads(AppJsonFormatter().format(record))

    assert "color_message" not in event
