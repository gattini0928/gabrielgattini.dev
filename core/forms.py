from .form_validators import validate_email, validate_username
from django.contrib.auth.password_validation import validate_password
from .models import User
from django.core.exceptions import ValidationError
from django import forms
from django.utils.translation import gettext_lazy as _
from .models import *
from django.contrib.auth import authenticate
import re
from django.core.validators import RegexValidator
from .validators import validate_image_file
from django_recaptcha.fields import ReCaptchaField
from django_recaptcha.widgets import ReCaptchaV2Checkbox
import logging
from .utils.emails.email_mask import mask_username
from .utils.ratelimit_ip import *
from .utils.client_ip.get_client_ip import _get_ip_for_log
import sentry_sdk

logger = logging.getLogger(__name__)

# Regex para validar nomes de usuário (apenas letras, números e certos símbolos)
# espaços, acentuação e outros caracteres especiais não são permitidos
username_validator = RegexValidator(
    regex=r'^[A-Za-z0-9._+\-]+$',
    message=_("Nome de usuário inválido — use apenas letras, números, _, ., + ou -"),
    code='invalid_username'
)

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField()
    remember_me = forms.BooleanField(required=False)

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_cache = None
        self.request = request

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            user = authenticate(request=self.request, username=username, password=password)
            masked = mask_username(username)
            ip = _get_ip_for_log(self.request)

            if user is None:
                # Falha de autenticação -> WARNING com contexto
                logger.warning(
                    "Falha de login",
                    extra={
                        "username_masked": masked,
                        "ip": ip,
                        "path": getattr(self.request, "path", None),
                    },
                )
                try:
                    sentry_sdk.add_breadcrumb(
                        category="auth",
                        message="login_failed",
                        level="warning",
                        data={
                            "username_masked": masked,
                            "ip": ip,
                            "path": getattr(self.request, "path", None),
                        },
                    )
                except Exception:
                    pass

                self.add_error(None, _('Usuário ou senha inválidos'))
            else:
                # Login bem-sucedido -> INFO com contexto
                logger.info(
                    "Login bem-sucedido",
                    extra={
                        "user_id": getattr(user, "id", None),
                        "username_masked": mask_username(getattr(user, "username", "")),
                        "ip": ip,
                        "path": getattr(self.request, "path", None),
                    },
                )
                try:
                    sentry_sdk.add_breadcrumb(
                        category="auth",
                        message="user_authenticated",
                        level="info",
                        data={
                            "user_id": getattr(user, "id", None),
                            "username_masked": mask_username(getattr(user, "username", "")),
                            "ip": ip,
                        },
                    )
                except Exception:
                    pass
                self.user_cache = user
        return cleaned_data
    def get_user(self):
        return self.user_cache

class SignUpForm(forms.ModelForm):
    captcha = ReCaptchaField(        
        widget=ReCaptchaV2Checkbox(attrs={
            'data-theme':'dark',
        }))
    username = forms.CharField(
        max_length=25,
        validators=[username_validator]
    )
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password',]

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request=  request

    def clean_username(self):
        username = self.cleaned_data.get('username')
        cleaned = validate_username(username)
        return cleaned

    def clean_email(self):
        email = self.cleaned_data.get('email')
        return validate_email(email)

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        username = cleaned_data.get("username")
        email = cleaned_data.get("email")

        if username and email:
            if username.strip().casefold() == email.strip().casefold():
                self.add_error('username', _('Nome de Usuário e E-mail não podem ser iguais'))

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', _('As senhas não conferem'))
        if password:
            if username:
                self.instance.username = username
            if email:
                self.instance.email = email
            try:
                validate_password(password, user=self.instance)
            except ValidationError as e:
                self.add_error('password', e)
        return cleaned_data

    def save(self, commit=True):
        """
        Salva o usuário e loga o evento de signup (INFO). 
        Usa mask_username pra não expor PII completo.
        """
        try:
            user = super().save(commit=False)
            password = self.cleaned_data['password']
            if password:
                user.set_password(password)
            if commit:
                user.save()
        
        except Exception:
            # Algo inesperado ao salvar (DB, signal, etc.) -> logar stacktrace e reenviar
            logger.exception("Erro ao salvar novo usuário (signup)")
            try:
                sentry_sdk.add_breadcrumb(
                    category="signup",
                    message="Erro ao salvar novo usuário",
                    level="error",
                    data={"path": getattr(self.request, "path", None)}
                )
            except Exception:
                pass
            raise

        # Log de INFO com dados mascarados
        try:
            ip = _get_ip_for_log(self.request)
            logger.info(
                "Usuário criado",
                extra={
                    "user_id": getattr(user, "id", None),
                    "username_masked": mask_username(getattr(user, "username", "")),
                    "email_masked": mask_username(getattr(user, "email", "")),
                    "ip": ip,
                    "path": getattr(self.request, "path", None),
                },
            )
            try:
                sentry_sdk.add_breadcrumb(
                    category="signup",
                    message="Usuário criado",
                    level="info",
                    data={"user_id": getattr(user, "id", None), "ip": ip}
                )
            except Exception:
                pass
        except Exception:
            logger.exception("Erro ao registrar log de signup (não crítico)")
        return user

class ProfilePhotoForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['profile_picture']
    
    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request=  request

    def clean_profile_picture(self):
        file = self.cleaned_data.get('profile_picture')
        if file:
            validate_image_file(file)
        return file
    
class ProfileForm(forms.ModelForm):
    username = forms.CharField(
        max_length=25,
        validators=[username_validator]
    )
    password = forms.CharField(required=False, widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username', 'email']

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            return username
        return validate_username(username, exclude_pk=getattr(self.instance, 'pk', None))

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email
        return validate_email(email, exclude_pk=getattr(self.instance, 'pk', None))

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        username = cleaned_data.get("username")
        email = cleaned_data.get("email")

        if username and email:
            if username.strip().casefold() == email.strip().casefold():
                self.add_error('username', _('Nome de Usuário e E-mail não podem ser iguais'))
        if password:
            try:
                validate_password(password, user=self.instance)
            except ValidationError as e:
                self.add_error('password', e)
        return cleaned_data
    
    def save(self, commit=True):
        try:
            user = super().save(commit=commit)
        except Exception:
            logger.exception("Erro ao alterar informações do usuário (profile)")
            try:
                sentry_sdk.add_breadcrumb(
                    category="profile",
                    message="Erro ao alterar informações do usuário",
                    level="error",
                    data={"path": getattr(self.request, "path", None)}
                )
            except Exception:
                pass
            raise
        if commit and getattr(user, "pk", None) is not None:
            try:
                ip = _get_ip_for_log(self.request)
                logger.info(
                    "Informações do usuário alteradas",
                    extra={
                        "user_id": getattr(user, "id", None),
                        "username_masked": mask_username(getattr(user, "username", "")),
                        "email_masked": mask_username(getattr(user, "email", "")),
                        "ip": ip,
                        "path": getattr(self.request, "path", None),
                    },
                )
                try:
                    sentry_sdk.add_breadcrumb(
                        category="profile",
                        message="Usuário alterado",
                        level="info",
                        data={"user_id": getattr(user, "id", None), "ip": ip}
                    )
                except Exception:
                    pass
            except Exception:
                logger.exception("Erro ao registrar log de perfil (não crítico)")
        return user

class ResetPasswordForm(forms.Form):
    captcha = ReCaptchaField(        
        widget=ReCaptchaV2Checkbox(attrs={
            'data-theme':'dark',
        }))
    password = forms.CharField()
    confirm_password = forms.CharField()

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', _('As senhas não conferem'))
        if password:
            try:
                validate_password(password, user=self.user)
            except ValidationError as e:
                self.add_error('password', e)
        return cleaned_data
    
class BugForm(forms.ModelForm):
    content = forms.CharField(
        required = True,
        widget=forms.Textarea,
        max_length=2000,
        error_messages={
            'max_length': _("Descreva o bug de forma mais organizada e resumida"),
            'required': _("Feedback sem conteúdo"),
        }
    )

    class Meta:
        model = Bug
        fields = ["content"]

    def clean_content(self):
        content = (self.cleaned_data.get('content') or "")
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        # Remove caracteres invisíveis e espaços em branco extras
        content = re.sub(r'[\u200B\u200C\u200D\uFEFF]', '', content).strip()
    
        if content == "":
            content = _("O usuário não mandou nenhum detalhe do bug")
        if len(content) > 2000:
            raise ValidationError(_("Descreva o bug de forma mais organizada e resumida"))
        return content
    
class CommentForm(forms.ModelForm):
    content = forms.CharField(
        required = True,
        widget=forms.Textarea,
        max_length=2000,
        error_messages={
            'max_length': _("Seu comentário ultrapassou o tamanho máximo de caracteres"),
            'required': _("Feedback sem conteúdo"),
        }
    )

    class Meta:
        model = Comment
        fields = ["content"]

    def clean_content(self):
        content = (self.cleaned_data.get('content') or "")
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        # Remove caracteres invisíveis e espaços em branco extras
        content = re.sub(r'[\u200B\u200C\u200D\uFEFF]', '', content).strip()
        if content == "":
            content = _("Comentário Vazio")
        if len(content) > 2000:
            raise ValidationError(_("Seu comentário ultrapassou o tamanho máximo de caracteres"))
        return content

class FeedbackProjectForm(forms.ModelForm):
    content = forms.CharField(
        required = True,
        widget=forms.Textarea,
        max_length=2000,
        error_messages={
            'max_length': _("Seu feedback ultrapassou o tamanho máximo de caracteres"),
            'required': _("Feedback sem conteúdo"),
        }
    )

    class Meta: 
        model = Feedback
        fields = ["rating", "content"]

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is None:
            return None
        return rating
    
    def clean_content(self):
        content = (self.cleaned_data.get('content') or "")
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        # Remove caracteres invisíveis e espaços em branco extras
        content = re.sub(r'[\u200B\u200C\u200D\uFEFF]', '', content).strip()
        if content == "":
            content = _("Feedback sem conteúdo")
        if len(content) > 2000:
            raise ValidationError(_("Seu feedback ultrapassou o tamanho máximo de caracteres"))
        return content