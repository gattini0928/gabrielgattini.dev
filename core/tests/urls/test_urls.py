from django.test import TestCase
from django.urls import reverse
from core.urls import *

class CoreURLsTests(TestCase):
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
        self.assertEqual(forgot_pass_url, "/forgot-passowrd/")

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