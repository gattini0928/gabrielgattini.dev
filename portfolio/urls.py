from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls import handler404
from django.http import HttpResponseNotFound
from django.shortcuts import render
import os
from dotenv import load_dotenv
from django.views.static import serve
from django.urls import re_path

load_dotenv()

def custom_404_test(request):
    return render(request, "404.html", status=404)

def custom_403_test(request):
    return render(request, "403.html", status=403)

def custom_400_test(request):
    return render(request, "400.html", status=400)

def custom_500_test(request):
    return render(request, "500.html", status=500)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls', namespace='core')),
    path('accounts/', include('allauth.urls')),
    path('i18n/', include('django.conf.urls.i18n')),
    path("test-404/", custom_404_test),
    path("test-403/", custom_403_test),
    path("test-400/", custom_400_test),
    path("test-500/", custom_500_test),
]

# if settings.DEBUG:
#     urlpatterns += static(settings.MEDIA_URL,
#                           document_root=settings.MEDIA_ROOT)
    
# serve_media = os.getenv("SERVE_MEDIA", "0") in ("1", "true", "True")
# if serve_media:
#     urlpatterns += static(settings.MEDIA_URL,
#                           document_root=settings.MEDIA_ROOT)
    
serve_media = os.getenv("SERVE_MEDIA", "0").lower() in ("1", "true", "True")
if serve_media:
    urlpatterns += [
        path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

    