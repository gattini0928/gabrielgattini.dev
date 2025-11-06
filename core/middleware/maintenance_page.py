# from django.conf import settings
# from django.shortcuts import render

# class MaintenanceModeMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         if getattr(settings, "MAINTENANCE_MODE", False):
#             # Permitir rotas do admin e arquivos estáticos/media
#             if (request.path.startswith("/admin/") or 
#                 request.path.startswith(getattr(settings, 'STATIC_URL', '/static/')) or 
#                 request.path.startswith(getattr(settings, 'MEDIA_URL', '/media/'))):
#                 return self.get_response(request)
            
#             # Permitir staff/superuser
#             if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
#                 return self.get_response(request)
            
#             return render(request, "core/pages/maintenance.html", status=503)
        
#         return self.get_response(request)

from django.conf import settings
from django.shortcuts import render

class MaintenanceModeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, "MAINTENANCE_MODE", False):
            # DEBUG: Vamos ver o que está acontecendo
            print("=" * 50)
            print(f"PATH: {request.path}")
            print(f"USER: {request.user}")
            print(f"IS_AUTHENTICATED: {request.user.is_authenticated}")
            print(f"IS_STAFF: {getattr(request.user, 'is_staff', False)}")
            print(f"IS_SUPERUSER: {getattr(request.user, 'is_superuser', False)}")
            print("=" * 50)
            
            # Permitir rotas do admin e arquivos estáticos/media
            if (request.path.startswith("/admin/") or 
                request.path.startswith(getattr(settings, 'STATIC_URL', '/static/')) or 
                request.path.startswith(getattr(settings, 'MEDIA_URL', '/media/'))):
                print("✅ LIBERADO POR PATH")
                return self.get_response(request)
            
            # Permitir staff/superuser
            if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
                print("✅ LIBERADO POR USER")
                return self.get_response(request)
            
            print("❌ BLOQUEADO - MAINTENANCE MODE")
            return render(request, "core/pages/maintenance.html", status=503)
        
        return self.get_response(request)
