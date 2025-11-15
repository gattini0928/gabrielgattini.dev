from django.test import TestCase, Client, override_settings, RequestFactory
from core.models import *
from core.forms import *
from django.urls import reverse
from unittest.mock import patch, MagicMock
from django.core.cache import cache
from django.contrib.sessions.models import Session
from django.utils import timezone
from datetime import timedelta
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.messages.middleware import MessageMiddleware
from core.views import *
from django.contrib.messages import get_messages
from django.contrib.auth.models import AnonymousUser
import uuid
from django.core.files.uploadedfile import SimpleUploadedFile
import os
from django.core.files.storage import FileSystemStorage
import sys
import shutil
import tempfile
from core.utils.regex_content.normalize import normalize_text_for_form

class HomepageViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="gabriel@gmail.com",
            password="Password123$",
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

    def test_login_success(self):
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


@override_settings(DATABASES={
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
})
class SignupViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        User.objects.all().delete()
        self.valid_data = {
            "username":"gabriel123",
            "email":"teste@gmail.com",
            "password":"Senha123#",
            "confirm_password":"Senha123#",
            "g-recaptcha-response":"PASSED"
        }

    def test_signup_template_render(self):
        response = self.client.get(reverse("core:signup"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/pages/signup.html")

    @patch("core.forms.ReCaptchaField.validate")
    @patch("core.views.send_email_task.delay")
    def test_signup_success(self, mock_email, mock_captcha):
        mock_captcha.return_value = True
        mock_email.return_value = None

        response = self.client.post(reverse("core:signup"), data=self.valid_data)
        self.assertTrue(User.objects.filter(username='gabriel123').exists())

        messages_list = list(response.wsgi_request._messages)
        self.assertEqual(len(messages_list), 1)
        self.assertIn('cadastrado com sucesso', str(messages_list[0]))
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        mock_email.assert_called_once()

    @patch("core.forms.ReCaptchaField.validate")
    def test_signup_invalid_credentials(self, mock_captcha):
        mock_captcha.return_value = True

        response = self.client.post(reverse("core:signup"), 
                    data={
                        "username":"abc",
                        "email":"email@email.com",
                        "password":"senha123",
                        "confirm_password":"senha1234"
                      })

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["signup_form"].errors)
        self.assertFalse(User.objects.filter(username="abc").exists())


    def test_signup_get_returns_form(self):
        response = self.client.get(reverse('core:signup'))
            
        self.assertEqual(response.status_code, 200)
        self.assertIn('signup_form', response.context)

class ForgotPasswordViewTest(TestCase):
    def setUp(self):
        User.objects.all().delete()
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste@gmail.com",
            password="Senhaforte@"
        )
        self.valid_data = {
            "email":"teste@gmail.com"
        }

    def test_forgot_password_render_template(self):
        response = self.client.get(reverse("core:forgot_password"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/forms/forgot_password.html")

    @patch("core.views.send_email_task.delay")
    def test_forgot_password_success(self, mock_email):
        mock_email.return_value = True
        response = self.client.post(reverse("core:forgot_password"),
                                    data=self.valid_data)
        self.assertTrue(User.objects.filter(email='teste@gmail.com').exists())
        self.assertRedirects(response, reverse("core:forgot_password"))
        messages_list = list(response.wsgi_request._messages)
        self.assertEqual(len(messages_list), 1)
        self.assertIn('Link para redefinição', str(messages_list[0]))
        mock_email.assert_called_once()
        call_args = mock_email.call_args[0]

        self.assertIn('Redefinição de Senha', call_args[0])
        self.assertIn('gabriel123', call_args[1]) 
        self.assertEqual(call_args[2], 'teste@gmail.com')

    def test_forgot_password_invalid_email(self):
        response = self.client.post(reverse("core:forgot_password"),
                            data={"email":"naoexisto@gmail.com"})
        
        self.assertFalse(User.objects.filter(email="naoexisto@gmail.com").exists())
        messages_list = list(response.wsgi_request._messages)
        self.assertEqual(len(messages_list), 1)
        self.assertIn('Nenhum usuário', str(messages_list[0]))
    

    @patch("core.views.send_email_async_thread")
    @patch("core.views.send_email_task.delay")
    def test_forgot_password_send_email_fallback_called(self, mock_celery, mock_fallback):
        mock_celery.side_effect = Exception("Celery indisponível")
        mock_fallback.return_value = None
        
        response = self.client.post(reverse("core:forgot_password"),
                                    data=self.valid_data)

        self.assertRedirects(response, reverse("core:forgot_password"))
        mock_celery.assert_called_once()
        
        mock_fallback.assert_called_once()
        call_args = mock_fallback.call_args[0]
        
        self.assertIn('Redefinição de Senha', call_args[0])
        self.assertIn('gabriel123', call_args[1])
        self.assertEqual(call_args[2], 'teste@gmail.com')
        
        messages_list = list(response.wsgi_request._messages)
        self.assertEqual(len(messages_list), 1)
        self.assertIn('Link para redefinição', str(messages_list[0]))


class ResetPasswordViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )
        self.uid64 = urlsafe_base64_encode(force_bytes(self.user.pk))
        self.token = default_token_generator.make_token(self.user)

    def test_reset_password_render_template(self):
        response = self.client.get(reverse("core:reset_password", kwargs={
            "uidb64":self.uid64,
            "token":self.token}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/forms/reset_password.html")

    def test_reset_password_get_valid_token(self):
        response = self.client.get(reverse("core:reset_password", kwargs={
            "uidb64": self.uid64,
            "token": self.token
        }))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/forms/reset_password.html')
        self.assertIn('form', response.context)

    def test_reset_password_get_invalid_token(self):
        response = self.client.get(reverse("core:reset_password", kwargs={
            "uidb64": self.uid64,
            "token": "token-invalido-123"
        }))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/forms/invalid_token.html')

    @patch("core.forms.ReCaptchaField.validate")
    def test_reset_password_post_success(self, mock_captcha):
        mock_captcha.return_value = True
        
        response = self.client.post(
            reverse("core:reset_password", kwargs={
                "uidb64": self.uid64,
                "token": self.token
            }),
            data={
                "password":"Senha123!", 
                "confirm_password":"Senha123!",
                "g-recaptcha-response":"PASSED"
            }
        )
        
        self.assertRedirects(response, reverse('core:password_reseted'))
        
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Senha123!"))

        messages_list = list(response.wsgi_request._messages)
        self.assertIn('Senha atualizada com sucesso', str(messages_list[0]))


    @patch("core.forms.ReCaptchaField.validate")
    def test_reset_password_post_invalid(self, mock_captcha):
        mock_captcha.return_value = True
        
        invalid_data = {
            "password": "123",
            "confirm_password": "456",
            "g-recaptcha-response": "PASSED"
        }
        
        response = self.client.post(
            reverse("core:reset_password", kwargs={
                "uidb64": self.uid64,
                "token": self.token
            }),
            data=invalid_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('form_errors', response.context)
        
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Senha123#")) 

    @patch("core.forms.ReCaptchaField.validate")
    def test_reset_password_password_block_14_days(self, mock_captcha):
        mock_captcha.return_value = True
        self.user.last_password_change = timezone.now()
        self.user.save()
        response = self.client.post(
            reverse("core:reset_password", kwargs={
                "uidb64": self.uid64,
                "token": self.token
            }),
            data={
                "password": "Senha123&",
                "confirm_password": "Senha123&",
                "g-recaptcha-response": "PASSED"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/forms/reset_password.html')

        self.user.refresh_from_db()
        self.assertFalse(self.user.check_password("Senha123&"))

        messages_list = list(response.wsgi_request._messages)
        self.assertIn('alterar a senha', str(messages_list[0]))

@override_settings(CACHES={
    'default': {
         'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
   }
},
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    "django_ratelimit.middleware.RatelimitMiddleware",
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.request_middleware.RequestIDMiddleware',
    'core.middleware.error_log.CustomErrorMiddleware',
    'core.middleware.log_sentry_middleware.ExceptionLoggingMiddleware',
    'core.middleware.maintenance_page.MaintenanceModeMiddleware',
    'django_auto_logout.middleware.auto_logout',]
    )
class ProjectViewTest(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )
        self.project = Project.objects.create(
            id=1,
            name_pt="Meu Projeto",
            slug_pt="meu-projecto-incrivel",
            thumbnail=SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg')
        )

    def test_project_view_render(self):
        response = self.client.get(reverse("core:project",kwargs={
            "project_id":1,
            "slug":"meu-projecto-incrivel"
        }))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "core/pages/project.html")

    @patch("core.views.get_client_ip")
    @patch("core.views.send_email_task.delay")
    def test_project_feedback_authenticated_user_success(self, mock_email, mock_get_ip):
        mock_email.return_value = True
        mock_get_ip.return_value = "127.0.0.1"

        factory = RequestFactory()
        url = reverse("core:project", kwargs={"project_id": self.project.id, "slug": self.project.slug_pt})
        request = factory.post(url, data={"rating": 5, "content": "Projeto incrível!"})

        request.META['HTTP_HOST'] = 'testserver'
        SessionMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()

        request.user = self.user
        MessageMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt')

        response = project(request, project_id=self.project.id, slug=self.project.slug_pt)

        self.assertEqual(response.status_code, 302)

        feedback = Feedback.objects.filter(project=self.project).first()
        self.assertIsNotNone(feedback)
        self.assertEqual(feedback.user, self.user)

        messages = list(get_messages(request))
        self.assertTrue(any('Obrigado pelo seu feedback' in str(m) for m in messages))

        mock_email.assert_called_once()

    @override_settings(SESSION_ENGINE='django.contrib.sessions.backends.db')
    @patch("core.views.get_client_ip")
    @patch("core.views.send_email_task.delay")
    def test_project_feedback_anonymous_user_success(self, mock_email, mock_get_ip):
        mock_email.return_value = True
        mock_get_ip.return_value = "127.0.0.1"
        resp = self.client.post(
            reverse("core:project", kwargs={
                "project_id": self.project.id,
                "slug": self.project.slug_pt
            }),
            data={"rating": 4, "content": "Muito bom!"},
            follow=True
        )

        self.assertEqual(resp.status_code, 200)

        feedback = Feedback.objects.filter(project=self.project).first()
        self.assertIsNotNone(feedback)
        self.assertIsNotNone(feedback.anon_uuid)

        self.assertIn('visitor_id', self.client.cookies)
        visitor_id = self.client.cookies['visitor_id'].value
        self.assertEqual(feedback.anon_uuid, visitor_id)

        messages = list(resp.context.get('messages', []))
        self.assertTrue(any('Obrigado pelo seu feedback' in str(m) for m in messages))

        resp2 = self.client.post(
            reverse("core:project", kwargs={
                "project_id": self.project.id,
                "slug": self.project.slug_pt
            }),
            data={"rating": 5, "content": "Outra tentativa!"},
            follow=True
        )

        msgs2 = list(resp2.context.get('messages', []))
        self.assertTrue(any('Você já enviou um feedback' in str(m) for m in msgs2))

        all_feedbacks = Feedback.objects.filter(project=self.project)
        self.assertEqual(all_feedbacks.count(), 1)

        mock_email.assert_not_called()

    @override_settings(SESSION_ENGINE='django.contrib.sessions.backends.db')
    @patch("core.views.get_client_ip")
    @patch("core.views.send_email_task.delay")
    def test_project_feedback_duplicate_authenticated(self, mock_email, mock_get_ip):
        mock_email.return_value = True
        mock_get_ip.return_value = "127.0.0.1"

        Feedback.objects.create(
            user=self.user,
            project=self.project,
            rating=5,
            content="Já enviei antes"
        )

        factory = RequestFactory()
        url = reverse("core:project", kwargs={"project_id": self.project.id, "slug": self.project.slug_pt})
        request = factory.post(url, data={"rating": 5, "content": "Projeto incrível!"})

        request.META['HTTP_HOST'] = 'testserver'
        SessionMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()

        request.user = self.user
        MessageMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt')
        
        response = project(request, project_id=self.project.id, slug=self.project.slug_pt)
        self.assertEqual(response.status_code, 302)

        messages_list = list(get_messages(request))
        self.assertTrue(any('Você já enviou um feedback' in str(m) for m in messages_list))

        self.assertEqual(Feedback.objects.filter(user=self.user, project=self.project).count(), 1)
        mock_email.assert_not_called()


    @override_settings(SESSION_ENGINE='django.contrib.sessions.backends.db')
    @patch("core.views.get_client_ip")
    @patch("core.views.send_email_task.delay")
    def test_project_feedback_duplicate_anonymous(self, mock_email, mock_get_ip):
        mock_email.return_value = True
        mock_get_ip.return_value = "127.0.0.1"

        visitor_id = str(uuid.uuid4())
        Feedback.objects.create(
            anon_uuid=visitor_id,
            project=self.project,
            rating=5,
            content="Já enviei antes (anônimo)"
        )

        factory = RequestFactory()
        url = reverse("core:project", kwargs={"project_id": self.project.id, "slug": self.project.slug_pt})
        request = factory.post(url, data={"rating": 4, "content": "Outra tentativa anon!"})

        request.META['HTTP_HOST'] = 'testserver'
        request.COOKIES['visitor_id'] = visitor_id

        SessionMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()

        request.user = AnonymousUser()

        MessageMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()

        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt')
        response = project(request, project_id=self.project.id, slug=self.project.slug_pt)

        assert response.status_code == 302

        messages_list = list(get_messages(request))
        assert any('Você já enviou um feedback' in str(m) for m in messages_list)

        self.assertEqual(Feedback.objects.filter(anon_uuid=visitor_id, project=self.project).count(), 1)
        mock_email.assert_not_called()

    def test_project_feedback_invalid_form(self):
        """Formulário inválido não salva feedback"""
        self.client.login(username="gabriel123", password="Senha123#")
        
        response = self.client.post(
            reverse("core:project", kwargs={
                "project_id": 1,
                "slug": "meu-projecto-incrivel"
            }),
            data={
                "rating": 0,
                "content": "" 
            }
        )
        
        self.assertFalse(Feedback.objects.filter(project=self.project).exists())
        messages_list = list(response.wsgi_request._messages)
        self.assertTrue(len(messages_list) > 0)


@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class ProfileViewTest(TestCase):
    def setUp(self):
        super().setUp()

        self.factory = RequestFactory()
        self.client = Client()
        self.user_password = "Senha123#"
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password=self.user_password
        )
        self.other_user = User.objects.create_user(
            username="existing_user",
            email="existing@example.com",
            password="OtherPass123!"
        )

    def _make_request(self, method='post', data=None, user=None):
        """
        Helper: creates a request with session, messages and LANGUAGE_CODE set.
        """
        url = reverse("core:profile")
        if method.lower() == 'post':
            request = self.factory.post(url, data=data or {})
        else:
            request = self.factory.get(url, data=data or {})

        request.META['HTTP_HOST'] = 'testserver'
        request.META['REMOTE_ADDR'] = '127.0.0.1'
        request.LANGUAGE_CODE = getattr(__import__('django.conf').conf.settings, 'LANGUAGE_CODE', 'pt')

        SessionMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda req: None).process_request(request)
        request.session.save()

        if user is not None:
            request.user = user

        return request
    def test_profile_view_render(self):
        response = self.client.get(reverse("core:profile"))
        self.assertTemplateUsed(response, "core/pages/profile.html")
        self.assertEqual(response.status_code, 200)

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_profile_view_success_with_requestfactory(self, mock_rate_limit):
        factory = RequestFactory()
        url = reverse("core:profile")

        request = factory.post(url, data={
            "form_type": "profile",
            "username": "gattini0928",
            "email": "teste@outlook.com",
        })

        request.META['HTTP_HOST'] = 'testserver'
        request.META['REMOTE_ADDR'] = '127.0.0.1'
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt')

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.user = self.user

        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        response = profile(request)
        assert response.status_code in (200, 302)

        self.user.refresh_from_db()
        assert self.user.username == "gattini0928"
        assert self.user.email == "teste@outlook.com"

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_password_change_block_within_14_days(self, mock_rate_limit):
        self.user.last_password_change = timezone.now() - timedelta(days=7)
        self.user.save()

        new_password = "StrongPass1$"
        data = {
            "form_type": "profile",
            "username": self.user.username,
            "email": self.user.email,
            "password": new_password,
        }

        request = self._make_request(data=data, user=self.user)
        response = profile(request)

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(self.user_password))

        messages = [str(m) for m in get_messages(request)]
        self.assertTrue(
            any("Você só poderá alterar a senha novamente" in m for m in messages),
            f"expected block message in {messages}"
        )

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_password_change_allowed_after_14_days(self, mock_rate_limit):
        self.user.last_password_change = timezone.now() - timedelta(days=20)
        self.user.save()

        new_password = "NewStrong1#"
        data = {
            "form_type": "profile",
            "username": self.user.username,
            "email": self.user.email,
            "password": new_password,
        }
        request = self._make_request(data=data, user=self.user)
        response = profile(request)

        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new_password))

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_username_cannot_equal_email_case_insensitive(self, mock_rate_limit):
        target_email = "same@example.com"
        self.user.email = target_email
        self.user.save()

        data = {
            "form_type": "profile",
            "username": target_email,
            "email": target_email,
        }
        request = self._make_request(data=data, user=self.user)
        response = profile(request)

        self.assertEqual(response.status_code, 200)

        form = ProfileForm(request.POST, instance=self.user, request=request)
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors, f"Expected username error, got {form.errors}")

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_username_and_email_uniqueness_validation(self, mock_rate_limit):
        
        data = {
            "form_type": "profile",
            "username": self.other_user.username,
            "email": "emailvalid@gmail.com",        
        }
        request = self._make_request(data=data, user=self.user)
        response = profile(request)

        self.assertEqual(response.status_code, 200)
        form = ProfileForm(request.POST, instance=self.user, request=request)
        self.assertFalse(form.is_valid())
        self.assertTrue(form.errors.get('username') or form.errors.get('email'),
                        f"Expected uniqueness errors, got {form.errors}")

    @patch("core.views.check_rate_limit_user", return_value=True)
    def test_weak_password_rejected(self, mock_rate_limit):
        # weak password that doesn't match complexity requirements
        weak_passwords = ["short", "alllowercase", "ALLUPPER", "NoNumber!", "NoSpecial1"]
        for pw in weak_passwords:
            data = {
                "form_type": "profile",
                "username": self.user.username,
                "email": self.user.email,
                "password": pw,
            }
            request = self._make_request(data=data, user=self.user)
            response = profile(request)

            self.assertIn(response.status_code, (302,200))
            form = ProfileForm(request.POST, instance=self.user, request=request)
            self.assertFalse(form.is_valid())
            self.assertTrue(form.errors.get('password'), f"Password '{pw}' should be rejected; got {form.errors}")
            self.user.refresh_from_db()
            self.assertTrue(self.user.check_password(self.user_password))

