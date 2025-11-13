from django.conf import settings
from django.shortcuts import render

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "MAINTENANCE_MODE", False):
            if (request.path.startswith("/admin/") or 
                request.path.startswith(getattr(settings, 'STATIC_URL', '/static/')) or 
                request.path.startswith(getattr(settings, 'MEDIA_URL', '/media/'))):
                print("✅ LIBERADO POR PATH")
                return self.get_response(request)
            
            # Permitir staff/superuser
            if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
                return self.get_response(request)
            return render(request, "core/pages/maintenance.html", status=503)
        
        return self.get_response(request)
