from django.contrib import admin
from .models import *

admin.site.register(User)
admin.site.register(Feedback)
admin.site.register(Notification)
admin.site.register(Bug)
admin.site.register(Comment)
admin.site.register(BlogPost)

@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ['name', 'technology_img']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    filter_horizontal = ('technologies',)  # caixa de seleção com múltiplos
    list_display = ['name', 'created_add']


