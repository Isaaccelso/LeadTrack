"""Formato de logs coletado por Docker/Dokploy, sem depender de arquivos."""

from datetime import datetime, timezone
import json
import logging
import os
import socket


class ContainerFormatter(logging.Formatter):
    def format(self, record):
        event = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "leadtrack",
            "instance": socket.gethostname(),
            "version": os.environ.get("GIT_COMMIT", "unknown"),
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key in ("event", "returncode", "duration_ms", "stream"):
            if hasattr(record, key):
                event[key] = getattr(record, key)
        if record.exc_info:
            event["exception"] = self.formatException(record.exc_info)
        return json.dumps(event, ensure_ascii=False)
