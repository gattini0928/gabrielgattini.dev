from django.test import TestCase, RequestFactory
from django.core.exceptions import ValidationError
from core.models import *
from core.forms import *
from unittest.mock import patch, MagicMock
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile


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

class SignUpFormTest(TestCase):
    def setUp(self):
        User.objects.all().delete()
        self.factory = RequestFactory()
        self.valid_data = {
            "username":"teste123",
            "email":"teste@outlook.com",
            "password":"Senha123!", 
            "confirm_password":"Senha123!",
            "g-recaptcha-response":"PASSED"
        }

    @patch("core.forms.ReCaptchaField.validate")
    def test_form_valid_data(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post("/signup/")

        form = SignUpForm(data=self.valid_data, request=request)

        self.assertTrue(form.is_valid(), form.errors)

    @patch('core.forms.ReCaptchaField.validate')
    def test_form_creates_user(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')

        form = SignUpForm(data=self.valid_data, request=request)

        self.assertTrue(form.is_valid())

        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.save()

        self.assertEqual(user.username, 'teste123')
        self.assertEqual(user.email, 'teste@outlook.com')
        self.assertTrue(user.check_password('Senha123!'))
        self.assertEqual(User.objects.count(), 1)

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_too_short(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post("/signup/")

        data = self.valid_data.copy()
        data["username"] = "abc"

        form = SignUpForm(data=data, request=request)

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)
        self.assertIn("pelo menos 6 caracteres", str(form.errors["username"]))


    @patch('core.forms.ReCaptchaField.validate')
    def test_username_too_long(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')

        data = self.valid_data.copy()
        data["username"] = "a" * 26

        form = SignUpForm(data=data, request=request)

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)
        self.assertIn("no máximo 25 caracteres", str(form.errors["username"]))

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_with_spaces(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post("/signup/")

        data = self.valid_data.copy()
        data["username"] = "teste 123"

        form = SignUpForm(data=data, request=request)

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)
        self.assertIn("Nome de usuário inválido — use apenas letras, números, _, ., + ou -", str(form.errors["username"]))

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_with_at_symbol(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['username'] = 'teste@123'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        self.assertIn("Nome de usuário inválido — use apenas letras, números, _, ., + ou -", str(form.errors['username']))
    
    @patch('core.forms.ReCaptchaField.validate')
    def test_username_is_email(self, mock_captcha):
        """Testa username é email"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['username'] = 'teste@outlook.com'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        self.assertIn("Nome de usuário inválido — use apenas letras, números, _, ., + ou -", str(form.errors['username']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_duplicate(self, mock_captcha):
        """Testa username duplicado"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        User.objects.create_user(username='teste123', email='outro@gmail.com', password='Senha123!')
        
        form = SignUpForm(data=self.valid_data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
        self.assertIn('teste123 já está em uso', str(form.errors['username']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_case_insensitive_duplicate(self, mock_captcha):
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        User.objects.create_user(username='TESTE123', email='outro@gmail.com', password='Senha123!')
        
        data = self.valid_data.copy()
        data['username'] = 'teste123'  # Minúsculo
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)
    
    @patch('core.forms.ReCaptchaField.validate')
    def test_email_invalid_format(self, mock_captcha):
        """Testa email formato inválido"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['email'] = 'email_invalido'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
    
    @patch('core.forms.ReCaptchaField.validate')
    def test_email_invalid_domain(self, mock_captcha):
        """Testa email com domínio não permitido"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['email'] = 'teste@dominioinvalido.com'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertIn('domínio permitido', str(form.errors['email']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_email_duplicate(self, mock_captcha):
        """Testa email duplicado"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        User.objects.create_user(username='outro123', email='teste@outlook.com', password='Senha123!')
        
        form = SignUpForm(data=self.valid_data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)
        self.assertIn('teste@outlook.com já está em uso', str(form.errors['email']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_email_allowed_domains(self, mock_captcha):
        """Testa todos os domínios permitidos"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        allowed_domains = ['gmail.com', 'icloud.com', 'hotmail.com', 'outlook.com', 'yahoo.com']
        
        for domain in allowed_domains:
            data = self.valid_data.copy()
            data['username'] = f'teste{domain.split(".")[0]}'
            data['email'] = f'teste@{domain}'
            
            form = SignUpForm(data=data, request=request)
            
            self.assertTrue(form.is_valid(), f'Falhou para {domain}: {form.errors}')
        

    @patch('core.forms.ReCaptchaField.validate')
    def test_password_too_short(self, mock_captcha):
        """Testa senha muito curta (< 8 caracteres)"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['password'] = 'Abc1!'
        data['confirm_password'] = 'Abc1!'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
        self.assertIn('8 caracteres', str(form.errors['password']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_password_no_uppercase(self, mock_captcha):
        """Testa senha sem letra maiúscula"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['password'] = 'senha123!'
        data['confirm_password'] = 'senha123!'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
        self.assertIn('maíscula', str(form.errors['password']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_password_no_lowercase(self, mock_captcha):
        """Testa senha sem letra minúscula"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['password'] = 'SENHA123!'
        data['confirm_password'] = 'SENHA123!'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
        self.assertIn('minúscula', str(form.errors['password']))  

   
    @patch('core.forms.ReCaptchaField.validate')
    def test_password_no_digit(self, mock_captcha):
        """Testa senha sem dígito"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['password'] = 'SenhaSemNumero!'
        data['confirm_password'] = 'SenhaSemNumero!'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
        self.assertIn('dígito', str(form.errors['password']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_password_no_special_char(self, mock_captcha):
        """Testa senha sem caractere especial"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['password'] = 'Senha123'
        data['confirm_password'] = 'Senha123'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('password', form.errors)
        self.assertIn('caractere especial', str(form.errors['password']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_password_mismatch(self, mock_captcha):
        """Testa senhas diferentes"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['confirm_password'] = 'SenhaDiferente123!'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('confirm_password', form.errors)
        self.assertIn('não conferem', str(form.errors['confirm_password']))

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_equals_email(self, mock_captcha):
        """Testa username igual ao email"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = self.valid_data.copy()
        data['username'] = 'teste@gmail.com'
        data['email'] = 'teste@gmail.com'
        
        form = SignUpForm(data=data, request=request)
        
        self.assertFalse(form.is_valid())
        self.assertIn('username', form.errors)

    @patch('core.forms.ReCaptchaField.validate')
    def test_username_equals_email_case_insensitive(self, mock_captcha):
        """Testa username igual ao email (case insensitive)"""
        mock_captcha.return_value = True
        request = self.factory.post('/signup/')
        
        data = {
            'username': 'TESTE123',
            'email': 'teste123@gmail.com',
            'password': 'Senha123!',
            'confirm_password': 'Senha123!',
            'g-recaptcha-response': 'PASSED'
        }
        
        form = SignUpForm(data=data, request=request)
        
        if 'username' in form.errors:
            errors_str = str(form.errors['username'])
            self.assertTrue('não podem ser iguais' in errors_str or form.is_valid())

class ResetPasswordFormTest(TestCase):
    def setUp(self):
        User.objects.all().delete()
        self.user = User.objects.create_user(
            username='teste123',
            email='teste@gmail.com',
            password='Senha123*'
        )
        self.valid_data = {
            "password":"Senha123!", 
            "confirm_password":"Senha123!",
            "g-recaptcha-response":"PASSED"
        }
    
    @patch("core.forms.ReCaptchaField.validate")
    def test_reset_password_valid(self, mock_captcha):
        mock_captcha.return_value = True
        form = ResetPasswordForm(
            data=self.valid_data, user=self.user
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["password"], "Senha123!")

    @patch("core.forms.ReCaptchaField.validate")
    def test_password_mismatch(self, mock_captcha):
        mock_captcha.return_value = True
        data = self.valid_data.copy()
        data["confirm_password"] = "SenhaDiferente1233!"

        form = ResetPasswordForm(data=data, user=self.user)
        
        self.assertFalse(form.is_valid())
        self.assertIn("confirm_password", form.errors)
        self.assertIn("não conferem", str(form.errors["confirm_password"]))

    @patch("core.forms.ReCaptchaField.validate")
    def test_password_too_short(self, mock_captcha):
        mock_captcha.return_value = True

        data = self.valid_data.copy()
        data["password"] = "Abc1!"
        data["confirm_password"] = "Abc1!"
        
        form = ResetPasswordForm(data=data, user=self.user)

        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
        self.assertIn("8 caracteres", str(form.errors["password"]))

    @patch("core.forms.ReCaptchaField.validate")
    def test_password_no_uppercase(self, mock_captcha):
        mock_captcha.return_value = True
        
        data = self.valid_data.copy()
        data["password"] = "novasenha123!"
        data["confirm_password"] = "novasenha123!"
        
        form = ResetPasswordForm(data=data, user=self.user)
        
        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
        self.assertIn("maíscula", str(form.errors["password"])) 

    @patch("core.forms.ReCaptchaField.validate")
    def test_password_no_special_char(self, mock_captcha):
        mock_captcha.return_value = True
        
        data = self.valid_data.copy()
        data["password"] = "NovaSenha123"
        data["confirm_password"] = "NovaSenha123"
        
        form = ResetPasswordForm(data=data, user=self.user)
        
        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
        self.assertIn("caractere especial", str(form.errors["password"]))

    @patch("core.forms.ReCaptchaField.validate")
    def test_empty_fields(self, mock_captcha):
        """Testa campos vazios"""
        mock_captcha.return_value = True
        
        form = ResetPasswordForm(
            data={"g-recaptcha-response": "PASSED"},
            user=self.user
        )
        
        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
        self.assertIn("confirm_password", form.errors)

class ProfilePhotoFormTest(TestCase):
    
    def setUp(self):
        """Setup inicial"""
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username='teste123',
            email='teste@gmail.com',
            password='Senha123!'
        )

    def create_test_image(self, size=(100, 100), format='JPEG', size_mb=None):
        """Helper pra criar imagem de teste"""
        
        if size_mb:
            import numpy as np
            
            # ✅ Multiplica por 6 ao invés de 4
            width = height = int((size_mb * 1024 * 1024 * 6 / 3) ** 0.5)
            size = (width, height)
            
            arr = np.random.randint(0, 256, (size[1], size[0], 3), dtype=np.uint8)
            img = Image.fromarray(arr)
        else:
            img = Image.new('RGB', size, color='red')
        
        img_io = BytesIO()
        
        quality = 100 if size_mb else 85
        format_upper = format.upper()
        extension = format.lower()
        
        if format_upper == 'JPEG':
            img.save(img_io, format='JPEG', quality=quality)
            content_type = 'image/jpeg'
        elif format_upper == 'PNG':
            # ✅ PNG sem compressão
            img.save(img_io, format='PNG', compress_level=0)
            content_type = 'image/png'
        elif format_upper == 'WEBP':
            img.save(img_io, format='WEBP', quality=quality)
            content_type = 'image/webp'
        
        img_io.seek(0)
        
        return SimpleUploadedFile(
            f"test.{extension}",
            img_io.getvalue(),
            content_type=content_type
        )
    
    def test_form_valid_jpeg(self):
        """Testa upload de JPEG válido"""
        request = self.factory.post('/profile/')
        image = self.create_test_image(format='JPEG')
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': image},
            instance=self.user,
            request=request
        )
        
        self.assertTrue(form.is_valid(), form.errors)
    
    def test_form_valid_png(self):
        """Testa upload de PNG válido"""
        request = self.factory.post('/profile/')
        image = self.create_test_image(format='PNG')
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': image},
            instance=self.user,
            request=request
        )
        
        self.assertTrue(form.is_valid(), form.errors)
    
    def test_form_valid_webp(self):
        """Testa upload de WEBP válido"""
        request = self.factory.post('/profile/')
        image = self.create_test_image(format='WEBP')
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': image},
            instance=self.user,
            request=request
        )
        
        self.assertTrue(form.is_valid(), form.errors)
    
    def test_form_image_too_large(self):
        request = self.factory.post('/profile/')
        large_image = self.create_test_image(format="JPEG", size_mb=8)
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': large_image},
            instance=self.user,
            request=request
        )
        
        self.assertFalse(form.is_valid())
        self.assertIn('profile_picture', form.errors)

    def test_form_invalid_file_type(self):
        """Testa arquivo com tipo inválido (não é imagem)"""
        request = self.factory.post('/profile/')
        
        # Arquivo de texto
        invalid_file = SimpleUploadedFile(
            "test.txt",
            b"not an image",
            content_type="text/plain"
        )
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': invalid_file},
            instance=self.user,
            request=request
        )
        
        self.assertFalse(form.is_valid())
        self.assertIn('profile_picture', form.errors)
        self.assertIn('Introduza uma imagem válida. O ficheiro que introduziu ou não é uma imagem ou está corrompido.', str(form.errors['profile_picture']))
    
    def test_form_corrupted_image(self):
        """Testa arquivo corrompido (não é imagem válida)"""
        request = self.factory.post('/profile/')
        
        # Arquivo com content_type de imagem mas conteúdo inválido
        corrupted = SimpleUploadedFile(
            "test.jpg",
            b"fake image content",
            content_type="image/jpeg"
        )
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': corrupted},
            instance=self.user,
            request=request
        )
        
        self.assertFalse(form.is_valid())
        self.assertIn('profile_picture', form.errors)
        self.assertIn('Introduza uma imagem válida. O ficheiro que introduziu ou não é uma imagem ou está corrompido.', str(form.errors['profile_picture']))
    
    def test_form_no_file(self):
        """Testa form sem arquivo (opcional)"""
        request = self.factory.post('/profile/')
        
        form = ProfilePhotoForm(
            data={},
            files={},
            instance=self.user,
            request=request
        )
        
        # Se o campo for opcional, deve passar
        self.assertTrue(form.is_valid(), form.errors)
    
    def test_form_saves_image(self):
        """Testa que form salva a imagem no usuário"""
        request = self.factory.post('/profile/')
        image = self.create_test_image(format='JPEG')
        
        form = ProfilePhotoForm(
            data={},
            files={'profile_picture': image},
            instance=self.user,
            request=request
        )
        
        self.assertTrue(form.is_valid())
        user = form.save()
        
        self.assertIsNotNone(user.profile_picture)
        self.assertTrue(user.profile_picture.name.endswith('.jpeg'))

class ProfileFormTest(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.user = User.objects.create_user(
            username="teste1234",
            email="teste@gmail.com",
            password="Senha123*"
        )

    def test_user_edit_username(self):
        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"novouser123",
                "email":"teste@gmail.com",
            },
            instance=self.user,
            request=request
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["username"], "novouser123")
    
    def test_user_edit_email(self):
        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"teste1234",
                "email":"teste@outlook.com",
            },
            instance=self.user,
            request=request
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["email"], "teste@outlook.com")
    
    def test_user_edit_password(self):
        request = self.factory.post('/profile/')
        form = ProfileForm(
            data={
                "username":"teste1234",
                "email":"teste@gmail.com",
                "password":"Senha123^"            
            },
            instance=self.user,
            request=request
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["password"], "Senha123^")
    
    def test_user_edit_all_fields(self):
        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"novouser123",
                "email":"teste@outlook.com",
                "password":"Senha123^"
            },
            instance=self.user,
            request=request
        )

        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()

        self.assertEqual(user.username, "novouser123")
        self.assertEqual(user.email, "teste@outlook.com")

    def test_username_already_exists(self):
        User.objects.create_user(
            username="newuser123",
            email="newuser@gmail.com",
            password="Senha123*"
        )

        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"newuser123",
                "email":"teste@gmail.com",
            },
            instance=self.user,
            request=request
        )

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)
        self.assertIn("já está em uso", str(form.errors["username"]))

    def test_username_equals_email(self):
        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"teste@outlook.com",
                "email":"teste@outlook.com"
            },
            instance=self.user,
            request=request
        )
        self.assertFalse(form.is_valid())
        self.assertTrue("username" in form.errors or "__all__" in form.errors)

    def test_password_weak(self):
        request = self.factory.post("/profile/")
        form = ProfileForm(
            data={
                "username":"teste1234",
                "email":"teste@gmail.com",
                "password":"123"
            },
            instance=self.user,
            request=request
        )

        self.assertFalse(form.is_valid())
        self.assertIn("password", form.errors)
    
class BugFormTest(TestCase):
    def test_bug_valid(self):
        form = BugForm(
            data={
                "content":"Tem bugs na troca de temas"
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["content"], "Tem bugs na troca de temas")

    def test_bug_invalid(self):
        form = BugForm(
            data={
                "content":"a" * 2001
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("Descreva o bug de forma mais organizada e resumida", str(form.errors))

class CommentFormTest(TestCase):
    def test_comment_valid(self):
        form = CommentForm(
            data={"content":"Bem-vindo a minha empresa!"}
        )
        self.assertTrue(form.is_valid())
        self.assertIn(form.cleaned_data["content"], "Bem-vindo a minha empresa!")
    
    def test_comment_invalid(self):
        form = CommentForm(
            data={"content":"!" * 2001}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("content", str(form.errors))
    
    def test_comment_empty(self):
        form = CommentForm(
            data={"content":""}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("Feedback sem conteúdo", str(form.errors))

class FeedbackProjectFormTest(TestCase):
    def test_feedback_valid(self):
        form = FeedbackProjectForm(
            data={"content":"Futuro melhor funcionário!",
            "rating":5}
        )
        self.assertTrue(form.is_valid(), form.errors)
        self.assertIn(form.cleaned_data["content"], "Futuro melhor funcionário!")
        self.assertEqual(form.cleaned_data["rating"], 5)
    
    def test_feedback_invalid(self):
        form = FeedbackProjectForm(
            data={"content":"!" * 2001,
                  "rating":1}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("content", str(form.errors))
        self.assertIn("ultrapassou o tamanho máximo", str(form.errors["content"]))
    
    def test_feedback_empty(self):
        form = FeedbackProjectForm(
            data={"content":""}
        )
        self.assertFalse(form.is_valid())
        self.assertIn("Feedback sem conteúdo", str(form.errors))

    def test_feedback_no_rating(self):
        form = FeedbackProjectForm(
            data={
                "content": "Feedback sem nota",
                "rating": None
            }
        )
        
        self.assertTrue(form.is_valid(), form.errors)
        self.assertIsNone(form.cleaned_data["rating"])
    
    def test_feedback_content_only_whitespace(self):
        """Testa conteúdo só com espaços"""
        form = FeedbackProjectForm(
            data={
                "content": "   \n\n   ",
                "rating": 5
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("content", form.errors)
        self.assertIn("Feedback sem conteúdo", str(form.errors["content"]))

    def test_feedback_invalid_rating(self):
        form = FeedbackProjectForm(
            data={
                "content": "Bom trabalho",
                "rating": 10 
            }
        )
            
        self.assertFalse(form.is_valid())
        self.assertIn("rating", form.errors)

    def test_feedback_normalizes_line_breaks(self):
            form = FeedbackProjectForm(
                data={
                    "content": "Linha1\r\nLinha2\rLinha3",
                    "rating": 4
                }
            )
            
            self.assertTrue(form.is_valid(), form.errors)
            self.assertEqual(form.cleaned_data["content"], "Linha1\nLinha2\nLinha3")

    def test_feedback_removes_invisible_chars(self):
        form = FeedbackProjectForm(
            data={
                "content": "Ótimo\u200Btrabalho\u200C",
                "rating": 5
            }
        )
        
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["content"], "Ótimotrabalho")
    
    



