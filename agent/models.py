from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class CustomerProfile:
    customer_id: str
    full_name: str
    preferred_language: str
    phone_number: str | None = None
    email: str | None = None
    timezone: str = "UTC"
    preferences: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class InteractionRequest:
    topic: str
    objective: str
    urgency: str
    channel: str
    initiated_by_agent: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class InteractionRecord:
    customer_id: str
    channel: str
    summary: str
    language: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
