import logging
import sentry_sdk
from ipware import get_client_ip

logger = logging.getLogger(__name__)

def log_sentry(request, func=None, view: str = "", is_project_view=False, project_id=None):
    """Registra logs e breadcrumbs no Sentry quando uma view é limitada (rate limit)."""

    try:
        ip, is_routable = get_client_ip(request)
    except Exception:
        ip, is_routable = (None, False)

    client_key = func(request) if callable(func) else None
    context = f"project={project_id}" if is_project_view else view

    extra_data = {
        "client": client_key,
        "ip": ip,
        "is_routable": is_routable,
        "path": getattr(request, "path", None),
    }

    logger.info(f"Rate limit excedido em {context}", extra=extra_data)

    try:
        sentry_sdk.add_breadcrumb(
            category="ratelimit",
            message=f"Rate limit excedido em: {context}",
            level="warning",
            data={
                **extra_data,
                "user_id": getattr(getattr(request, "user", None), "pk", None),
            },
        )
    except Exception as e:
        logger.exception("Erro ao adicionar breadcrumb no Sentry: %s", e)
