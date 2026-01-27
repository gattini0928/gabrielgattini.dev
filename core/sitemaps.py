from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Project

class StaticViewSiteMap(Sitemap):
    changefreq = "weekly"
    priority = 0.5

    def items(self):
        return [
            "core:homepage", 
            "core:profile",
            "core:login",
            "core:signup",
            "core:forgot_password",
        ]

    def location(self, item):
        return reverse(item)


class ProjectPTSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.8

    def items(self):
        return Project.objects.all()

    def location(self, obj):
        return obj.get_absolute_url_pt()


class ProjectENSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.8

    def items(self):
        return Project.objects.all()

    def location(self, obj):
        return obj.get_absolute_url_en()