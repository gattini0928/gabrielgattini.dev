from django.test import TestCase
from django.urls import reverse
from core.urls import *

class CoreURLsTests(TestCase):
    def test_core_home_url_is_correct(self):
        homepage_url = reverse("core:homepage")
        self.assertEqual(homepage_url,"/")