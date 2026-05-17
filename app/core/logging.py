import logging

import structlog

from app.config import get_settings
from app.core.trace import get_request_id


def _add_request_id(_logger, _method_name, event_dict):
    rid = get_request_id()
    if rid:
        event_dict["request_id"] = rid
    return event_dict


def configure_logging() -> None:
    logging.basicConfig(level=get_settings().log_level)
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _add_request_id,
            structlog.processors.JSONRenderer(),
        ],
    )


logger = structlog.get_logger()
