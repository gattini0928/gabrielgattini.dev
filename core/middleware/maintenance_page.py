from django.conf import settings
from django.shortcuts import render

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Se DEBUG, não ativar modo manutenção (útil para debug)
        # if getattr(settings, "DEBUG", False):
        #     return self.get_response(request)

        if getattr(settings, "MAINTENANCE_MODE", False):
            # permitir staff/superuser (opcional)
            user = getattr(request, "user", None)
            if user and (user.is_staff or user.is_superuser):
                return self.get_response(request)
            # permitir admin e estáticos/media
            if request.path.startswith("/admin/") or request.path.startswith(getattr(settings, 'STATIC_URL', '')) or request.path.startswith(getattr(settings, 'MEDIA_URL', '') or ""):
                return self.get_response(request)
            return render(request, "core/pages/maintenance.html", status=503)
        return self.get_response(request)