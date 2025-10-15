# from django.conf import settings
# from django.shortcuts import render

# class MaintenanceModeMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         if getattr(settings, "MAINTENANCE_MODE", False):
#             # permitir staff/superuser (opcional)
#             user = getattr(request, "user", None)
#             if user and (user.is_staff or user.is_superuser):
#                 return self.get_response(request)
#             # permitir admin e estáticos/media
#             if request.path.startswith("/admin/") or request.path.startswith(getattr(settings, 'STATIC_URL', '')) or request.path.startswith(getattr(settings, 'MEDIA_URL', '') or ""):
#                 return self.get_response(request)
#             return render(request, "core/pages/maintenance.html", status=503)
#         return self.get_response(request)

import logging
from django.conf import settings
from django.shortcuts import render
from django.template.loader import render_to_string, get_template
from django.template import TemplateDoesNotExist
from django.http import HttpResponse

logger = logging.getLogger(__name__)

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        logger.info("MaintenanceMiddleware: MAINT=%s path=%s user=%s", getattr(settings, "MAINTENANCE_MODE", False), request.path, getattr(request, "user", None))

        if not getattr(settings, "MAINTENANCE_MODE", False):
            logger.debug("MaintenanceMiddleware: not enabled, passing through")
            return self.get_response(request)

        admin_prefix = getattr(settings, "ADMIN_URL", "/admin/")
        static_prefix = getattr(settings, "STATIC_URL", "/static/")
        media_prefix = getattr(settings, "MEDIA_URL", "/media/")

        path = request.path or ""

        if (path.startswith(admin_prefix) or
            path.startswith(static_prefix) or
            path.startswith(media_prefix) or
            path.startswith("/favicon.ico") or
            path.startswith("/robots.txt")):
            logger.info("MaintenanceMiddleware: allowed prefix, passing through: %s", path)
            return self.get_response(request)

        user = getattr(request, "user", None)
        if user and (getattr(user, "is_staff", False) or getattr(user, "is_superuser", False)):
            logger.info("MaintenanceMiddleware: user is staff/superuser, passing through: %s", user)
            return self.get_response(request)

        # Tenta renderizar usando render(request, ...) — executa context processors
        try:
            logger.info("MaintenanceMiddleware: rendering template with request (context processors active)")
            resp = render(request, "core/pages/maintenance.html", status=503)
            logger.info("MaintenanceMiddleware: rendered with render(), status=%s", resp.status_code)
            return resp
        except Exception as e:
            logger.exception("MaintenanceMiddleware: render(request, ...) failed: %s", e)

        # Fallback: render_to_string (sem context processors)
        try:
            logger.info("MaintenanceMiddleware: rendering template without request (fallback)")
            content = render_to_string("core/pages/maintenance.html", {})
            return HttpResponse(content, status=503)
        except TemplateDoesNotExist:
            logger.exception("MaintenanceMiddleware: maintenance template not found: core/pages/maintenance.html")
            # Retorna HTML mínimo para garantir que o cliente veja a página
            minimal = "<html><head><title>Manutenção</title></head><body><h1>Site em manutenção</h1><p>Voltamos logo.</p></body></html>"
            return HttpResponse(minimal, status=503)
        except Exception:
            logger.exception("MaintenanceMiddleware: unknown error when rendering fallback")
            minimal = "<html><head><title>Manutenção</title></head><body><h1>Site em manutenção</h1></body></html>"
            return HttpResponse(minimal, status=503)