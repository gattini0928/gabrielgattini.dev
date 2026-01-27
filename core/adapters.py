from allauth.account.adapter import DefaultAccountAdapter
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp
from django.shortcuts import resolve_url
from django.conf import settings
from django.core.cache import cache
from allauth.exceptions import ImmediateHttpResponse
from allauth.account.forms import LoginForm as AllAuthLoginForm
from django.utils.translation import gettext as _
from django.shortcuts import render
from ipware import get_client_ip
import sentry_sdk
import logging
from django.contrib import messages
from django.contrib.auth import get_user_model
import traceback
User = get_user_model()

logger = logging.getLogger(__name__)

class CustomAccountAdapter(DefaultAccountAdapter):
    def get_signup_redirect_url(self, request):
        """
        Redireciona após signup social.
            Usa LOGIN_REDIRECT_URL (ou '/' como fallback) para evitar NoReverseMatch.
        """
        return resolve_url(getattr(settings, "LOGIN_REDIRECT_URL", "/"))

class SocialAccountAdapter(DefaultSocialAccountAdapter):
    def get_app(self, request, provider, client_id=None):
        qs = SocialApp.objects.filter(provider=provider)
        app = qs.order_by("id").first()
        if not app:
            return super().get_app(request, provider, client_id=client_id)
        return app
    def pre_social_login(self, request, sociallogin):
        try:
            ip, _ = get_client_ip(request)
            if ip:
                rl_key = f"rl:social:ip:{ip}"
            else:
                if not request.session.session_key:
                    request.session.save()
                rl_key = f"rl:social:session:{request.session.session_key}"

                RL_LIMIT = 5        # tentativas permitidas
                RL_WINDOW = 30 * 60  # janela em segundos (30 minutos)

                # tenta criar a chave; se já existir, incrementa
                added = cache.add(rl_key, 1, timeout=RL_WINDOW)
                if not added:
                    try:
                        count = cache.incr(rl_key)
                    except Exception:
                        # caso o backend não suporte incr, recupera+seta manualmente (fallback seguro)
                        count = cache.get(rl_key, 0) + 1
                        cache.set(rl_key, count, timeout=RL_WINDOW)
                else:
                    count = 1

                if count > RL_LIMIT:
                    logger.warning("Rate limit excedido para social login", extra={"key": rl_key, "ip": ip})
                    sentry_sdk.capture_message("Rate limit excedido: social login", level="warning")
                    messages.error(request, _("Você tentou fazer login muitas vezes, tente novamente após 30 minutos"))
                    login_form = AllAuthLoginForm()
                    raise ImmediateHttpResponse(render(request, 'core/pages/login.html', 
                                    {'login_form': login_form, 'next_page': request.GET.get('next_page')}))

                provider = getattr(sociallogin.account, "provider", None)
                uid = getattr(sociallogin.account, "uid", None)
                email = sociallogin.account.extra_data.get("email")

                if not email:
                    return

                # Se existir usuário com esse email, conecta o social a esse user
                if not sociallogin.is_existing:
                    existing_user = User.objects.filter(email=email).first()
                    if existing_user:
                        sociallogin.connect(request, existing_user)
                        # sinaliza que fizemos um connect (não é criação)
                        request.session['social_connected_existing'] = True

                # Se já existed, garante email_verified
                if sociallogin.is_existing:
                    user = sociallogin.user
                    email_address, _ = EmailAddress.objects.get_or_create(user=user, email=email)
                    if not email_address.verified:
                        email_address.verified = True
                        email_address.save()
        except Exception as e:
            traceback.print_exc()
            raise

    def save_user(self, request, sociallogin, form=None):
        try:
            provider = getattr(sociallogin.account, "provider", None)
            uid = getattr(sociallogin.account, "uid", None)

            # checar se já existia um SocialAccount com esse provider/uid antes de salvar
            existed_before = False
            if provider and uid:
                existed_before = SocialAccount.objects.filter(provider=provider, uid=uid).exists()

            connected_existing = request.session.pop('social_connected_existing', False)

            # chama comportamento padrão que cria/associa usuário e socialaccount
            user = super().save_user(request, sociallogin, form)

            # checa se passou a existir um SocialAccount com esse provider/uid depois de salvar
            existed_after = False
            if provider and uid:
                existed_after = SocialAccount.objects.filter(provider=provider, uid=uid).exists()

            # consideramos criação real se NÃO existia antes e PASSOU a existir depois
            created_now = (not existed_before) and existed_after and (not connected_existing)

            if created_now:
                request.session['social_created'] = True

            # garante email verificado
            email = user.email
            if email:
                email_address, _ = EmailAddress.objects.get_or_create(user=user, email=email)
                if not email_address.verified:
                    email_address.verified = True
                    email_address.save()

            return user
        except Exception as e:
            traceback.print_exc()
            raise