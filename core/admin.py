from django.contrib import admin
from .models import *

admin.site.register(User)
admin.site.register(Feedback)
admin.site.register(UserNotification)
admin.site.register(Bug)
admin.site.register(Comment)
admin.site.register(BlogPost)

@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ['name', 'technology_img']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    filter_horizontal = ('technologies',)
    list_display = ['name_pt', 'created_at']

def notify_all_users(title, description, link=None):
    notification = Notification.objects.create(
        title=title,
        description=description,
        link=link
    )
    for user in User.objects.all():
        UserNotification.objects.create(user=user, notification=notification)

@admin.register(Notification)
class NotificationsAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        is_new = obj.pk is None 
        super().save_model(request, obj, form, change)
        if is_new:
            notify_all_users(obj.title, obj.description, obj.link)
