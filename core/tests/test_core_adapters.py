from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialAccount, SocialLogin
from allauth.account.models import EmailAddress
from core.adapters import SocialAccountAdapter
from django.urls import reverse
from core.urls import *

User = get_user_model()