@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class BugViewTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste@gmail.com",
            password="Senha123#"
        )
    def test_bug_view_with_requestfactory_and_middlewares(self):
        homepage_url = reverse('core:homepage')
        bug_url = reverse('core:bug')

        # Monta request POST com HTTP_REFERER (a view usa isto para redirect)
        request = self.factory.post(bug_url, data={'content': 'testando bug'})
        request.META['HTTP_REFERER'] = homepage_url

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Força usuário autenticado
        request.user = self.user

        # Garanta que a view encontre um LANGUAGE_CODE (para activate())
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        # Mocka possíveis side-effects: Thread/Email/render
        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_task') as mock_send_task, \
             patch('core.views.render_to_string', return_value='<html>thanks</html>') as mock_render:

            # evita que a Thread real seja iniciada
            mock_thread.return_value = MagicMock(start=MagicMock())

            # garante que .delay existe como mock (se a view chamar .delay)
            mock_send_task.delay = MagicMock()

            # chama a view diretamente
            response = bug(request)

        # A view devolve redirect — geralmente 302
        self.assertIn(response.status_code, (301, 302))

        # Verifica que o Bug foi criado e atribuído ao user
        self.assertTrue(Bug.objects.filter(content__icontains='testando bug', user=self.user).exists())

        # Verifica mensagens (pegadas da request)
        msgs = list(get_messages(request))
        self.assertTrue(any('pela ajuda' in str(m) for m in msgs), f"Mensagens encontradas: {[str(m) for m in msgs]}")

        sent_via_task = getattr(mock_send_task, 'delay', None) and mock_send_task.delay.called
        self.assertTrue(sent_via_task)

    def test_anonymous_bug_saved_and_session_updated(self):
        bug_url = reverse('core:bug')
        homepage = reverse('core:homepage')

        # request POST sem user autenticado
        request = self.factory.post(bug_url, data={'content': 'bug anonimo'})
        request.META['HTTP_REFERER'] = homepage

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        # request.user como AnonymousUser (não precisa setar; RF cria um user vazio)
        # mas garantimos que não é autenticado
        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()

        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_async') as mock_send_async:
            mock_thread.return_value = MagicMock(start=MagicMock())

            response = bug(request)

        # deve redirecionar
        self.assertIn(response.status_code, (301, 302))

        # bug salvo no BD
        self.assertTrue(Bug.objects.filter(content__icontains='bug anonimo').exists())
        saved_bug = Bug.objects.get(content__icontains='bug anonimo')

        # session deve conter o id do bug recém-criado
        anon_ids = request.session.get('anon_bug_ids', [])
        self.assertIn(saved_bug.id, anon_ids)

        # mensagem de sucesso presente
        msgs = list(get_messages(request))
        self.assertTrue(any('enviado para o Gabriel' in str(m) for m in msgs))

    def test_anonymous_blocked_after_two_recent_bugs(self):
        bug_url = reverse('core:bug')
        homepage = reverse('core:homepage')

        # cria dois bugs recentes e coloca seus ids na session
        now = timezone.now()
        b1 = Bug.objects.create(content='antigo1', created_at=now - timedelta(days=1))
        b2 = Bug.objects.create(content='antigo2', created_at=now - timedelta(days=2))

        request = self.factory.post(bug_url, data={'content': 'terceiro bug'})
        request.META['HTTP_REFERER'] = homepage

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()
        request.session['anon_bug_ids'] = [b1.id, b2.id]
        request.session.save()

        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_async') as mock_send_async:
            mock_thread.return_value = MagicMock(start=MagicMock())

            response = bug(request)

        # redireciona e NÃO cria novo bug (bloqueado)
        self.assertIn(response.status_code, (301, 302))
        self.assertFalse(Bug.objects.filter(content__icontains='terceiro bug').exists())

        # mensagem de erro sobre limite
        msgs = list(get_messages(request))
        self.assertTrue(any('já enviou 2 bugs' in str(m) for m in msgs))


