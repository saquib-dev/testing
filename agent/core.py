from __future__ import annotations

from dataclasses import dataclass

from .channels import DeliveryChannel
from .integrations import CRMConnector, TicketingConnector
from .language import DEFAULT_TEMPLATES, ResponseComposer
from .models import CustomerProfile, InteractionRecord, InteractionRequest


@dataclass
class AutonomousCommunicationAgent:
    channels: dict[str, DeliveryChannel]
    crm: CRMConnector
    ticketing: TicketingConnector
    composer: ResponseComposer = ResponseComposer(DEFAULT_TEMPLATES)

    def handle_interaction(self, customer: CustomerProfile, request: InteractionRequest) -> dict[str, str]:
        destination = self._resolve_destination(customer, request.channel)
        personalized_message = self.composer.compose(
            language=customer.preferred_language,
            greeting_name=customer.full_name,
            objective=request.objective,
            topic=request.topic,
        )

        channel = self.channels[request.channel]
        delivery_id = channel.send(destination=destination, message=personalized_message)

        record = InteractionRecord(
            customer_id=customer.customer_id,
            channel=request.channel,
            summary=personalized_message,
            language=customer.preferred_language,
            metadata={
                "delivery_id": delivery_id,
                "urgency": request.urgency,
                "initiated_by_agent": str(request.initiated_by_agent),
            },
        )
        self.crm.upsert_interaction(record)

        ticket_id = self.ticketing.create_or_update_ticket(
            customer_id=customer.customer_id,
            summary=f"{request.topic}: {request.objective}",
            severity=request.urgency,
        )

        return {
            "delivery_id": delivery_id,
            "ticket_id": ticket_id,
            "message": personalized_message,
        }

    def _resolve_destination(self, customer: CustomerProfile, channel: str) -> str:
        if channel == "email" and customer.email:
            return customer.email
        if channel in {"sms", "voice"} and customer.phone_number:
            return customer.phone_number
        raise ValueError(f"No valid destination for channel '{channel}'")
