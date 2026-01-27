from django.core.cache import cache
import logging
import sentry_sdk
from django.contrib import messages
from django.utils.translation import gettext as _

logger = logging.getLogger(__name__)

def _incr_cache_key(key, window):
    """
    Incrementa um contador no cache com chave `key` e janela `window` (segundos).

    - Se a chave não existir, cria com valor 1.
    - Se já existir, incrementa (usando `cache.incr` quando disponível,
      com fallback manual).
    - Retorna o valor atual do contador.
    """
    added = cache.add(key, 1, timeout=window)
    if not added:
        try:
            return cache.incr(key)
        except Exception:
            val = cache.get(key, 0) + 1
            cache.set(key, val, timeout=window)
            return val
    return 1

def check_rate_limit_user(request, user, action, limit, window_seconds, err_message=None):
    """
    Rate limit por usuário + ação.

    - `action`: string que identifica o tipo de ação (ex.: "email", "username", "avatar", "password_attempt").
    - Usa o cache para contar quantas vezes o usuário executou essa ação
      na janela `window_seconds`.
    - Se o contador ultrapassar `limit`, registra log + breadcrumb no Sentry,
      envia `messages.error` e retorna False.
    - Se estiver dentro do limite, retorna True.
    """
    rl_key = f"rl:profile:user:{user.pk}:{action}"
    count = _incr_cache_key(rl_key, window_seconds)
    if count > limit:
        msg = err_message or _("Você tentou isso muitas vezes. Tente novamente mais tarde")
        logger.info("Rate limit profile block", extra={"user": user.pk, "action": action, "key": rl_key, "count": count})
        sentry_sdk.add_breadcrumb(
            category="profile",
            message=f"Rate limit profile: {action} for user {user.pk}",
            level='info',
            data={"user": user.pk, "action": action, "key": rl_key, "count": count}
            )
        messages.error(request, msg)
        return False
    return True