@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class CommentViewTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste@gmail.com",
            password="Senha123#"
        )
    def test_comment_view_with_requestfactory_and_middlewares(self):
        homepage_url = reverse('core:homepage')
        comment_url = reverse('core:comment')

        # Monta request POST com HTTP_REFERER (a view usa isto para redirect)
        request = self.factory.post(comment_url, data={'content': 'testando comentario'})
        request.META['HTTP_REFERER'] = homepage_url

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Força usuário autenticado
        request.user = self.user

        # Garanta que a view encontre um LANGUAGE_CODE (para activate())
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        # Mocka possíveis side-effects: Thread/Email/render
        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_task') as mock_send_task, \
             patch('core.views.render_to_string', return_value='<html>thanks</html>') as mock_render:

            # evita que a Thread real seja iniciada
            mock_thread.return_value = MagicMock(start=MagicMock())

            # garante que .delay existe como mock (se a view chamar .delay)
            mock_send_task.delay = MagicMock()

            # chama a view diretamente
            response = comment(request)

        # A view devolve redirect — geralmente 302
        self.assertIn(response.status_code, (301, 302))

        # Verifica que o Bug foi criado e atribuído ao user
        self.assertTrue(Comment.objects.filter(content__icontains='testando comentario', user=self.user).exists())

        # Verifica mensagens (pegadas da request)
        msgs = list(get_messages(request))
        self.assertTrue(any('Obrigado pelo comentário' in str(m) for m in msgs), f"Mensagens encontradas: {[str(m) for m in msgs]}")

        sent_via_task = getattr(mock_send_task, 'delay', None) and mock_send_task.delay.called
        self.assertTrue(sent_via_task)

    def test_anonymous_comment_saved_and_session_updated(self):
        comment_url = reverse('core:comment')
        homepage = reverse('core:homepage')

        # request POST sem user autenticado
        request = self.factory.post(comment, data={'content': 'comentario anonimo'})
        request.META['HTTP_REFERER'] = homepage

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        # request.user como AnonymousUser (não precisa setar; RF cria um user vazio)
        # mas garantimos que não é autenticado
        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()

        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_async') as mock_send_async:
            mock_thread.return_value = MagicMock(start=MagicMock())

            response = comment(request)

        # deve redirecionar
        self.assertIn(response.status_code, (301, 302))

        # bug salvo no BD
        self.assertTrue(Comment.objects.filter(content__icontains='comentario anonimo').exists())
        saved_comment = Comment.objects.get(content__icontains='comentario anonimo')

        # session deve conter o id do bug recém-criado
        anon_ids = request.session.get('anon_comment_ids', [])
        self.assertIn(saved_comment.id, anon_ids)

        # mensagem de sucesso presente
        msgs = list(get_messages(request))
        self.assertTrue(any('Obrigado pelo comentário' in str(m) for m in msgs))

    def test_anonymous_blocked_after_two_recent_comments(self):
        comment_url = reverse('core:comment')
        homepage = reverse('core:homepage')
        visitor_id = str(uuid.uuid4())
        # cria dois bugs recentes e coloca seus ids na session
        now = timezone.now()
        c1 = Comment.objects.create(content='antigo1', anon_uuid=visitor_id, created_at=now - timedelta(days=1))
        c2 = Comment.objects.create(content='antigo2', anon_uuid=visitor_id, created_at=now - timedelta(days=2))

        Comment.objects.filter(id=c1.id).update(created_at=now - timedelta(days=1))
        Comment.objects.filter(id=c2.id).update(created_at=now - timedelta(days=2))

        request = self.factory.post(comment_url, data={'content': 'terceiro comentário'})
        request.META['HTTP_REFERER'] = homepage

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        # Messages
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        from django.contrib.auth.models import AnonymousUser
        request.user = AnonymousUser()
        request.COOKIES['visitor_id'] = visitor_id

        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        with patch('core.views.Thread') as mock_thread, \
             patch('core.views.send_email_async') as mock_send_async:
            mock_thread.return_value = MagicMock(start=MagicMock())

            response = comment(request)

        # redireciona e NÃO cria novo bug (bloqueado)
        self.assertIn(response.status_code, (301, 302))
        self.assertFalse(Comment.objects.filter(content__icontains='terceiro comentário').exists())

        # mensagem de erro sobre limite
        msgs = list(get_messages(request))
        self.assertTrue(any('enviou muitos comentários' in str(m) for m in msgs))

