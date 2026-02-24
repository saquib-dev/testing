from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

SUPPORTED_CHANNELS = {"email", "sms", "voice"}
SUPPORTED_URGENCY = {"low", "medium", "high", "critical"}


@dataclass(slots=True)
class CustomerProfile:
    customer_id: str
    full_name: str
    preferred_language: str
    phone_number: str | None = None
    email: str | None = None
    timezone: str = "UTC"
    preferences: dict[str, Any] = field(default_factory=dict)

    def preferred_channel_order(self) -> list[str]:
        preferred = self.preferences.get("preferred_channels", [])
        if isinstance(preferred, list) and preferred:
            return [c for c in preferred if c in SUPPORTED_CHANNELS]
        return ["voice", "sms", "email"]


@dataclass(slots=True)
class InteractionRequest:
    topic: str
    objective: str
    urgency: str
    channel: str | None = None
    initiated_by_agent: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.channel is not None and self.channel not in SUPPORTED_CHANNELS:
            raise ValueError(f"Unsupported channel '{self.channel}'. Expected one of {sorted(SUPPORTED_CHANNELS)}")
        if self.urgency not in SUPPORTED_URGENCY:
            raise ValueError(f"Unsupported urgency '{self.urgency}'. Expected one of {sorted(SUPPORTED_URGENCY)}")


@dataclass(slots=True)
class InteractionRecord:
    customer_id: str
    channel: str
    summary: str
    language: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
