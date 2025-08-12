from .form_validators import validate_email, validate_username
from django.contrib.auth.password_validation import validate_password
from .models import User
from django.core.exceptions import ValidationError
from django import forms
from django.utils.translation import gettext as _
from .models import *

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField()
    remember_me = forms.BooleanField(required=False)

    fields = ['username', 'password']

class SignUpForm(forms.ModelForm):
    username = forms.CharField()
    email = forms.EmailField()
    password = forms.CharField()
    confirm_password = forms.CharField()

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'confirm_password']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        validate_username(username)
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        validate_email(email)
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', _('As senhas não conferem'))
        if password:
            try:
                validate_password(password)
            except ValidationError as e:
                self.add_error('password', e)

class ResetPasswordForm(forms.Form):
    password = forms.CharField()
    confirm_password = forms.CharField()

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', _('As senhas não conferem'))
        if password:
            try:
                validate_password(password)
            except ValidationError as e:
                self.add_error('password', e)

class BugForm(forms.ModelForm):
    class Meta:
        model = Bug
        fields = ["content"]

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]

class FeedbackProjectForm(forms.ModelForm):
    class Meta: 
        model = Feedback
        fields = ["rating", "content"]

    def clean_rating(self):
        rating = self.cleaned_data.get('rating')
        if rating is None:
            return None
        return rating
    
    def clean_content(self):
        content = self.cleaned_data.get('content')
        if len(content) > 2000:
            raise ValidationError(_("Seu feedback ultrapassou o tamanho máximo de caracteres"))
        return content