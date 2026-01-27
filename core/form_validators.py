from django.core.exceptions import ValidationError
from django.core.validators import validate_email as django_validate_email
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
import re
import logging
logger = logging.getLogger(__name__)
User = get_user_model()

def validate_username(username, exclude_pk=None):
    """
    Validador customizado para verificar nomes de usuário duplicados ou inválidos.
    Retorna o username "limpo" (strip).
    """
    if username is None:
        raise ValidationError(_("Nome de usuário inválido"))

    username_clean = username.strip()

    if " " in username_clean:
        raise ValidationError(_("O nome de usuário não pode conter espaços"))

    if re.search(r"[@#]", username_clean):
        raise ValidationError(_("O nome de usuário não pode conter os caracteres '@' ou '#'"))

    try:
        django_validate_email(username_clean)
    except ValidationError:
            # não é e-mail válido => OK
        pass
    else:
    # é um e-mail válido => rejeitar
        raise ValidationError(_('O nome de usuário não pode ser um e‑mail'))
    
    # Verifica se o nome de usuário é muito curto
    if len(username_clean) < 6:
        raise ValidationError(
            _('O nome de usuário deve ter pelo menos 6 caracteres'))

    # Verifica se o nome de usuário é muito longo
    if len(username_clean) > 25:
        raise ValidationError(
            _('O nome de usuário deve ter no máximo 25 caracteres'))

    qs = User.objects.filter(username__iexact=username_clean)
    if exclude_pk:
        # Quando estamos editando o perfil, ignorar o próprio usuário na checagem
        qs = qs.exclude(pk=exclude_pk)
    if qs.exists():
        raise ValidationError(
            _('%(username)s is already in use'),
            params={'username': username_clean},
        )
    return username_clean

def validate_email(email, exclude_pk=None):
    """
    Validador customizado para verificar e-mails duplicados e domínios permitidos.
    """
    # Valida o formato do e-mail usando o validador padrão do Django
    if email is None:
        raise ValidationError(_('E-mail inválido'))
    email_clean = email.strip()

    try:
        django_validate_email(email_clean)
    except ValidationError:
        raise ValidationError('O e-mail fornecido não é válido.')
    except Exception:
        logger.exeception("Erro inesperado ao validar email")

    # Verifica se o domínio está na lista permitida
    allowed_domains = ['gmail.com', 'icloud.com',
                       'hotmail.com', 'outlook.com', 'yahoo.com']
    # Extrai o domínio e padroniza para minúsculas
    domain = email.split('@')[-1].lower()
    if domain not in allowed_domains:
        raise ValidationError(_('Digite um e-mail com domínio permitido (ex: gmail.com, outlook.com, hotmail.com, icloud.com ou yahoo.com)'))

    qs = User.objects.filter(email__iexact=email_clean)
    if exclude_pk:
        # Quando estamos editando o perfil, ignorar o próprio usuário na checagem
        qs = qs.exclude(pk=exclude_pk)
    if qs.exists():
        raise ValidationError(
            _('%(email)s is already in use'),
            params={'email': email_clean},
        )
    return email_clean
