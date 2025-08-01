from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email
from django.contrib.auth import get_user_model
from django.utils.translation import gettext as _
User = get_user_model()

def validate_username(username):
    """
    Validador customizado para verificar nomes de usuário duplicados ou inválidos.
    """
    # Verifica se o nome de usuário contém espaços
    len_username = username.split()
    if len(len_username) >= 2:
        raise ValidationError(_('O nome de usuário não pode conter espaços'))

    # Verifica se o nome de usuário é muito curto
    if len(username) < 6:
        raise ValidationError(
            _('O nome de usuário deve ter pelo menos 6 caracteres'))

    # Verifica se o nome de usuário é muito longo
    if len(username) > 30:
        raise ValidationError(
            _('O nome de usuário deve ter no máximo 30 caracteres'))

    if User.objects.filter(username=username).exists():
        raise ValidationError(
            _('%(username)s is already in use'),
            params={'username': username},
        )
    return username


def validate_email(email):
    """
    Validador customizado para verificar e-mails duplicados e domínios permitidos.
    """
    # Valida o formato do e-mail usando o validador padrão do Django
    try:
        django_validate_email(email)
    except ValidationError:
        raise ValidationError('O e-mail fornecido não é válido.')

    # Verifica se o domínio está na lista permitida
    allowed_domains = ['gmail.com', 'icloud.com',
                       'hotmail.com', 'outlook.com', 'yahoo.com']
    # Extrai o domínio e padroniza para minúsculas
    domain = email.split('@')[-1].lower()
    if domain not in allowed_domains:
        raise ValidationError(
            'Digite um e-mail com domínio permitido (ex: gmail.com, outlook.com).')

    # Verifica se o e-mail já está em uso
    if User.objects.filter(email=email).exists():
        raise ValidationError(
            _('%(email)s is already in use'),
            params={'email': email},
        )
    return email
