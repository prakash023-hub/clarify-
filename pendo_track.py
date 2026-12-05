"""Pendo server-side Track Event helper for Clarify."""
from __future__ import annotations

import logging
import time
from typing import Any

import httpx

logger = logging.getLogger(__name__)

PENDO_DATA_HOST = "https://data.pendo.io"
PENDO_INTEGRATION_KEY = "7c5ab7bb-cb44-40c4-a352-576a50cd93da"


def track(
    event: str,
    properties: dict[str, Any] | None = None,
    visitor_id: str = "system",
    account_id: str = "system",
) -> None:
    """Fire a Pendo server-side track event. Never raises."""
    payload = {
        "type": "track",
        "event": event,
        "visitorId": visitor_id,
        "accountId": account_id,
        "timestamp": int(time.time() * 1000),
        "properties": properties or {},
    }
    try:
        with httpx.Client(timeout=5.0) as client:
            client.post(
                f"{PENDO_DATA_HOST}/data/track",
                headers={
                    "Content-Type": "application/json",
                    "x-pendo-integration-key": PENDO_INTEGRATION_KEY,
                },
                json=payload,
            )
    except Exception:
        logger.debug("Pendo track failed for event=%s", event, exc_info=True)
