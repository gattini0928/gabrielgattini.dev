# core/utils/cache_decorators.py  (versão segura)
from functools import wraps
from django.core.cache import cache
from django.conf import settings

def _has_messages_in_session(request):
    try:
        return bool(request.session and request.session.get("_messages"))
    except Exception:
        return False

def _should_skip_cache(request):
    # Não cachear se:
    # - usuário autenticado
    # - houver mensagens pendentes (flash)
    # - houver query params (p.ex. ?utm=, ?page=) — ajuste conforme necessário
    # - método diferente de GET
    if request.method != "GET":
        return True
    if request.user.is_authenticated:
        return True
    if _has_messages_in_session(request):
        return True
    if request.GET:
        return True
    return False

def cache_project_page_safe(timeout=None):
    if timeout is None:
        timeout = getattr(settings, "PROJECT_PAGE_CACHE_TIMEOUT", 60 * 60)

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            project_id = kwargs.get("project_id") or kwargs.get("pk")
            lang = getattr(request, "LANGUAGE_CODE", "default")
            cache_key = f"project_page:v2:{project_id}:{lang}"

            if not _should_skip_cache(request):
                cached = cache.get(cache_key)
                if cached is not None:
                    return cached

            response = view_func(request, *args, **kwargs)

            if not _should_skip_cache(request):
                try:
                    if hasattr(response, "render") and not getattr(response, "_is_rendered", False):
                        response.render()
                except Exception:
                    return response
                if getattr(response, "status_code", None) == 200 and "text/html" in response.get("Content-Type", ""):
                    cache.set(cache_key, response, timeout)

            # Se vier um POST (via outro fluxo) que redireciona para essa página, invalide
            if request.method == "POST" and getattr(response, "status_code", None) in (301, 302):
                cache.delete(cache_key)

            return response
        return _wrapped
    return decorator