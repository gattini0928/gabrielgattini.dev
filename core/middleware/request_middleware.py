# core/request_id.py
import uuid
import logging
import contextvars

# contextvar é seguro para async e threads — guarda o request_id do request atual
_request_id_ctx_var: contextvars.ContextVar[str | None] = contextvars.ContextVar("request_id", default=None)

class RequestIDFilter(logging.Filter):
    """Adiciona request_id ao record (para o formatter usar)."""
    def filter(self, record):
        record.request_id = _request_id_ctx_var.get() or "-"
        return True


class RequestIDMiddleware:
    """
    Middleware que popula o request_id (vindo do header X-Request-ID ou gerado)
    e adiciona no header de resposta. Também seta o contextvar para que o
    RequestIDFilter consiga adicioná-lo aos logs automaticamente.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # tenta reaproveitar um X-Request-ID existente do cliente
        incoming = request.headers.get("X-Request-ID") if hasattr(request, "headers") else request.META.get("HTTP_X_REQUEST_ID")
        request_id = incoming or str(uuid.uuid4())

        token = _request_id_ctx_var.set(request_id)
        # anexa ao request para uso eventual nas views
        request.request_id = request_id
        try:
            import sentry_sdk  # importa só dentro do request para ser seguro
            sentry_sdk.set_tag("request_id", request_id)
        except Exception:
            # se Sentry não estiver configurado, apenas ignore
            sentry_sdk = None

        try:
            response = self.get_response(request)
            # get_response pode retornar um coroutine se view for async;
            # nesse caso, tratamos abaixo — mas a maioria dos projetos é sync.
            if hasattr(response, "__await__"):
                async def _async_wrap():
                    resp = await response
                    resp["X-Request-ID"] = request_id
                    return resp
                return _async_wrap()
            else:
                response["X-Request-ID"] = request_id
                return response
        finally:
            # limpa contextvar
            _request_id_ctx_var.reset(token)
            try:
                if 'sentry_sdk' in locals() and sentry_sdk is not None:
                    sentry_sdk.set_tag("request_id", None)
            except Exception:
                pass