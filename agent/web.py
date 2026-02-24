from __future__ import annotations

from dataclasses import dataclass
from html import escape
from urllib.parse import parse_qs

from .core import AutonomousCommunicationAgent
from .models import CustomerProfile, InteractionRequest


@dataclass
class WebsiteController:
    agent: AutonomousCommunicationAgent
    customers: list[CustomerProfile]

    def list_customers_page(self) -> str:
        rows = []
        for customer in self.customers:
            rows.append(
                "<tr>"
                f"<td>{escape(customer.customer_id)}</td>"
                f"<td>{escape(customer.full_name)}</td>"
                f"<td>{escape(customer.preferred_language)}</td>"
                f"<td>{escape(customer.email or '-')}</td>"
                f"<td>{escape(customer.phone_number or '-')}</td>"
                "<td>"
                "<form method='POST' action='/contact'>"
                f"<input type='hidden' name='customer_id' value='{escape(customer.customer_id)}' />"
                "<input type='hidden' name='topic' value='service update' />"
                "<input type='hidden' name='objective' value='provide a personalized proactive update' />"
                "<button type='submit'>Contact directly</button>"
                "</form>"
                "</td>"
                "</tr>"
            )
        table_rows = "".join(rows)
        return (
            "<html><body>"
            "<h1>Customer Communication Console</h1>"
            "<p>Endpoints: <a href='/'>/</a> and <a href='/customers'>/customers</a></p>"
            "<table border='1'>"
            "<thead><tr><th>ID</th><th>Name</th><th>Lang</th><th>Email</th><th>Phone</th><th>Action</th></tr></thead>"
            f"<tbody>{table_rows}</tbody>"
            "</table>"
            "</body></html>"
        )

    def contact_customer(self, customer_id: str, topic: str, objective: str) -> dict[str, str]:
        customer = self._find_customer(customer_id)
        request = InteractionRequest(
            topic=topic,
            objective=objective,
            urgency="high",
            channel=None,
            initiated_by_agent=True,
        )
        return self.agent.handle_interaction(customer, request)

    def wsgi_app(self, environ: dict, start_response):
        method = environ.get("REQUEST_METHOD", "GET")
        path = environ.get("PATH_INFO", "/")

        if method == "GET" and path in {"/", "/customers", "/customers/"}:
            body = self.list_customers_page().encode("utf-8")
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body)))])
            return [body]

        if method == "POST" and path == "/contact":
            try:
                size = int(environ.get("CONTENT_LENGTH", "0"))
            except ValueError:
                size = 0
            data = environ["wsgi.input"].read(size).decode("utf-8")
            form = parse_qs(data)
            customer_id = form.get("customer_id", [""])[0]
            topic = form.get("topic", ["service update"])[0]
            objective = form.get("objective", ["provide a personalized proactive update"])[0]
            try:
                result = self.contact_customer(customer_id=customer_id, topic=topic, objective=objective)
            except ValueError as exc:
                body = (
                    "<html><body>"
                    "<h2>Unable to contact customer</h2>"
                    f"<p>{escape(str(exc))}</p>"
                    "<a href='/customers'>Back to customers</a>"
                    "</body></html>"
                ).encode("utf-8")
                start_response(
                    "400 Bad Request",
                    [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body)))],
                )
                return [body]

            body = (
                "<html><body>"
                f"<p>Contacted {escape(customer_id)} via {escape(result['channel'])}.</p>"
                f"<p>Delivery ID: {escape(result['delivery_id'])}</p>"
                "<a href='/customers'>Back to customers</a>"
                "</body></html>"
            ).encode("utf-8")
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body)))])
            return [body]

        body = b"<html><body><h2>Not Found</h2><a href='/customers'>Go to customer list</a></body></html>"
        start_response("404 Not Found", [("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(body)))])
        return [body]

    def _find_customer(self, customer_id: str) -> CustomerProfile:
        for customer in self.customers:
            if customer.customer_id == customer_id:
                return customer
        raise ValueError(f"Unknown customer id '{customer_id}'")
