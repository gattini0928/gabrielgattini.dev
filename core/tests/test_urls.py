from django.test import TestCase, override_settings
from django.urls import reverse
from core.urls import *
from core.models import Project, Feedback, Comment
from django.contrib.auth import get_user_model
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator

User = get_user_model()

class CoreURLsTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="gabriel23",
            email="gabriel23@gmail.com", password="Teste#$#1*")
        
    def test_core_home_url_is_correct(self):
        homepage_url = reverse("core:homepage")
        self.assertEqual(homepage_url,"/")

    def test_core_profile_url_is_correct(self):
        profile_url = reverse("core:profile")
        self.assertEqual(profile_url, "/profile/")
    
    def test_core_login_url_is_correct(self):
        login_url = reverse("core:login")
        self.assertEqual(login_url, "/login/")

    def test_core_signup_url_is_correct(self):
        signup_url = reverse("core:signup")
        self.assertEqual(signup_url, "/signup/")

    def test_core_bug_url_is_correct(self):
        bug_url = reverse("core:bug")
        self.assertEqual(bug_url, "/bug/")

    def test_core_comment_url_is_correct(self):
        comment_url = reverse("core:comment")
        self.assertEqual(comment_url, "/comment/")

    def test_core_password_reseted_url_is_correct(self):
        password_reseted = reverse("core:password_reseted")
        self.assertEqual(password_reseted, "/password-reseted/")

    def test_core_forgot_password_url_is_correct(self):
        forgot_pass_url = reverse("core:forgot_password")
        self.assertEqual(forgot_pass_url, "/forgot-password/")

    def test_core_logout_url_is_correct(self):
        logout_url = reverse("core:logout")
        self.assertEqual(logout_url, "/logout/")

    def test_update_profile_pic_url_is_correct(self):
        upt_url = reverse("core:update_profile_picture")
        self.assertEqual(upt_url, "/update-profile-picture/")
    
    def test_mark_notf_as_seen_url_is_correct(self):
        url = reverse("core:mark_notifications_as_seen")
        self.assertEqual(url, "/notifications/mark_seen/")

    def test_keep_alive_url_is_correct(self):
        ka_url = reverse("core:keepalive")
        self.assertEqual(ka_url, "/keepalive/")

    def test_social_redirect_url_is_correct(self):
        social_url = reverse("core:social_redirect")
        self.assertEqual(social_url, "/social-redirect/")

    def test_project_url_is_correct(self):
        project = Project.objects.create(id=25, slug_pt="project-25")
        project_url = reverse("core:project", kwargs={"project_id":project.id,
                                              "slug":project.slug_pt})
        self.assertEqual(project_url, "/project/25/project-25/")
    
    def test_social_start_url_is_correct(self):
        url = reverse("core:social_start", kwargs={"provider":"google"})
        self.assertEqual(url, "/social/start/google/")

    def test_social_start_view_redirects(self):
        response = self.client.get(
            reverse("core:social_start", kwargs={"provider":"google"})
        )
        self.assertIn(response.status_code, [200,302])

    def test_update_feedback_url(self):
        project = Project.objects.create(id=25, slug_pt="project-25")
        feedback = Feedback.objects.create(
            id=44,
            content="test",
            project=project
        )

        feedback_url = reverse("core:update_feedback", kwargs={
            "feedback_id":feedback.id,
        })

        self.assertEqual(feedback_url, "/update-feedback/44")

    def test_delete_feedback_url(self):
        project = Project.objects.create(id=25, slug_pt="project-25")
        feedback = Feedback.objects.create(
            id=44,
            content="test",
            project=project
        )

        feedback_url = reverse("core:delete_feedback", kwargs={
            "feedback_id":feedback.id,
        })
        self.assertEqual(feedback_url, "/delete-feedback/44")

    def test_update_comment_url(self):
        comment = Comment.objects.create(
            id=44,
            content="test",
        )

        comment_url = reverse("core:update_comment", kwargs={
            "comment_id":comment.id,
        })

        self.assertEqual(comment_url, "/update-comment/44")

    def test_delete_comment_url(self):
        comment = Comment.objects.create(
            id=44,
            content="test",
        )

        comment_url = reverse("core:delete_comment", kwargs={
            "comment_id":comment.id,
        })

        self.assertEqual(comment_url, "/delete-comment/44")
        
    def test_reset_password_url(self):
        uidb64 = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)

        r_url = reverse("core:reset_password", kwargs={
            "uidb64":uidb64,
            "token":token
        })
        self.assertEqual(r_url, f"/reset-password/{uidb64}/{token}")

        response = self.client.get(r_url)
        self.assertIn(response.status_code, (200,302))

class ErrorPagesTest(TestCase):
    @override_settings(DEBUG=False)
    def test_500_error_page(self):
        response = self.client.get("/test-500/")
        
        self.assertEqual(response.status_code, 500)
        self.assertTemplateUsed(response, "500.html")
        self.assertContains(response, "Algo deu errado", status_code=500)

    @override_settings(DEBUG=False)
    def test_404_error_page(self):
        response = self.client.get("/test-404/")
        
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
        self.assertContains(response, "Página não encontrada", status_code=404)

    @override_settings(DEBUG=False)
    def test_400_error_page(self):
        response = self.client.get("/test-400/")
        
        self.assertEqual(response.status_code, 400)
        self.assertTemplateUsed(response, "400.html")
        self.assertContains(response, "Solicitação inválida", status_code=400)
    
    @override_settings(DEBUG=False)
    def test_403_error_page(self):
        response = self.client.get("/test-403/")
        
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, "403.html")
        self.assertContains(response, "Acesso negado", status_code=403)


