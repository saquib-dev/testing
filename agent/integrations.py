from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .models import InteractionRecord


class CRMConnector(Protocol):
    def upsert_interaction(self, record: InteractionRecord) -> None:
        ...


class TicketingConnector(Protocol):
    def create_or_update_ticket(self, customer_id: str, summary: str, severity: str) -> str:
        ...


@dataclass
class InMemoryCRMConnector:
    interactions: list[InteractionRecord] = field(default_factory=list)

    def upsert_interaction(self, record: InteractionRecord) -> None:
        self.interactions.append(record)


@dataclass
class InMemoryTicketingConnector:
    tickets: dict[str, dict[str, str]] = field(default_factory=dict)

    def create_or_update_ticket(self, customer_id: str, summary: str, severity: str) -> str:
        ticket_id = f"T-{len(self.tickets) + 1:04d}"
        self.tickets[ticket_id] = {
            "customer_id": customer_id,
            "summary": summary,
            "severity": severity,
        }
        return ticket_id
