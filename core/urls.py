from django.urls import path
from .views import *
from django.conf.urls.i18n import set_language
from django.contrib.sitemaps.views import sitemap
# from .sitemaps import StaticViewSiteMap
from django.views.generic.base import TemplateView

# sitemaps = {"static": StaticViewSiteMap}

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
    path('logout/', logout, name='logout'),
    path('i18n/setlang/', set_language, name='set_language'),
    path('robots.txt', TemplateView.as_view(template_name='robots.txt', content_type="text/plain")),
    path('test-invalid-token/', lambda request: render(request, 'core/forms/invalid_token.html'), name='test_invalid_token'),
    path("debug-ip/", debug_ip)
]

# Teste para erros

def trigger_error_sentry(request):
    division_by_zero = 1 / 0
urlpatterns += [
    path('sentry-debug/', trigger_error_sentry),
]


# urlpatterns += [
#     path('test-404/', trigger_404),
#     path('test-403/', trigger_403),
#     path('test-400/', trigger_400),
#     path('test-500/', trigger_500),
# path('test-invalid-token/', lambda request: render(request, 'core/forms/invalid_token.html'), name='test_invalid_token'),
#     path('test-error-500/', test_error_500, name='test_error_500'),
# ]

