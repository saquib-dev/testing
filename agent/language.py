from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ResponseComposer:
    templates: dict[str, dict[str, str]]

    def compose(self, language: str, greeting_name: str, objective: str, topic: str) -> str:
        lang = language if language in self.templates else "en"
        template = self.templates[lang]["base"]
        return template.format(name=greeting_name, objective=objective, topic=topic)


DEFAULT_TEMPLATES: dict[str, dict[str, str]] = {
    "en": {
        "base": "Hello {name}, I am reaching out to {objective} regarding {topic}. How may I assist you further today?",
    },
    "es": {
        "base": "Hola {name}, me comunico para {objective} sobre {topic}. ¿Cómo puedo ayudarle mejor hoy?",
    },
    "fr": {
        "base": "Bonjour {name}, je vous contacte pour {objective} concernant {topic}. Comment puis-je vous aider davantage aujourd'hui ?",
    },
    "de": {
        "base": "Hallo {name}, ich melde mich, um {objective} bezüglich {topic} zu unterstützen. Wie kann ich Ihnen heute weiterhelfen?",
    },
}
