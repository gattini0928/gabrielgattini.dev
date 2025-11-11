from django.test import TestCase, Client
from core.models import User
from django.urls import reverse

class HomepageViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="gabriel@gmail.com",
            password="Password123$"
        )

    def test_homepage_anon_user_render(self):
        response = self.client.get(reverse("core:homepage"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/pages/homepage.html")
        self.assertContains(response, "Criar Conta")
    
    def test_homepage_user_authentited_render(self):
        self.client.login(username="gabriel123", password="Password123$")
        response = self.client.get(reverse("core:homepage"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/pages/homepage.html")
        self.assertContains(response, "Sair")
        self.assertNotContains(response, "Criar Conta")

class LoginViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        User.objects.all().delete()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="gabriel@gmail.com",
            password="Password123$"
        )

    def test_login_template_render(self):
        response = self.client.get(reverse("core:login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/pages/login.html")

    def test_session_from_auth_is_set(self):
        response = self.client.post(reverse('core:login'), data={
            'username': 'gabriel123',
            'password': 'Password123$'
        })
        
        self.assertTrue(self.client.session.get('from_auth'))

    def test_login_success(self):
        """Testa login bem-sucedido"""
        response = self.client.post(reverse('core:login'), data={
            'username': 'gabriel123',
            'password': 'Password123$'
        }, follow=True)
        
        redirect_url, status_code = response.redirect_chain[0]
        self.assertIn('next_page', redirect_url)
        self.assertEqual(status_code, 302)
        
        self.assertIn('next_page', response.context)
        self.assertEqual(response.context['next_page'], reverse('core:homepage'))

        messages_list = list(response.context['messages'])
        self.assertEqual(len(messages_list), 1)
        self.assertIn('logado com sucesso', str(messages_list[0]))

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse('core:login'), data={
            'username': 'gabriel123',
            'password': 'SenhaErrada!'
        })
            
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/pages/login.html')
            
        self.assertFalse(response.wsgi_request.user.is_authenticated)
        self.assertFalse(response.context["login_form"].is_valid())

    def test_login_remember_me_sets_session_expiry(self):
        client = Client()
        response = client.post(reverse('core:login'), data={
            'username': 'gabriel123',
            'password': 'Password123$',
            'remember_me': True
        })
            
        self.assertEqual(self.client.session.get_expiry_age(), 1209600)

    def test_login_without_remember_me_session_expires_on_close(self):
        client = Client()
        response = client.post(reverse('core:login'), data={
            'username': 'gabriel123',
            'password': 'Password123$',
        })
            
        self.assertEqual(self.client.session.get_expiry_age(), 0)

    def test_anonymous_required_blocks_authenticated_user(self):
            """Testa que usuário logado não pode acessar login"""
            self.client.login(username='gabriel123', password='Password123$')
            response = self.client.get(reverse('core:login'))
            
            self.assertRedirects(response, reverse('core:homepage'))
            
            messages_list = list(response.wsgi_request._messages)
            self.assertEqual(len(messages_list), 1)
            self.assertIn('já está logado', str(messages_list[0])) 

