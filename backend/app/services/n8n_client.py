from __future__ import annotations

import json
import logging
import urllib.request
from typing import Any, Dict

from app.core.config import get_settings

logger = logging.getLogger("census_mitra.n8n")
settings = get_settings()


def dispatch_n8n_event(event_path: str, payload: Dict[str, Any]) -> bool:
    """Dispatch a privacy-safe webhook event to optional n8n instance when enabled."""
    if not settings.n8n_enabled or not settings.n8n_webhook_base_url:
        return False
    url = f"{settings.n8n_webhook_base_url.rstrip('/')}/{event_path.lstrip('/')}"
    try:
        headers = {"Content-Type": "application/json"}
        if settings.n8n_webhook_secret:
            headers["X-Webhook-Secret"] = settings.n8n_webhook_secret
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=4):
            return True
    except Exception as exc:
        logger.warning("n8n webhook dispatch skipped (%s): %s", event_path, exc)
        return False