def make_image_file(format='JPEG', size=(100, 100)):
    img = Image.new('RGB', size, color='blue')
    img_io = BytesIO()
    img.save(img_io, format=format, quality=85)
    img_io.seek(0)
    ext = format.lower()
    content_type = 'image/jpeg' if ext == 'jpeg' or ext == 'jpg' else f'image/{ext}'
    return SimpleUploadedFile(f"test.{ext}", img_io.read(), content_type=content_type)

@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class UpdateProfilePictureViewTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )

    def attach_mw(self, request):
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

    def _call_view(self, request):
        return update_profile_picture(request)

    def test_post_updates_profile_picture_and_redirects(self):
        url = reverse('core:profile')
        post_url = reverse('core:update_profile_picture') if 'core:update_profile_picture' in [u.name for u in []] else reverse('core:profile')
        image_file = make_image_file('JPEG')

        request = self.factory.post(post_url, data={}, files={'profile_picture': image_file})
        request.META['HTTP_REFERER'] = url
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        request.user = self.user
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        with patch('core.views.Thread') as mock_thread, \
             patch.object(self.user.__class__.profile_picture.field.storage, 'delete', autospec=True) as mock_storage_delete:
            mock_thread.return_value = MagicMock(start=MagicMock()) 
            response = update_profile_picture(request)

            self.assertIn(response.status_code, (301, 302))

            self.user.refresh_from_db()
            self.assertTrue(self.user.profile_picture and self.user.profile_picture.name)

            msgs = list(get_messages(request))
            self.assertTrue(any('Foto atualizada' in str(m) or 'Foto atualizada com sucesso' in str(m) for m in msgs))

    def test_invalid_file_shows_error_and_redirects(self):
        post_url = reverse('core:profile')
        invalid = SimpleUploadedFile("test.txt", b"not an image", content_type="text/plain")
        request = self.factory.post(post_url, data={}, files={'profile_picture': invalid})
        request.META['HTTP_REFERER'] = post_url
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        request.user = self.user
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        # --- Mock do ProfilePhotoForm que a view vai instanciar ---
        with patch('core.views.ProfilePhotoForm') as MockForm, \
            patch('core.views.Thread') as mock_thread:
            mock_thread.return_value = MagicMock(start=MagicMock())

            mock_inst = MagicMock()
            mock_inst.is_valid.return_value = False
            mock_inst.errors = {'profile_picture': ['Introduza uma imagem válida. O ficheiro que introduziu ou não é uma imagem ou está corrompido.']}
            MockForm.return_value = mock_inst

            response = update_profile_picture(request)

        self.user.refresh_from_db()
        # não salvou .txt como profile_picture
        self.assertFalse(self.user.profile_picture.name.endswith('.txt'))

        msgs = list(get_messages(request))
        self.assertTrue(any('Introduza uma imagem válida' in str(m) or 'Erro ao processar a imagem' in str(m) for m in msgs),
                        f"Mensagens encontradas: {[str(m) for m in msgs]}")

    def test_get_renders_profile_form(self):
        get_url = reverse('core:profile')
        request = self.factory.get(get_url)
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        request.user = self.user
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        response = profile(request)
        self.assertEqual(response.status_code, 200)
        if hasattr(response, 'context_data'):
            self.assertIn('form', response.context_data)
        elif hasattr(response, 'context'):
            self.assertIn('form', response.context)

