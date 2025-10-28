# core/sentry_config.py
import os
import logging
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
from dotenv import load_dotenv

load_dotenv()
 
sentry_logging = LoggingIntegration(
    level=logging.INFO,        # breadcrumbs para INFO e acima
    event_level=logging.WARNING  # WARNING e acima vira evento enviado ao Sentry
)

SENSITIVE_KEYS = {
    "token", "password", "password1", "password2",
    "authorization", "auth", "link", "csrfmiddlewaretoken",
    "api_key", "access_token"
}

def scrub(obj):
    """Remove/mascara chaves sensíveis recursivamente em dicts/listas."""
    if isinstance(obj, dict):
        new = {}
        for k, v in obj.items():
            if k and k.lower() in SENSITIVE_KEYS:
                new[k] = "[redacted]"
            else:
                new[k] = scrub(v)
        return new
    if isinstance(obj, list):
        return [scrub(i) for i in obj]
    return obj

def before_send(event, hint):
    req = event.get("request", {})
    if "data" in req:
        try:
            event["request"]["data"] = scrub(req["data"])
        except Exception:
            event["request"]["data"] = "[redacted]"
    if "headers" in req:
        try:
            headers = {}
            for k, v in req["headers"].items():
                if not k:
                    continue
                kl = k.lower()
                if kl in SENSITIVE_KEYS or "authorization" in kl:
                    headers[k] = "[redacted]"
                else:
                    headers[k] = v
            event["request"]["headers"] = headers
        except Exception:
            event["request"]["headers"] = {}
    return event

def init_sentry(dsn: str | None = None, environment: str | None = None):
    """
    Inicializa o Sentry se existir um DSN.
    Chame init_sentry() em settings.py.
    """
    dsn = dsn or os.getenv("SENTRY_DSN")
    if not dsn:
        # Sem DSN, não inicializa (útil para dev local sem configurar)
        return

    sentry_sdk.init(
        dsn=dsn,
        integrations=[DjangoIntegration(), sentry_logging],
        environment=environment or os.getenv("SENTRY_ENV", "development"),
        traces_sample_rate=float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.0")),
        send_default_pii=False,
        before_send=before_send,
    )