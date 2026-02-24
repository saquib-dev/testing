from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


class DeliveryChannel(Protocol):
    name: str

    def send(self, destination: str, message: str) -> str:
        ...


@dataclass
class EmailChannel:
    name: str = "email"
    sent_messages: list[dict[str, str]] = field(default_factory=list)

    def send(self, destination: str, message: str) -> str:
        message_id = f"EMAIL-{len(self.sent_messages) + 1:04d}"
        self.sent_messages.append({"id": message_id, "to": destination, "message": message})
        return message_id


@dataclass
class SMSChannel:
    name: str = "sms"
    sent_messages: list[dict[str, str]] = field(default_factory=list)

    def send(self, destination: str, message: str) -> str:
        message_id = f"SMS-{len(self.sent_messages) + 1:04d}"
        self.sent_messages.append({"id": message_id, "to": destination, "message": message})
        return message_id


@dataclass
class VoiceCallChannel:
    name: str = "voice"
    call_logs: list[dict[str, str]] = field(default_factory=list)

    def send(self, destination: str, message: str) -> str:
        return self.initiate_call(destination=destination, opener_script=message)

    def initiate_call(self, destination: str, opener_script: str) -> str:
        call_id = f"CALL-{len(self.call_logs) + 1:04d}"
        self.call_logs.append({"id": call_id, "to": destination, "script": opener_script})
        return call_id