@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class UpdateFeedbackViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )
        self.project = Project.objects.create(
            id=1,
            name_pt="Meu Projeto",
            slug_pt="meu-projecto-incrivel",
            thumbnail=SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg'))

    def _attach_middleware_to_request(self, request):
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

    @patch('core.views.normalize_text_for_form')
    def test_feedback_update_success_and_redirects(self, mock_normalize):
        mock_normalize.side_effect = lambda x: x
        
        fb = Feedback.objects.create(user=self.user, project=self.project, content="conteúdo teste", rating=5)

        url = reverse("core:update_feedback", kwargs={"feedback_id": fb.id})
        request = self.factory.post(url, data={"content": "atualizando feedback", "rating": 5})
        self._attach_middleware_to_request(request)

        request.user = self.user
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        response = update_feedback(request, feedback_id=fb.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('core:profile'))

        fb.refresh_from_db()
        self.assertEqual(fb.content, "atualizando feedback")

        msgs = list(get_messages(request))
        self.assertTrue(any('atualizado com sucesso' in str(m).lower() for m in msgs),
                        f"Mensagens encontradas: {[str(m) for m in msgs]}")

    def test_update_feedback_allows_anonymous_with_matching_cookie(self):
        anon_uuid = "visitor-1234-uuid"
        fb = Feedback.objects.create(user=None, project=self.project, content="conteudo antigo", rating=0, anon_uuid=anon_uuid)

        url = reverse("core:update_feedback", kwargs={"feedback_id": fb.id})
        request = self.factory.post(url, data={"content": "conteudo novo"})
        self._attach_middleware_to_request(request)

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": anon_uuid}

        response = update_feedback(request, feedback_id=fb.id)

        assert response.status_code == 302
        assert response["Location"] == reverse("core:profile")

        fb.refresh_from_db()
        assert fb.content == "conteudo novo"

        msgs = list(get_messages(request))
        assert any("atualizado com sucesso" in str(m).lower() for m in msgs), f"Mensagens: {[str(m) for m in msgs]}"

    def test_update_feedback_forbidden_shows_error_and_does_not_update(self):
        anon_uuid = "visitor-5678-uuid"
        fb = Feedback.objects.create(user=None, project=self.project, content="conteudo antigo", rating=0, anon_uuid=anon_uuid)

        url = reverse("core:update_feedback", kwargs={"feedback_id": fb.id})
        request = self.factory.post(url, data={"content": "tentativa maliciosa"})
        self._attach_middleware_to_request(request)

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": "algum-outro-id"}

        response = update_feedback(request, feedback_id=fb.id)

        assert response.status_code == 302
        assert response["Location"] == reverse("core:profile")

        fb.refresh_from_db()
        assert fb.content == "conteudo antigo"

        msgs = list(get_messages(request))
        assert any("você não tem permissão" in str(m).lower() for m in msgs), f"Mensagens: {[str(m) for m in msgs]}"

class DeleteFeedbackViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )
        self.project = Project.objects.create(
            id=1,
            name_pt="Meu Projeto",
            slug_pt="meu-projecto-incrivel",
            thumbnail=SimpleUploadedFile("test.jpg", b"content", content_type='image/jpeg'))

    def test_delete_feedback_allows_anonymous_with_matching_cookie(self):
        anon_uuid = "visitor-delete-1234"
        fb = Feedback.objects.create(user=None, project=self.project, content="conteudo antigo", rating=0, anon_uuid=anon_uuid)

        url = reverse("core:delete_feedback", kwargs={"feedback_id": fb.id})
        request = self.factory.post(url, data={})

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.session["anon_feedback_ids"] = [fb.id]
        request.session.save()

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": anon_uuid}

        response = delete_feedback(request, feedback_id=fb.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:profile"))

        fb.refresh_from_db()
        self.assertTrue(fb.deleted)

        remaining = request.session.get("anon_feedback_ids", [])
        self.assertNotIn(fb.id, remaining)

        msgs = list(get_messages(request))
        self.assertTrue(any("remov" in str(m).lower() and "sucesso" in str(m).lower() for m in msgs),
                        f"Mensagens: {[str(m) for m in msgs]}")

    def test_delete_feedback_forbidden_shows_error_and_does_not_delete(self):
        anon_uuid = "visitor-delete-5678"
        fb = Feedback.objects.create(user=None, project=self.project, content="conteudo antigo", rating=0, anon_uuid=anon_uuid)

        url = reverse("core:delete_feedback", kwargs={"feedback_id": fb.id})
        request = self.factory.post(url, data={})

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": "some-other-id"}  
        
        request.session["anon_feedback_ids"] = [fb.id]
        request.session.save()

        response = delete_feedback(request, feedback_id=fb.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:profile"))

        fb.refresh_from_db()
        self.assertFalse(fb.deleted)

        remaining = request.session.get("anon_feedback_ids", [])
        self.assertIn(fb.id, remaining)

        msgs = list(get_messages(request))
        self.assertTrue(any("não tem permissão" in str(m).lower() or "permissa" in str(m).lower() for m in msgs),
                        f"Mensagens: {[str(m) for m in msgs]}")

@override_settings(
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES_EXCEPTIONS=True,
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'test-cache'
        }
    }
)
class UpdateCommentViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )

    def _attach_middleware_to_request(self, request):
        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

    @patch('core.views.normalize_text_for_form')
    def test_comment_update_success_and_redirects(self, mock_normalize):
        # Faz o normalize retornar o texto original
        mock_normalize.side_effect = lambda x: x
        
        comment = Comment.objects.create(user=self.user, content="conteúdo teste")

        url = reverse("core:update_comment", kwargs={"comment_id": comment.id})
        request = self.factory.post(url, data={"content": "atualizando comentário"})
        self._attach_middleware_to_request(request)

        request.user = self.user
        request.LANGUAGE_CODE = getattr(settings, 'LANGUAGE_CODE', 'pt-br')

        response = update_comment(request, comment_id=comment.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response['Location'], reverse('core:profile'))

        comment.refresh_from_db()
        self.assertEqual(comment.content, "atualizando comentário")

        msgs = list(get_messages(request))
        self.assertTrue(any('atualizado com sucesso' in str(m).lower() for m in msgs),
                        f"Mensagens encontradas: {[str(m) for m in msgs]}")

    def test_update_comment_allows_anonymous_with_matching_cookie(self):
        anon_uuid = "visitor-1234-uuid"
        comment = Comment.objects.create(user=None, content="conteudo antigo", anon_uuid=anon_uuid)

        url = reverse("core:update_comment", kwargs={"comment_id": comment.id})
        request = self.factory.post(url, data={"content": "conteudo novo"})
        self._attach_middleware_to_request(request)

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": anon_uuid}

        response = update_comment(request, comment_id=comment.id)

        assert response.status_code == 302
        assert response["Location"] == reverse("core:profile")

        comment.refresh_from_db()
        assert comment.content == "conteudo novo"

        msgs = list(get_messages(request))
        assert any("atualizado com sucesso" in str(m).lower() for m in msgs), f"Mensagens: {[str(m) for m in msgs]}"

    def test_update_comment_forbidden_shows_error_and_does_not_update(self):
        anon_uuid = "visitor-5678-uuid"
        comment = Comment.objects.create(user=None, content="conteudo antigo")

        url = reverse("core:update_comment", kwargs={"comment_id": comment.id})
        request = self.factory.post(url, data={"content": "tentativa maliciosa"})
        self._attach_middleware_to_request(request)

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": "algum-outro-id"}

        response = update_comment(request, comment_id=comment.id)

        assert response.status_code == 302
        assert response["Location"] == reverse("core:profile")

        comment.refresh_from_db()
        assert comment.content == "conteudo antigo"

        msgs = list(get_messages(request))
        assert any("você não tem permissão" in str(m).lower() for m in msgs), f"Mensagens: {[str(m) for m in msgs]}"

class DeleteCommentViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste123@gmail.com",
            password="Senha123#"
        )

    def test_delete_comment_allows_anonymous_with_matching_cookie(self):
        anon_uuid = "visitor-delete-1234"
        comment = Comment.objects.create(user=None, content="conteudo antigo", anon_uuid=anon_uuid)

        url = reverse("core:delete_comment", kwargs={"comment_id": comment.id})
        request = self.factory.post(url, data={})

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.session["anon_comment_ids"] = [comment.id]
        request.session.save()

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": anon_uuid}

        response = delete_comment(request, comment_id=comment.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:profile"))

        comment.refresh_from_db()
        self.assertTrue(comment.deleted)

        remaining = request.session.get("anon_comment_ids", [])
        self.assertNotIn(comment.id, remaining)

        msgs = list(get_messages(request))
        self.assertTrue(any("remov" in str(m).lower() and "sucesso" in str(m).lower() for m in msgs),
                        f"Mensagens: {[str(m) for m in msgs]}")

    def test_delete_comment_forbidden_shows_error_and_does_not_delete(self):
        anon_uuid = "visitor-delete-5678"
        comment = Comment.objects.create(user=None, content="conteudo antigo", anon_uuid=anon_uuid)

        url = reverse("core:delete_comment", kwargs={"comment_id": comment.id})
        request = self.factory.post(url, data={})

        SessionMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()
        MessageMiddleware(get_response=lambda r: None).process_request(request)
        request.session.save()

        request.user = AnonymousUser()
        request.LANGUAGE_CODE = getattr(settings, "LANGUAGE_CODE", "pt-br")
        request.COOKIES = {"visitor_id": "some-other-id"}  
        
        request.session["anon_comment_ids"] = [comment.id]
        request.session.save()

        response = delete_comment(request, comment_id=comment.id)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], reverse("core:profile"))

        comment.refresh_from_db()
        self.assertFalse(comment.deleted)

        remaining = request.session.get("anon_comment_ids", [])
        self.assertIn(comment.id, remaining)

        msgs = list(get_messages(request))
        self.assertTrue(any("não tem permissão" in str(m).lower() or "permissa" in str(m).lower() for m in msgs),
                        f"Mensagens: {[str(m) for m in msgs]}")

class LogoutViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="gabriel123",
            email="teste@gmail.com",
            password="Senha123$"
        )
    def test_logout_success(self):
        self.client.login(username="gabriel123", password="Senha123$")
        response = self.client.get(reverse("core:logout"))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
        self.assertFalse(response.wsgi_request.user.is_authenticated)