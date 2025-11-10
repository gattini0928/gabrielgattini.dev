from django.test import TestCase, RequestFactory
from core.models import *
from core.forms import *

class LoginFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="teste1235",
            email="teste@gmail.com",
            password="Senhaforte123%"
        )
        self.factory = RequestFactory()

    def test_form_valid_data(self):
        request = self.factory.post('/login/')
        form = LoginForm(
            data={
                "username":"teste1235",
                "password":"Senhaforte123%",
                "remember_me":True
            },
            request=request
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.get_user(), self.user)

    def test_form_invalid_password(self):
        request = self.factory.post("/login/")
        form = LoginForm(
            data={
                "username": "teste1235",
                "password": "SenhaErrada123*",
                "remember_me": False
            },
            request=request
        )
        self.assertFalse(form.is_valid())
        self.assertIn("Usuário ou senha inválidos", str(form.errors))

    def test_form_empty_fields(self):
        request = self.factory.post("/login/")

        form = LoginForm(
            data={
                "username": "",
                "password": "",
            },
            request=request
        )

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)
        self.assertIn('password', form.errors)

    def test_remember_be_optional(self):
        request = self.factory.post("/login/")
        form = LoginForm(
            data={
               "username": "teste1235",
                "password": "Senhaforte123%" 
            },
            request=request
        )
        self.assertTrue(form.is_valid())
        self.assertFalse(form.cleaned_data["remember_me"])

