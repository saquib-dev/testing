from io import BytesIO

from agent.channels import EmailChannel, VoiceCallChannel
from agent.core import AutonomousCommunicationAgent
from agent.integrations import InMemoryCRMConnector, InMemoryTicketingConnector
from agent.models import CustomerProfile
from agent.web import WebsiteController


def _start_response_collector(status_holder, headers_holder):
    def start_response(status, headers):
        status_holder.append(status)
        headers_holder.append(headers)

    return start_response


def test_customer_list_page_renders_customer_rows_and_action_button():
    agent = AutonomousCommunicationAgent(
        channels={"voice": VoiceCallChannel(), "email": EmailChannel()},
        crm=InMemoryCRMConnector(),
        ticketing=InMemoryTicketingConnector(),
    )
    controller = WebsiteController(
        agent=agent,
        customers=[
            CustomerProfile(
                customer_id="C-1",
                full_name="Ava",
                preferred_language="en",
                phone_number="+15550001",
                email="ava@example.com",
            )
        ],
    )

    status, headers = [], []
    body = b"".join(
        controller.wsgi_app(
            {"REQUEST_METHOD": "GET", "PATH_INFO": "/", "wsgi.input": BytesIO(b""), "CONTENT_LENGTH": "0"},
            _start_response_collector(status, headers),
        )
    ).decode("utf-8")

    assert status[0].startswith("200")
    assert "Customer Communication Console" in body
    assert "Contact directly" in body
    assert "Ava" in body


def test_contact_endpoint_triggers_direct_outreach():
    crm = InMemoryCRMConnector()
    ticketing = InMemoryTicketingConnector()
    voice = VoiceCallChannel()
    agent = AutonomousCommunicationAgent(
        channels={"voice": voice, "email": EmailChannel()},
        crm=crm,
        ticketing=ticketing,
    )
    controller = WebsiteController(
        agent=agent,
        customers=[
            CustomerProfile(
                customer_id="C-2",
                full_name="Luis",
                preferred_language="es",
                phone_number="+34910000002",
                email="luis@example.es",
                preferences={"preferred_channels": ["voice", "email"]},
            )
        ],
    )

    payload = b"customer_id=C-2&topic=outage&objective=provide+status"
    status, headers = [], []
    body = b"".join(
        controller.wsgi_app(
            {
                "REQUEST_METHOD": "POST",
                "PATH_INFO": "/contact",
                "wsgi.input": BytesIO(payload),
                "CONTENT_LENGTH": str(len(payload)),
            },
            _start_response_collector(status, headers),
        )
    ).decode("utf-8")

    assert status[0].startswith("200")
    assert "Contacted C-2 via voice" in body
    assert len(voice.call_logs) == 1
    assert len(crm.interactions) == 1
    assert len(ticketing.tickets) == 1
