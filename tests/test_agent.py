from agent.channels import EmailChannel, SMSChannel, VoiceCallChannel
from agent.core import AutonomousCommunicationAgent
from agent.integrations import InMemoryCRMConnector, InMemoryTicketingConnector
from agent.models import CustomerProfile, InteractionRequest


def test_voice_call_is_initiated_and_logged():
    crm = InMemoryCRMConnector()
    ticketing = InMemoryTicketingConnector()
    voice = VoiceCallChannel()

    agent = AutonomousCommunicationAgent(
        channels={"voice": voice},
        crm=crm,
        ticketing=ticketing,
    )

    customer = CustomerProfile(
        customer_id="C-001",
        full_name="Alex Morgan",
        preferred_language="en",
        phone_number="+12025550199",
    )
    request = InteractionRequest(
        topic="renewal options",
        objective="review your plan",
        urgency="medium",
        channel="voice",
        initiated_by_agent=True,
    )

    result = agent.handle_interaction(customer, request)

    assert result["delivery_id"].startswith("CALL-")
    assert len(voice.call_logs) == 1
    assert "Alex Morgan" in voice.call_logs[0]["script"]
    assert len(crm.interactions) == 1


def test_multilingual_message_defaults_to_english_when_language_is_unknown():
    crm = InMemoryCRMConnector()
    ticketing = InMemoryTicketingConnector()
    email = EmailChannel()

    agent = AutonomousCommunicationAgent(
        channels={"email": email},
        crm=crm,
        ticketing=ticketing,
    )

    customer = CustomerProfile(
        customer_id="C-002",
        full_name="Sam Lee",
        preferred_language="jp",
        email="sam@example.com",
    )
    request = InteractionRequest(
        topic="account security",
        objective="verify recent activity",
        urgency="high",
        channel="email",
    )

    result = agent.handle_interaction(customer, request)

    assert result["delivery_id"].startswith("EMAIL-")
    assert result["message"].startswith("Hello Sam Lee")


def test_sms_in_spanish_uses_localized_template():
    crm = InMemoryCRMConnector()
    ticketing = InMemoryTicketingConnector()
    sms = SMSChannel()

    agent = AutonomousCommunicationAgent(
        channels={"sms": sms},
        crm=crm,
        ticketing=ticketing,
    )

    customer = CustomerProfile(
        customer_id="C-003",
        full_name="Maria Ruiz",
        preferred_language="es",
        phone_number="+34123456789",
    )
    request = InteractionRequest(
        topic="facturación",
        objective="aclarar una duda",
        urgency="low",
        channel="sms",
    )

    result = agent.handle_interaction(customer, request)

    assert result["message"].startswith("Hola Maria Ruiz")
    assert len(sms.sent_messages) == 1
