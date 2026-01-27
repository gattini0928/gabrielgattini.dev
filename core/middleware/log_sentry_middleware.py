import logging
import sentry_sdk
from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404
from ipware import get_client_ip

logger = logging.getLogger(__name__)

def _get_ip_for_log(request):
    if not request:
        return "-"
    try:
        ip, _ = get_client_ip(request)
        return ip or request.META.get("REMOTE_ADDR") or "-"
    except Exception:
        return request.META.get("REMOTE_ADDR") or "-"

class ExceptionLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            return self.get_response(request)
        except (Http404, PermissionDenied, SuspiciousOperation):
            # Exceções esperadas — deixar o Django tratar (não gerar evento)
            raise
        except Exception as exc:
            # Se algum código já marcou que enviou pro Sentry, não recapture
            if getattr(request, "_sentry_handled", False):
                raise

            request_id = getattr(request, "request_id", "-")
            ip = _get_ip_for_log(request)
            user_id = getattr(getattr(request, "user", None), "pk", None)
            path = getattr(request, "path", None)

            # Tags úteis no Sentry
            try:
                sentry_sdk.set_tag("request_id", request_id)
                sentry_sdk.set_tag("ip", ip)
                if user_id:
                    sentry_sdk.set_tag("user_id", str(user_id))
            except Exception:
                pass

            logger.exception(
                "Unhandled exception in request",
                extra={"request_id": request_id, "user_id": user_id, "ip": ip, "path": path},
            )

            # Envia evento pro Sentry
            try:
                sentry_sdk.capture_exception(exc)
            except Exception:
                logger.exception("Falha ao enviar exceção para Sentry")

            raise