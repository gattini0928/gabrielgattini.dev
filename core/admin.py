from django.contrib import admin
from .models import *
from django.contrib.auth import get_user_model
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

admin.site.register(User)
admin.site.register(Feedback)
admin.site.register(UserNotification)
admin.site.register(Bug)
admin.site.register(Comment)

@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ['name', 'technology_img']

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    filter_horizontal = ('technologies',)
    list_display = ['name_pt', 'created_at']

def notify_all_users(title, description, link=None):
    """
    Cria uma Notification (com os campos pt/en) e cria UserNotification
    para todos os usuários.
    """
    # cria a notificação (usa os campos reais do model)
    notification = Notification.objects.create(
        title_pt=title,
        title_en=title,
        description_pt=description,
        description_en=description,
        link=link
    )
    # cria UserNotification para todos (use bulk_create se muitos usuários)
    user_notifications = [
        UserNotification(user=user, notification=notification)
        for user in User.objects.all()
    ]
    UserNotification.objects.bulk_create(user_notifications)

@admin.register(Notification)
class NotificationsAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        is_new = obj.pk is None 
        super().save_model(request, obj, form, change)
        notif = obj
        recipients_qs = User.objects.filter(is_active=True)
        recipients_count = recipients_qs.count()

        logger.info(
            "Enfileirado envio de notification",
            extra={"notification_id": notif.pk, 
                   "recipients_count": recipients_count}
                    )
        if is_new:
            notify_all_users(obj.title_translated, obj.description_translated, obj.link)
