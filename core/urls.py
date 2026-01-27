from django.urls import path
from .views import *
from django.conf.urls.i18n import set_language
from django.views.generic.base import TemplateView

app_name = 'core'

urlpatterns = [
    path('', homepage, name='homepage'),
    path("notifications/mark_seen/", mark_notifications_as_seen, name="mark_notifications_as_seen"),
    path('keepalive/', keepalive, name='keepalive'),
    path('project/<int:project_id>/<slug:slug>/', project, name='project'),
    path('profile/', profile, name='profile'),
    path('social/start/<str:provider>/', social_start, name='social_start'),
    path('social-redirect/', social_redirect, name='social_redirect'),
    path('update-feedback/<int:feedback_id>', update_feedback, name='update_feedback'),
    path('delete-feedback/<int:feedback_id>', delete_feedback, name='delete_feedback'),
    path('update-comment/<int:comment_id>', update_comment, name='update_comment'),
    path('delete-comment/<int:comment_id>', delete_comment, name='delete_comment'),
    path('comment/', comment, name='comment'),
    path('bug/', bug, name='bug'),
    path('login/', login, name="login"),
    path('signup/', signup, name="signup"),
    path('update-profile-picture/', update_profile_picture, name='update_profile_picture'),
    path('reset-password/<uidb64>/<token>', reset_password, name='reset_password'),
    path('password-reseted/', password_reseted, name='password_reseted'),
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('test-email/', test_email, name='test_email'),
    path('logout/', logout, name='logout'),
    path('i18n/setlang/', set_language, name='set_language'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type="text/plain")),
    # path("debug-ip/", debug_ip)
]

def trigger_error_sentry(request):
    division_by_zero = 1 / 0

urlpatterns += [
    path('sentry-debug/', trigger_error_sentry),
]


