from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site
from django.test import TestCase
from unittest.mock import patch, Mock
from django.urls import reverse
from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialAccount

User = get_user_model()

class SocialAuthTest(TestCase):
    def setUp(self):
        SocialApp.objects.all().delete()
        site, _ = Site.objects.get_or_create(
            id=1,
            defaults={'domain': 'testserver', 'name': 'testserver'}
        )
        social_app = SocialApp.objects.create(
            provider='google',
            name='Google',
            client_id='fake_client_id',
            secret='fake_secret'
        )
        social_app.sites.clear()
        social_app.sites.add(site)

    def test_social_start_redirects_to_google(self):
        """Testa se social_start redireciona pro Google"""
        response = self.client.get(
            reverse('core:social_start', kwargs={'provider': 'google'}),
            {'origin': 'login', 'next_page': '/'}
        )
        
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/google/login/', response.url)

    def test_social_redirect_with_created_flag(self):
        """Testa social_redirect quando usuário foi criado"""
        session = self.client.session
        session['social_created'] = True
        session['social_origin'] = 'signup'
        session['social_next'] = reverse("core:homepage")
        session.save()
        
        response = self.client.get(reverse('core:social_redirect'))
        
        self.assertEqual(response.status_code, 302)
        self.assertIn('next_page', response.url)
        self.assertIn('/signup', response.url)

    def test_social_redirect_without_created_flag(self):
        """Testa social_redirect quando usuário já existia"""
        session = self.client.session
        session['social_created'] = False
        session['social_origin'] = 'login'
        session['social_next'] = reverse("core:homepage")
        session.save()
        
        response = self.client.get(reverse('core:social_redirect'))
        
        self.assertEqual(response.status_code, 302)
        self.assertIn('next_page', response.url)
        self.assertIn('/login', response.url)

    def test_social_account_adapter_connects_existing_user(self):
        """Testa se adapter conecta social a usuário existente"""
        # Cria usuário com email
        user = User.objects.create_user(
            username='teste',
            email='teste@gmail.com',
            password='senha123'
        )
        
        # Verifica que não tem SocialAccount
        self.assertEqual(SocialAccount.objects.filter(user=user).count(), 0)
        