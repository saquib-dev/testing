from __future__ import annotations

from wsgiref.simple_server import make_server

from agent.channels import EmailChannel, SMSChannel, VoiceCallChannel
from agent.core import AutonomousCommunicationAgent
from agent.integrations import InMemoryCRMConnector, InMemoryTicketingConnector
from agent.models import CustomerProfile
from agent.web import WebsiteController


def create_demo_controller() -> WebsiteController:
    agent = AutonomousCommunicationAgent(
        channels={"voice": VoiceCallChannel(), "sms": SMSChannel(), "email": EmailChannel()},
        crm=InMemoryCRMConnector(),
        ticketing=InMemoryTicketingConnector(),
    )
    customers = [
        CustomerProfile(
            customer_id="C-100",
            full_name="Jamie Chen",
            preferred_language="en",
            phone_number="+12025550123",
            email="jamie@example.com",
            preferences={"preferred_channels": ["voice", "email"]},
        ),
        CustomerProfile(
            customer_id="C-200",
            full_name="María García",
            preferred_language="es",
            phone_number="+34910000001",
            email="maria@example.es",
            preferences={"preferred_channels": ["sms", "email"]},
        ),
    ]
    return WebsiteController(agent=agent, customers=customers)


if __name__ == "__main__":
    controller = create_demo_controller()
    with make_server("0.0.0.0", 8000, controller.wsgi_app) as server:
        print("Website running at http://localhost:8000")
        server.serve_forever()
