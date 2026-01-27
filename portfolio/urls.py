from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from dotenv import load_dotenv
from django.views.static import serve
from core.sitemaps import StaticViewSiteMap, ProjectPTSitemap, ProjectENSitemap
from django.contrib.sitemaps.views import sitemap
import os

load_dotenv()

sitemaps = {
    "static": StaticViewSiteMap,
    "projects_pt": ProjectPTSitemap,
    "projects_en": ProjectENSitemap,
}

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls', namespace='core')),
    path('accounts/', include('allauth.urls')),
    path('i18n/', include('django.conf.urls.i18n')),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
]

handler404 = 'core.views.custom_404'
handler403 = 'core.views.custom_403'
handler400 = 'core.views.custom_400'
handler500 = 'core.views.custom_500'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
    
serve_media = os.getenv("SERVE_MEDIA", "0").lower() in ("1", "true", "True")
if serve_media:
    urlpatterns += [
        path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    ]

    