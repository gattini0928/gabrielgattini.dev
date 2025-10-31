# core/signals.py
import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from django.contrib.auth import get_user_model
User = get_user_model()

logger = logging.getLogger(__name__)

# tentamos importar funções de máscara se existirem; fallback simples se não
try:
    from utils.emails.email_mask import mask_username, mask_email
except Exception:
    def mask_username(u: str | None) -> str:
        if not u:
            return ""
        u = str(u)
        return u[:3] + "..." if len(u) > 3 else u

    def mask_email(e: str | None) -> str:
        if not e:
            return ""
        e = str(e)
        parts = e.split("@")
        if len(parts) != 2:
            return e[:3] + "..."
        local, dom = parts
        local_mask = (local[:2] + "...") if len(local) > 2 else local
        return f"{local_mask}@{dom}"

# dispatch_uid evita registro duplicado acidental
@receiver(post_save, sender=User, dispatch_uid="user_created_audit_v1")
def user_post_save_audit(sender, instance, created, **kwargs):
    """Log leve quando um User é criado (apenas created=True)."""
    if not created:
        return

    def _log():
        try:
            logger.info(
                "User criado",
                extra={
                    "user_id": getattr(instance, "pk", None),
                    "username_masked": mask_username(getattr(instance, "username", None)),
                    "email_masked": mask_email(getattr(instance, "email", None)),
                },
            )
            # Breadcrumb leve para Sentry (se estiver integrado)
            try:
                import sentry_sdk
                sentry_sdk.add_breadcrumb(
                    category="user",
                    message="user_created",
                    level="info",
                    data={
                        "user_id": getattr(instance, "pk", None),
                        "username_masked": mask_username(getattr(instance, "username", None)),
                    },
                )
            except Exception:
                # não deixe falha no Sentry quebrar o fluxo
                logger.debug("sentry not available or breadcrumb failed for user_created")
        except Exception:
            logger.exception("Erro ao registrar log de criação de usuário")

    # garante que o log só aconteça após o commit do banco
    transaction.on_commit(_log)