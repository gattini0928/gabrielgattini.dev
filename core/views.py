from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, NoReverseMatch
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as django_logout
from django.utils.translation import activate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _
from .forms import *
from .models import *
from django.contrib.auth import update_session_auth_hash
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
import os
from dotenv import load_dotenv
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.template.loader import render_to_string
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import IntegrityError, transaction
from threading import Thread
from .utils.emails.emails import send_email_async
from .utils.regex_content.normalize import normalize_text_for_form
from .utils.ratelimit_ip import key_ip_or_session, key_user_or_ip
from .utils.emails.email_mask import mask_email
from .utils.ratelimit_helper import *
from django_ratelimit.decorators import ratelimit
import uuid
from django.core.cache import cache
from django.views.decorators.http import require_GET
from .decorators import anonymous_required
import logging
import sentry_sdk
from ipware import get_client_ip
from .utils.logs_sentry.log_sentry import log_sentry
from .utils.client_ip.get_client_ip import _get_ip_for_log
from .utils.logging_utils import sanitize_for_log
from core.utils.redis_decorator.cache_decorators import cache_project_page_safe
from types import SimpleNamespace
from .tasks import send_email_task
from .utils.emails.emails import send_email_async_thread

logger = logging.getLogger(__name__)
load_dotenv()

def test_email(request):
    send_mail(
        "Teste",
        "Corpo do email",
        settings.DEFAULT_FROM_EMAIL,
        ["teste1233@gmail.com"],
        fail_silently=False,
    )
    return HttpResponse("ok")

def homepage(request):
    logger.info(
        "HOME DEBUG - user=%s, is_auth=%s, session_key=%s",
        getattr(request.user, "username", None),
        request.user.is_authenticated,
        request.session.session_key,
    )
    activate(request.LANGUAGE_CODE)
    # Passando todos projetos para context
    projects = Project.objects.all()
    user_notifications = []
    if request.user.is_authenticated:
        # Passar notificações pro contexto, 'if notifications' para habilitar modal
        # e adicionar animação na ícone de sino 
        user_notifications = Notification.objects.filter(usernotification__user=request.user, usernotification__seen=False).order_by("-created_at")
    return render(request, 'core/pages/homepage.html', 
        {'projects':projects, "notifications":user_notifications})

@require_POST
@login_required
def mark_notifications_as_seen(request):
    activate(request.LANGUAGE_CODE)
    # Notificações não vistas
    qs = UserNotification.objects.filter(user=request.user, seen=False)
    # Ao clicar no botão de sino, automaticamente faz um post marcando
    # campo de visto como True, desabilitando modal
    updated_count = qs.update(seen=True)
    logger.info(
    "Notificações marcadas como vistas",
    extra={
        "user": request.user.pk,
        "username_masked": mask_username(request.user.username),
        "marked_count": updated_count,
        "ip": _get_ip_for_log(request),
        "path": getattr(request, "path", None),
    }
    )
    try:
        sentry_sdk.add_breadcrumb(
            category="notification",
            message="mark_notifications_as_seen",
            level="info",
            data={
                "user_id": request.user.pk,
                "marked_count": updated_count,
                "path": getattr(request, "path", None),
            },
        )
    except Exception:
        logger.debug("Falha ao adicionar breadcrumb (não crítico)")
    return JsonResponse({'success': True})

@require_GET
@login_required
def keepalive(request):
    # Função de modal de auto logout, se 'Continuar Sessão' for clicado
    # faz um post que permite o usuário continuar logado
    return JsonResponse({'ok': True})

def social_start(request, provider):
    """
    Chamado quando o usuário clica no botão 'Login com Google' (ou outro provider).
    Guarda na sessão de onde veio (origin) e o next_page, depois inicia o allauth.
    """

    request.session.pop('social_created', None)
    request.session.pop('social_connected_existing', None)

    origin = request.GET.get('origin')  # "login" ou "signup" — href do button
    next_page = request.GET.get('next_page')

    if origin:
        request.session['social_origin'] = origin
    if next_page:
        request.session['social_next'] = next_page

    logger.info(
        "social_start",
        extra={"provider": provider.lower(), "origin": origin, "next_page": next_page}
    )
    sentry_sdk.add_breadcrumb(
        category="auth",
        message="social_start",
        level="info",
        data={"provider": provider.lower(), "origin": origin}
    )
    # Tenta o nome específico do provider (esperado: google_login)
    try:
        logger.info("Redirecionando para o provider específico de login", extra={"provider":
            provider.lower()})
        
        sentry_sdk.add_breadcrumb(
            category="auth", 
                message="redirect_provider_login",
                level='info', 
                data={"provider":provider.lower()})
        
        return redirect(reverse(f"{provider.lower()}_login"))
    except NoReverseMatch as e:
        logger.exception("NoReverseMatch para o provider especifico de login")
        sentry_sdk.capture_message(e)
        try:
            logger.info("Tentativa para socialaccount_login", extra={"provider":
                provider.lower()})
            sentry_sdk.add_breadcrumb(
                category="auth",
                message="redirect_socialaccount_login_fallback",
                level="info",
                data={"provider": provider.lower()}
            )
            return redirect(reverse('socialaccount_login', args=[provider]))
        except NoReverseMatch as e2:
            logger.exception("NoReverseMatch para o fallback socialaccount_login")
            sentry_sdk.capture_message(e2)

            logger.info("Último fallback para accounts URL", extra={"provider":
                        provider.lower()})
            return redirect(f"/accounts/{provider.lower()}/login/")

def social_redirect(request):
    """
    LOGIN_REDIRECT_URL deve apontar para esta view.
    Ela decide qual mensagem mostrar (signup vs login) e envia o usuário para
    a página correta com ?next_page=... para o JS do template redirecionar depois.
    """
    session_key = request.session.session_key or ""
    masked_sk = session_key[-6:] if session_key else ""

    logger.info(
        "social_redirect entry",
        extra={
            "session_key_suffix": masked_sk,
            "cookies_count": len(request.COOKIES)
        }
    )

    sentry_sdk.add_breadcrumb(
        category="auth",
        message="social_redirect_entry",
        level="info",
        data={
            "cookies_count": len(request.COOKIES),
            # só insere as chaves que interessam (não todo o dict da sessão)
            "maybe_social_keys": [k for k in ("social_created", "social_origin", "social_next") if k in request.session]
        }
    )
    
    # Armazenando se foi de signup ou login, origem e a próxim a página
    social_created = request.session.pop('social_created', False)
    origin = request.session.pop('social_origin', None) 
    next_page = request.session.pop('social_next', None) or reverse('core:homepage')

    # Decide mensagem (se social_created True -> signup message; caso contrário login)
    target_view = 'core:signup' if social_created else 'core:login'

    logger.info(
        "social_redirect decision",
        extra={
            "social_created": bool(social_created),
            "origin": origin,
            "target_view": target_view,
            "next_page": next_page
        }
    )
    sentry_sdk.add_breadcrumb(
        category="auth",
        message="social_redirect_decision",
        level="info",
        data={"social_created": bool(social_created), "origin": origin}
    )

    # Redireciona para a página escolhida e inclui next_page na querystring
    return redirect(f"{reverse(target_view)}?next_page={next_page}&from_auth=1")


# anonymous_required para caso estiver logado não permitir volta para login
# ratelimit: limita a 5 tentativas de cadastro por IP/sessão a cada 30min
@anonymous_required(redirect_to="core:homepage", session_flag="from_auth")
@ratelimit(key=key_ip_or_session, rate='5/30m', method='POST', block=False)
def login(request):
    activate(request.LANGUAGE_CODE)   
    login_form = LoginForm(request.POST or None, request=request)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session, "login")
        messages.error(request, _('Você tentou fazer login muitas vezes, tente novamente após 30 minutos'))
        return render(request, 'core/pages/login.html', {'login_form': login_form, 'next_page':request.GET.get('next_page')})
    if request.method == "POST":
        if login_form.is_valid():
            user = login_form.get_user()
            remember_me = login_form.cleaned_data.get('remember_me')
            # backend customizado para login com username ou email
            user.backend = 'core.backends.EmailOrUsernameModelBackend'
            auth_login(request,user)
            if remember_me:
                request.session.set_expiry(1209600)
            else:
                request.session.set_expiry(0)
            messages.success(request, _(
                    '@%(username)s logado com sucesso, bem vindo ao site!') % {'username': user.username})
            request.session['from_auth'] = True
            return redirect(f"{reverse('core:login')}?next_page={reverse('core:homepage')}") # &from_auth=1
    return render(request, 'core/pages/login.html', {'login_form':login_form, 'next_page': request.GET.get('next_page')}) 

# anonymous_required para caso estiver logado não permitir volta para login
# ratelimit: limita a 3 tentativas de cadastro por IP/sessão a cada 1 hora
@anonymous_required(redirect_to="core:homepage", session_flag="from_auth")
@ratelimit(key=key_ip_or_session, rate='3/h', method='POST', block=False)
def signup(request):
    signup_errors = {}
    signup_form = SignUpForm(request.POST or None, request=request)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session, "signup")
        messages.error(request, _('Você tentou criar muitas contas, tente novamente após 1 hora'))
        return render(request, 'core/pages/signup.html', {'signup_form':signup_form,
        'signup_errors':signup_errors, 'next_page': request.GET.get('next_page')})
    if request.method == "POST":
        if signup_form.is_valid():
            user = signup_form.save()
            user.backend = 'core.backends.EmailOrUsernameModelBackend'  
            auth_login(request, user)
            messages.success(request, _(
                '@%(username)s cadastrado com sucesso, bem vindo ao site!') % {'username': user.username})
            request.session['from_auth'] = True 
            # Mensagem de bem-vindo ao usuário
            try:
                message = render_to_string('core/emails/welcome.html', {
                'user': user,
                'site_link' : request.build_absolute_uri(reverse('core:homepage'))})
                subject = _("Bem-Vindo")
                email = user.email
                send_email_task.delay(subject, message, email)
            except Exception as e:
                logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
                # Caso Celery falhe use Thread
                send_email_async_thread(subject, message, email)
            return redirect(f"{reverse('core:signup')}?next_page={reverse('core:homepage')}") # &from_auth=1
        else:
            signup_errors = signup_form.errors
    return render(request, 'core/pages/signup.html', {'signup_form':signup_form,
        'signup_errors':signup_errors, 'next_page': request.GET.get('next_page')})

# ratelimit: limita a 3 tentativas de troca de senha por IP/sessão a cada 1 hora
@ratelimit(key=key_ip_or_session, rate='3/h', method='POST', block=False)
def forgot_password(request):
    activate(request.LANGUAGE_CODE)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session, "forgot_password")
        messages.error(_("Você solicitou a troca de senha muitas vezes, tente novamente mais tarde"))
        return render(request, 'core/forms/forgot_password.html')
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        user = User.objects.filter(email=email).first()
        if user:
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            link = request.build_absolute_uri(
                reverse('core:reset_password', kwargs={
                        'uidb64': uid, 'token': token})
            )
            message = render_to_string('core/emails/reset_email.html', {
                'user': user,
                'link': link
            })
            subject = _('Redefinição de Senha')
            # Se por algum motivo falhar em criar token, uid e link,recria
            if not all([token, uid, link]):
                try:
                    token = default_token_generator.make_token(user)
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    link = request.build_absolute_uri(
                        reverse('core:reset_password', kwargs={'uidb64': uid, 'token': token})
                    )

                    if all([token, uid, link]):
                        try:
                            message = render_to_string('core/emails/reset_email.html', {
                                'user': user,
                                'link': link
                            })
                            subject = _('Redefinição de Senha')
                            send_email_task.delay(subject,message, [user.email])
                        except Exception as e:
                            logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
                            send_email_async_thread(subject, message, user.email)

                        logger.info("Reenvio de e-mail de redefinição de senha realizado com sucesso user_id=%s", user.pk)
                        sentry_sdk.add_breadcrumb(
                            category="token",
                            message="success_token",
                            level="info",
                            data={
                                "user_id": user.pk,
                                "email_masked": mask_email(user.email) if user.email else None,
                                "path": getattr(request, "path", None),
                            }
                        )

                        messages.success(
                            request,
                            _("Link para redefinição de senha reenviado para %(email)s") % {"email": user.email}
                        )
                        return redirect("core:forgot_password")
                    else:
                        logger.error("Erro ao gerar token/link (segunda tentativa) para email=%s user_id=%s", mask_email(user.email), user.pk)
                        sentry_sdk.capture_message(
                            "Erro persistente ao gerar token/link para recuperação de senha",
                            level="error",
                            extra={"user_id": user.pk, "email_masked": mask_email(user.email) if user.email else None,
                                   "path":getattr(request, "path", None)}
                        )
                        messages.error(request, _("Não foi possível gerar o link de recuperação. Tente novamente mais tarde"))
                        return redirect("core:forgot_password")
                except Exception as exc:
                    logger.exception("Exceção ao regenerar/enviar reset para user_id=%s", user.pk)
                    sentry_sdk.capture_exception(exc)
                    messages.error(request, _("Erro interno ao processar sua solicitação. Tente novamente mais tarde"))
                    return redirect("core:forgot_password")
            try:
                send_email_task.delay(subject, message, user.email)
            except Exception as e:
                logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
                send_email_async_thread(subject, message, user.email)
            logger.info("Envio de redefinição de senha realizado com sucesso user_id=%s", user.pk)
            sentry_sdk.add_breadcrumb(
                category="token",
                message="success_token",
                level="info",
                data={
                    "user_id": user.pk,
                    "email_masked": mask_email(user.email) if user.email else None,
                    "path": getattr(request, "path", None),
                    }
                )
            messages.success(request,_("Link para redefinição de senha enviado para %(email)s") % {"email": email})
            return redirect("core:forgot_password")
        else:
            messages.error(request, _("Nenhum usuário com este email"))
            return redirect("core:forgot_password")
    return render(request, 'core/forms/forgot_password.html')

# ratelimit: limita a 3 tentativas de redefinição de senha por IP/sessão a cada 1 hora
@ratelimit(key=key_ip_or_session, rate='3/h', method='POST', block=False)
def reset_password(request, uidb64, token):
    activate(request.LANGUAGE_CODE)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session, "reset_password")
        messages.error(_("Você tentou a trocar sua senha muitas vezes, tente novamente mais tarde"))
        return render(request, 'core/forms/reset_password.html', {"form_errors":form_errors, "form":form})
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        form_errors = {}
        PASSWORD_CHANGE_BLOCK_DAYS = 14
        if request.method == "POST":
            form = ResetPasswordForm(request.POST, user=user)
            if form.is_valid():
                # Verificando campo de last_password_change para tempo de senha
                if user.last_password_change:
                    elapsed = timezone.now() - user.last_password_change
                    if elapsed < timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS):
                        # Montando menssage de block de senha de 14 dias
                        remaining = timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS) - elapsed
                        days = remaining.days
                        hours = remaining.seconds // 3600
                        messages.error(request, 
                            _("Você só poderá alterar a senha novamente em %(days)d dias e %(hours)d horas") 
                            % {"days": days, "hours": hours}
                        )
                        return render(request, 'core/forms/reset_password.html', {"form_errors": form_errors, "form": form})
                user.set_password(form.cleaned_data["password"])
                # Zerando tempo de alteração de senha
                user.last_password_change = timezone.now()
                user.save()
                logger.info("Usuário %s atualizou a senha com sucesso!", mask_username(user.username))
                sentry_sdk.add_breadcrumb(
                    category="reset_password",
                    message="user_reset_password",
                    level="info",
                    data={"user": mask_username(user.username)}
                )
                messages.success(request, _("Senha atualizada com sucesso"))
                return redirect('core:password_reseted')
            else:
                form_errors = form.errors
        else:
            form = ResetPasswordForm(user=user)
        return render(request, 'core/forms/reset_password.html', {"form_errors":form_errors, "form":form})
    return render(request, 'core/forms/invalid_token.html')

def password_reseted(request):
    return render(request, "core/forms/password_reseted.html")

# cache_project_page_safe: com cache para carregamento otimizado
# ratelimit: limita a 5 tentativas de feedback por IP/sessão a cada 1 hora
@cache_project_page_safe(timeout=60*60)
@ratelimit(key=key_ip_or_session, rate='5/h', method='POST', block=False)
def project(request, project_id, slug):
    activate(request.LANGUAGE_CODE)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session, "project", is_project_view=True, project_id=project_id)
        messages.error(_("Você enviou muitos feedbacks de uma vez. Tente novamente mais tarde"))
        return redirect("core:project", project_id=project_id, slug=slug)
    # Aqui uso do método da classe para incluir o slug traduzido
    # basicamente um get_object_or_404
    project = Project.get_by_id_and_lang_slug(project_id, slug)
    first_error = None
    feedback_form = FeedbackProjectForm()
    form_errors = {}
    if request.method == "POST":
        # Trava de 3 tentativas por 1 hora por projeto específico
        ip = get_client_ip(request)
        key = f"fb_rate_{ip}_{project.id}"
        limit = 3
        window = 60 * 60
        count = cache.get(key,0)
        if count >= limit:
            messages.error(request, _("Muitas tentativas deste IP, Tente novamente mais tarde."))
            return redirect("core:project", project_id=project_id, slug=slug)

        # Garantindo que rating seja sempre um string numeral invés de None
        rating_value = request.POST.get('rating', "0") or "0"
        post_data = request.POST.copy()
        post_data['rating'] = rating_value

        if 'content' in post_data:
            post_data["content"] = normalize_text_for_form(post_data.get("content", ""))

        feedback_form = FeedbackProjectForm(post_data)
        if feedback_form.is_valid():
            visitor_id = request.COOKIES.get('visitor_id')

            if request.user.is_authenticated:
                # Trava estilizada para tentativa repetida de feedback para
                # o projeto
                if Feedback.objects.filter(user=request.user, project=project).exists():
                    messages.error(request, _("Você já enviou um feedback para este projeto"))
                    return redirect('core:project', project_id=project_id, slug=slug)
            else:
                # Trava estilizada para tentativa repetida de feedback para
                # o projeto
                if visitor_id and Feedback.objects.filter(anon_uuid=visitor_id, project=project).exists():
                    messages.error(request, _("Você já enviou um feedback para este projeto"))
                    return redirect('core:project', project_id=project_id, slug=slug)

            try:
                # Bloco atômico de transação:
                # Se der algum erro de integridade (ex.: violar UniqueConstraint),
                # nenhuma alteração no banco dentro deste bloco é aplicada.
                with transaction.atomic():
                    # Cria o objeto Feedback em memória, sem salvar ainda.
                    feedback = feedback_form.save(commit=False)
                    if request.user.is_authenticated:
                        # Feedback de usuário autenticado 
                        feedback.user = request.user
                        username_for_display = request.user.username
                        context_user = request.user # usado no template de e-mail
                    else:
                        # Feedback de usuário anônimo
                        username_for_display = _("Anônimo")
                        # SimpleNamespace para simular um "user" simples no template de e-mail
                        context_user = SimpleNamespace(username=username_for_display, email='')
                        if not visitor_id:
                            # Gerando um UUID para identificar o visitante anônimo
                            visitor_id = str(uuid.uuid4())
                        feedback.anon_uuid = visitor_id

                    # Associando ao projeto atual
                    feedback.project = project
                    # Tenta salvar o feedback no banco.
                    # Se violar o UniqueConstraint (ex.: já existe feedback desse user/anon
                    # para este projeto com deleted=False), o banco levanta IntegrityError.
                    feedback.save()
                    
                    # Apenas após salvar com sucesso incrementa a contagem por IP/projeto
                    cache.set(key, count + 1, timeout=window)
                    if request.user.is_authenticated:
                        messages.success(request, _("Obrigado pelo seu feedback @%(username)s") % {"username": username_for_display})
                    logger.info(
                        "Feedback para o projeto: projeto=%s user=%s",
                        project.name_pt,
                        mask_username(request.user.username) if request.user.is_authenticated else "Anônimo"
                    )
                    sentry_sdk.add_breadcrumb(
                        category="project_feedback",
                        message="feedback_project",
                        level="info",
                        data={"user": mask_username(username_for_display) if request.user.is_authenticated else "Anônimo", "project": project.name_pt}
                    )
                    # Monta e-mail de agradecimento para o usuário (se autenticado)
                    message = render_to_string('core/emails/thanks_feedback.html', {
                        'user': context_user,
                        'site_link' : request.build_absolute_uri(
                        reverse('core:homepage'))
                        })
                    subject = _("Agradecimento pelo Feedback")
                    recipient = None
                    if request.user.is_authenticated:
                        user_email = getattr(request.user, "email", None)
                        if user_email:
                            recipient = user_email
                    if recipient:
                        try:
                            # Tentando enviar e-mail com Celery
                            send_email_task.delay(subject, message, recipient)
                        except Exception as e:
                            # Se Celery falhar, fallback com Thread
                            logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
                            sentry_sdk.add_breadcrumb(
                                category="celery",
                                message="celery_not_send",
                                level="info",
                                data={
                                    "path": getattr(request, "path", None),
                                    }
                                )
                            send_email_async_thread(subject, message, recipient)
                    else:
                        # Sem e-mail do usuário (caso anônimo ou sem e-mail)
                        logger.info("Skipping thank-you email for feedback id=%s (no recipient)", feedback.pk)
                if not request.user.is_authenticated:
                    feedback_ids = request.session.get('anon_feedback_ids', [])
                    if feedback.id not in feedback_ids:
                        feedback_ids.append(feedback.id)
                        request.session['anon_feedback_ids'] = feedback_ids
                        messages.success(request, _("Obrigado pelo seu feedback!"))
                    else:
                        logger.info("Feedback de usuário anônimo para o projeto %s", project.name_pt)
                        sentry_sdk.add_breadcrumb(
                            category="anon_project",
                            message="anon_project_feedback",
                            level="info",
                            data={"project":project.name_pt}
                        )
                subject = f"⭐ {request.user.username if request.user.is_authenticated else 'Anônimo'}"
                message = (
                    f"Novo feedback para o projeto: {project.name_translated}\n"
                    f"Nota: {feedback.rating}\n"
                    f"Feedback:\n{feedback.content}\n"
                    f"Projeto (URL): {request.build_absolute_uri(reverse('core:project', kwargs={'project_id': project.id, 'slug': project.slug_translated}))}"
                )
                recipient = os.getenv('EMAIL_HOST_USER') or settings.DEFAULT_FROM_EMAIL
                to = [recipient]
                email = EmailMultiAlternatives(subject=subject, body=message, from_email=settings.DEFAULT_FROM_EMAIL, to=to)
                t = Thread(target=send_email_async, args=(email,))
                t.daemon = True
                t.start()

            # Fallback caso aonde passe pela checagem estilizada
            except IntegrityError:
                messages.error(request, _("Você já enviou um feedback para este projeto"))
                return redirect("core:project", project_id=project_id, slug=slug)

            # prepararando redirect e set_cookie se for criado um visitor_id novo
            response = redirect("core:project", project_id=project.id, slug=project.slug_translated)
            if not request.user.is_authenticated and visitor_id:
                # cookie por 1 ano
                response.set_cookie('visitor_id', visitor_id, max_age=60*60*24*365,
                                    secure=not settings.DEBUG,
                                    httponly=True, samesite='Lax')
            return response
        else:
            for errs in feedback_form.errors.values():
                first_error = errs[0]
                break
            form_errors = feedback_form.errors
            messages.error(request, first_error or _("Formulário Inválido"))
    else:
        feedback_form = FeedbackProjectForm()

    return render(request, 'core/pages/project.html', {
        'project': project,
        'feedback_form': feedback_form,
        'LANGUAGE_CODE': request.LANGUAGE_CODE,
        'form_errors': form_errors,
        'PROJECT_PAGE_CACHE_TIMEOUT': settings.PROJECT_PAGE_CACHE_TIMEOUT,
    })

# ratelimit: limita a 5 tentativas de bug por IP/sessão a cada 1 hora
@ratelimit(key=key_ip_or_session, rate='5/h', method='POST', block=False)
def bug(request):
    activate(request.LANGUAGE_CODE)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session,"bug")
        messages.error(_("Você tentou reportar um bug muitas vezes, tente novamente mais tarde"))
        return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))
    if request.method == 'POST':
        form = BugForm(request.POST)
        if form.is_valid():
            if request.user.is_authenticated:
                # trava de envio de bug (3 dias) 2 bugs a cada - autenticado
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                bugs_count = Bug.objects.filter(
                    user=request.user,
                    created_at__gte=last_3days
                ).count()
                if bugs_count >= 2:
                    messages.error(request, _("Você já enviou 2 bugs nos últimos 3 dias"))
                    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

            else:
                # trava de envio de bug 2 bugs a cada (3 dias) - anônimo
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                bug_ids = request.session.get("anon_bug_ids", [])
                recent_bug_ids = []
                for bug_id in bug_ids:
                    try:
                        bug_obj = Bug.objects.get(id=bug_id)
                        if bug_obj.created_at >= last_3days:
                            recent_bug_ids.append(bug_id)
                    except Bug.DoesNotExist:
                        continue
                if len(recent_bug_ids) >= 2:
                    messages.error(request, _("Você já enviou 2 bugs nos últimos 3 dias"))
                    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

            bug = form.save(commit=False)
            if request.user.is_authenticated:
                bug.user = request.user
            bug.content = form.cleaned_data['content']
            bug.save()
            if not request.user.is_authenticated:
                recent_bug_ids.append(bug.id)
                request.session["anon_bug_ids"] = recent_bug_ids

            # mask para log
            preview = sanitize_for_log(bug.content, max_len=200)
            logger.info("Reporte de bug", extra={"bug_preview": preview, "bug_id": getattr(bug, "id", None)})
            sentry_sdk.add_breadcrumb(
                    category="bug_report",
                    message="bug_report",
                    level="warning",
                    data={"bug_id": getattr(bug, "id", None), "preview": preview}
                )
            # Envio de e-mail para mim
            subject = f"🐞 Novo Bug Reportado por {request.user.username if request.user.is_authenticated else 'Anônimo'}"
            content = (bug.content or '').strip()
            message = f"Descrição do Bug:\n\n{content}"
            recipient = os.getenv("EMAIL_HOST_USER") or settings.DEFAULT_FROM_EMAIL
            to = [recipient]

            email = EmailMultiAlternatives(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=to
            )
            # E-mail para mim uso Thread
            t = Thread(target=send_email_async, args=(email,))
            t.daemon = True
            t.start()
            
            if request.user.is_authenticated:
                messages.success(request, _("Obrigado @%(username)s pela ajuda, o bug foi enviado para o Gabriel e será corrigido em breve!") % {"username":request.user.username})
                try:
                    # Tentativa de envio com Celery
                    message = render_to_string('core/emails/thanks_bug.html', {
                    'user': request.user,
                    'site_link' : request.build_absolute_uri(
                    reverse('core:homepage'))
                    })
                    subject = _('Agradecimento pelo Bug Reportado')
                    to_email = request.user.email
                    send_email_task.delay(subject, message, to_email)
                except Exception as e:
                    # Fallback Thread
                    logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
                    sentry_sdk.add_breadcrumb(
                        category="celery",
                        message="celery_not_send",
                        level="info",
                        data={
                            "path": getattr(request, "path", None),
                            }
                        )
                    send_email_async_thread(subject, message, request.user.email)
            else:
                messages.success(request, _("Obrigado pela ajuda, o bug foi enviado para o Gabriel e será corrigido em breve!"))
        else:
            # Normaliza espaços em todos os campos do POST (se forem strings)
            post = {k: v.strip() if isinstance(v, str) else v for k, v in request.POST.items()}
            # Salva dados e nome do form na sessão para reconstruir depois no context processor
            request.session["form_errors"] = {"form_name": "bug", "post": post}
            # Display de apenas o primeiro erro
            first_error = None
            for errs in form.errors.values():
                first_error = errs[0]
                break
            messages.error(request, first_error or _("Formulário Inválido"))
    else:
        form = BugForm()
    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

# ratelimit: limita a 5 tentativas de bug por IP/sessão a cada 1 hora
@ratelimit(key=key_ip_or_session, rate='5/h', method='POST', block=False)
def comment(request):
    activate(request.LANGUAGE_CODE)
    if getattr(request, 'limited', False):
        log_sentry(request, key_ip_or_session,"comment")
        messages.error(_("Você tentou enviar muitos comentários, tente novamente mais tarde"))
        return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))
    if request.method != 'POST':
        return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

    form = CommentForm(request.POST)
    if not form.is_valid():
        # Normaliza espaços em todos os campos do POST (se forem strings)
        post = {k: v.strip() if isinstance(v, str) else v for k, v in request.POST.items()}
        # Salva dados e nome do form na sessão para reconstruir depois no context processor
        request.session["form_errors"] = {"form_name": "comment", "post": post}
        # Display de apenas o primeiro erro
        first_error = None
        for errs in form.errors.values():
            first_error = errs[0]
            break
        messages.error(request, first_error or _("Formulário Inválido"))
        return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

    now = timezone.now()
    last_3days = now - timedelta(days=3)

    if request.user.is_authenticated:
        comments_count = Comment.objects.filter(
            user=request.user,
            created_at__gte=last_3days
        ).count()
        # Trava de 2 comments a cada 3 dias - autenticado
        if comments_count >= 2:
            messages.error(request, _("Você enviou muitos comentários nos últimos 3 dias"))
            return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

        comment = form.save(commit=False)
        comment.user = request.user
        comment.content = form.cleaned_data['content']
        comment.save()
    else:
        # Associando visitor_id para registro e check
        visitor_id = request.COOKIES.get('visitor_id')
        if not visitor_id:
            visitor_id = str(uuid.uuid4())
        
        comments_count = Comment.objects.filter(
            anon_uuid=visitor_id,
            created_at__gte=last_3days
        ).count()
        # Trava de 2 comments a cada 3 dias - anônimo
        if comments_count >= 2:
            messages.error(request, _("Você enviou muitos comentários nos últimos 3 dias"))
            return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))
        
        comment = form.save(commit=False)
        comment.anon_uuid = visitor_id
        comment.content = form.cleaned_data["content"].strip("").replace('\r\n', '\n')
        comment.save()
        
        # salvando id para track
        comment_ids = request.session.get("anon_comment_ids", [])
        if comment.id not in comment_ids:
            comment_ids.append(comment.id)
            request.session['anon_comment_ids'] = comment_ids

    preview = sanitize_for_log(comment.content, max_len=200)
    logger.info("Comentario", extra={"comment_preview": preview, "comment_id": getattr(comment, "id", None)})
    sentry_sdk.add_breadcrumb(
            category="comment",
            message="bug_report",
            level="warning",
            data={"comment_id": getattr(comment, "id", None), "preview": preview}
        )
    subject = f"📰 Novo Comentário feito por {request.user.username if request.user.is_authenticated else 'Anônimo'}"
    message = f"Comentário:\n\n{comment.content}"
    recipient = os.getenv('EMAIL_HOST_USER') or settings.DEFAULT_FROM_EMAIL
    to = [recipient] 
    email = EmailMultiAlternatives(subject=subject, body=message, from_email=settings.DEFAULT_FROM_EMAIL, to=to)
    # Envio com Thread para mim
    t = Thread(target=send_email_async, args=(email,))
    t.daemon = True
    t.start()

    # preparar redirect e set_cookie se necessário (só para anônimos)
    response = redirect(request.META.get("HTTP_REFERER", "core:homepage"))
    if not request.user.is_authenticated:
        # set_cookie só aqui, setando visitor_id; secure conforme ambiente
        response.set_cookie("visitor_id", visitor_id, max_age=60*60*24*365,
                            httponly=True, samesite="Lax", secure=not settings.DEBUG)
        messages.success(request, _("Obrigado pelo comentário!"))
    else:
        try:
            # Envio com Celery
            messages.success(request, _("Obrigado pelo comentário @%(username)s!") % {"username": request.user.username})
            message = render_to_string('core/emails/thanks_comment.html', {
                'user': request.user,
                'site_link' : request.build_absolute_uri(
                reverse('core:homepage'))
            })
            subject = _('Agradecimento pelo Comentário')
            send_email_task.delay(subject, message, request.user.email)
        except Exception as e:
            # Fallback Thread
            logger.exception("Falha ao enfileirar no Celery. Usando Thread. Erro: %s", e)
            sentry_sdk.add_breadcrumb(
                category="celery",
                message="celery_not_send",
                level="info",
                data={
                    "path": getattr(request, "path", None),
                    }
                )
            send_email_async_thread(subject, message, request.user.email)
    return response

def profile(request):
    activate(request.LANGUAGE_CODE)
    user = request.user
    form_errors = {}
    # Setando constantes para evitar spam de trocas de infos
    PASSWORD_CHANGE_BLOCK_DAYS = 14
    USERNAME_LIMIT = 3
    USERNAME_WINDOW = 24*3600
    EMAIL_LIMIT = 2
    EMAIL_WINDOW = 24*3600
    PASSWORD_ATTEMPT_LIMIT = 3
    PASSWORD_WINDOW = 24*3600
    days_left = None

    if user.is_authenticated:
        form = ProfileForm(instance=user, request=request)
    else:
        # Template espera sempre um form, template lida com display none
        form = ProfileForm(request=request)
    if request.method == "POST":
        submitted = request.POST.get("form_type")
        if submitted == "profile":
            if not request.user.is_authenticated:
                pass
            else:
                form = ProfileForm(request.POST, instance=request.user, request=request)
                if form.is_valid():
                    new_username = request.POST.get("username")
                    new_email = request.POST.get("email")
                    new_password = request.POST.get("password")
                    if new_username and new_username != request.user.username:
                        ok = check_rate_limit_user(
                            request, request.user, "username", USERNAME_LIMIT, USERNAME_WINDOW,
                            _("Você só pode alterar o nome de usuário algumas vezes por dia")
                        )
                        if not ok:
                            return render(request, 'core/pages/profile.html', {'form': form, 'form_errors': form_errors, 'days_left': days_left})
                    if new_email and new_email != (request.user.email or ""):
                        ok = check_rate_limit_user(
                            request, request.user, "email", EMAIL_LIMIT, EMAIL_WINDOW,
                            _("Você só pode alterar o e-mail algumas vezes por dia")
                            )
                        if not ok:
                            return render(request, 'core/pages/profile.html', {'form': form, 'form_errors': form_errors, 'days_left': days_left})
                    if new_password:
                        ok = check_rate_limit_user(
                            request, request.user, "password_attempt", PASSWORD_ATTEMPT_LIMIT, PASSWORD_WINDOW,
                            _("Muitas tentativas de alteração de senha. Tente novamente mais tarde")
                        )
                        if not ok:
                            return render(request, 'core/pages/profile.html', {'form': form, 'form_errors': form_errors, 'days_left': days_left})
                        
                    user_obj = form.save(commit=False)
                    password = form.cleaned_data.get("password")
                    if password:
                        # Calcula quanto tempo passou desde a última troca de senha
                        if user_obj.last_password_change:
                            elapsed = timezone.now() - user_obj.last_password_change
                        else:
                            # Se nunca trocou senha, libera como se tivesse passado tempo suficiente
                            elapsed = timedelta(days=9999)

                        # Bloqueia alteração de senha se ainda não expirou o período mínimo
                        if elapsed < timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS):
                            remaining = timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS) - elapsed
                            days = remaining.days
                            hours = remaining.seconds // 3600
                            form.add_error("password", _("Você só poderá alterar a senha novamente em %(days)d dias e %(hours)d horas") % {"days":days, "hours":hours})
                            messages.error(request, _("Você só poderá alterar a senha novamente em %(days)d dias e %(hours)d horas") % {"days": days, "hours": hours})
                        else:
                            # Pode trocar a senha
                            user_obj.set_password(password)
                            user_obj.last_password_change = timezone.now()
                            user_obj.save()
                            update_session_auth_hash(request,user_obj)
                            messages.success(request,_("Senha Atualizada com Sucesso"))
                            return redirect("core:profile")
                    else:
                        # Nenhuma senha nova informada: só salva username/email
                        user_obj.save()
                        messages.success(request,_("Alterações feitas com sucesso"))
                        logger.info("User %s updated profile (username/email).", request.user.pk)
                        sentry_sdk.add_breadcrumb(
                                    category="auth",
                                    message="profile",
                                    level="info",
                                    data={"user_id":mask_username(user.username)})
                        logger.info("Profile change details", extra={
                            "user": request.user.pk,
                            "email_old_masked": mask_email(user.email),
                            "email_new_masked": mask_email(new_email)
                            })
                        return redirect("core:profile")
                else:
                    form_errors = form.errors    
    if request.user.is_authenticated:
        feedbacks = request.user.feedbacks.filter(deleted=False).order_by("-created_at")
        comments = request.user.comments.filter(deleted=False).order_by("-created_at")
    else:
        # Anônimo cria session para identificar feedbacks e comments 
        # na página de perfil
        feedback_ids = request.session.get("anon_feedback_ids", [])
        feedbacks = Feedback.objects.filter(id__in=feedback_ids,deleted=False) if feedback_ids else Feedback.objects.none()
        comment_ids = request.session.get("anon_comment_ids", [])
        comments = Comment.objects.filter(id__in=comment_ids, deleted=False) if comment_ids else Comment.objects.none()

    # Cálculo para display no frontend
    if request.user.is_authenticated and request.user.last_password_change and days_left is None:
        elapsed = timezone.now() - user.last_password_change
        if elapsed < timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS):
            remaining = timedelta(days=PASSWORD_CHANGE_BLOCK_DAYS) - elapsed
            days_left = remaining.days
        else:
            days_left = 0
    return render(request, 'core/pages/profile.html', {
        'feedbacks': feedbacks,
        'comments': comments,
        'form':form,
        'days_left':days_left,
        'form_errors':form_errors,
    })

# Somente usuário autenticado pode trocar a foto de perfil
@login_required
# ratelimit: limita a 5 tentativas de bug por IP/user a cada 1 hora
@ratelimit(key=key_user_or_ip, rate='5/h', method='POST', block=False)
def update_profile_picture(request):
    if getattr(request, "limited", False):
        log_sentry(request, key_user_or_ip,"update_profile_picture")
        messages.error(request, _("Você enviou imagens rápido demais. Tente novamente mais tarde"))
        return redirect("core:profile")
    if request.method == 'POST':
        # Form de upload de foto de perfil, usando arquivo de request.FILES
        form = ProfilePhotoForm(request.POST, request.FILES, instance=request.user, request=request)
        if form.is_valid():
            old = None
            # Nome da foto antiga do usuário (ex.: "profiles/old.jpg")
            old_name = getattr(request.user.profile_picture, "name", "") or None
            if old_name and not old_name.endswith("default.jpg"):
                # Ignora a foto padrão (default.jpg)
                old = old_name
            # Salva a nova foto de forma atômica no banco/storage
            with transaction.atomic():
                saved_user = form.save() # ModelForm cuida de cleaned_data + arquivo
            
            # Nome da nova foto após o save
            new_name = getattr(saved_user.profile_picture, 'name', None)
            
            # Se havia foto antiga (não default) e o arquivo realmente mudou -> tenta deletar a antiga
            if old and new_name and old != new_name:
                try:
                    storage = saved_user.profile_picture.storage
                    if hasattr(storage, 'exists'):
                        try:
                            exists = storage.exists(old)
                        except Exception:
                            exists = True # se o exists falhar, assume que existe pra tentar deletar
                    else:
                        exists = True
                    if exists:
                        storage.delete(old)
                except Exception:
                    logger.exception("Falha ao deletar imagem antiga %s", old)
            messages.success(request, _("Foto atualizada com sucesso"))
            return redirect("core:profile")
        else:
            # Erro específico no campo de foto, se existir
            err = form.errors.get("profile_picture")
            if err:
                messages.error(request, err[0])
            else:
                messages.error(request, _("Erro ao processar a imagem"))
            return redirect("core:profile")
    else:
        form = ProfilePhotoForm(instance=request.user, request=request)
    return render(request, "core/pages/profile.html", {"form":form})

# ratelimit: limita a 20 tentativas de bug por IP/sessão a cada 1 hora
@ratelimit(key=key_ip_or_session, rate='20/h', method='POST', block=False)
def update_feedback(request, feedback_id):
    if getattr(request, "limited", False):
        log_sentry(request, key_ip_or_session,"update_feedback")
        messages.error(request, _("Você está editando feedbacks rápido demais. Tente novamente mais tarde"))
        return redirect("core:profile")
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    feedback_form = FeedbackProjectForm()
    if request.method != "POST":
        return redirect("core:profile")
    # Evitando mudança de feedback por usuários que não são donos da conta
    # ou sessão
    allowed = False
    if request.user.is_authenticated and feedback.user_id == request.user.id:
        allowed = True
    else:
        visitor_id = request.COOKIES.get("visitor_id")
        if visitor_id and feedback.anon_uuid == visitor_id:
            allowed = True
    if not allowed:
        messages.error(request, _("Você não tem permissão para editar este feedback"))
        return redirect("core:profile")

    post_data = request.POST.copy()
    # Normalizando para injetar no form
    post_data['content'] = normalize_text_for_form(post_data.get("content", ""))

    feedback_form = FeedbackProjectForm(post_data, instance=feedback)
    if feedback_form.is_valid():
        feedback_form.save()
        messages.success(request, _("Feedback atualizado com sucesso"))
    else:
        first_error = None
        for errs in feedback_form.errors.values():
            first_error = errs[0]
            break
        messages.error(request, first_error or _("Formulário inválido"))

    return redirect("core:profile")

def delete_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method == "POST":
        allowed = False
        if request.user.is_authenticated and feedback.user_id == request.user.id:
            allowed = True
        else:
            visitor_id = request.COOKIES.get("visitor_id")
            if visitor_id and feedback.anon_uuid == visitor_id:
                allowed = True
        if not allowed:
            messages.error(request, _("Você não tem permissão para deletar feedback"))
            return redirect("core:profile")
        
        # Tirando do frontend porém persistindo no backend
        # Usuário ainda deu 1 feedback para o projeto
        feedback.deleted = True
        feedback.save()

        if not request.user.is_authenticated:
            feedbacks_ids = request.session.get("anon_feedback_ids", [])
            if feedback.id in feedbacks_ids:
                feedbacks_ids.remove(feedback.id)
                request.session["anon_feedback_ids"] = feedbacks_ids
        messages.success(request, _('Feedback removido com sucesso'))
    return redirect("core:profile")

@ratelimit(key=key_ip_or_session, rate="20/h", method="POST", block=False)
def update_comment(request, comment_id):
    if getattr(request, "limited", False):
        log_sentry(request, key_ip_or_session,"update_comment")
        messages.error(request, _("Você está editando comentarios rápido demais. Tente novamente mais tarde"))
        return redirect("core:profile")
    comment = get_object_or_404(Comment, pk=comment_id)
    if request.method != "POST":
        return redirect("core:profile")
    # Evitando mudança de comentário por usuários que não são donos da conta
    # ou sessão
    allowed = False
    if request.user.is_authenticated and comment.user_id == request.user.id:
            allowed = True
    else:
        visitor_id = request.COOKIES.get("visitor_id")
        if visitor_id and comment.anon_uuid == visitor_id:
            allowed = True
    if not allowed:
        messages.error(request,_("Você não tem permissão para editar este comentário"))
        return redirect("core:profile")

    post_data = request.POST.copy()
    # Normalizando para injetar no form
    post_data["content"] = normalize_text_for_form(post_data.get("content",""))
    comment_form = CommentForm(post_data, instance=comment)
    if comment_form.is_valid():
        comment_form.save()
        messages.success(request, _('Comentário atualizado com sucesso'))
        return redirect("core:profile")
    else:
        first_error = None
        for errs in comment_form.errors.values():
            first_error = errs[0]
            break
        messages.error(request, first_error or _("Formulário Inválido"))
    return redirect("core:profile")

def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    if request.method == "POST":
        allowed = False
        if request.user.is_authenticated and comment.user_id == request.user.id:
            allowed = True
        else:
            visitor_id = request.COOKIES.get('visitor_id')
            if visitor_id and comment.anon_uuid == visitor_id:
                allowed = True
        if not allowed:
            messages.error(request, _("Você não tem permissão para deletar comentário"))
            return redirect("core:profile")
        
        comment.deleted = True
        comment.save()

        if not request.user.is_authenticated:
            comments_ids = request.session.get("anon_comment_ids", [])
            if comment.id in comments_ids:
                comments_ids.remove(comment.id)
                request.session["anon_comment_ids"] = comments_ids
        messages.success(request, _('Comentário removido com sucesso'))
    return redirect("core:profile")

@login_required
def logout(request):
    user = request.user
    django_logout(request)
    messages.info(request, _('%(username)s você foi deslogado com sucesso')
                      % {'username': user.username})
    logger.info(f"Usuário user={mask_username(user.username)} deslogado")
    return redirect("core:login")

def custom_404(request, exception):
    return render(request, "404.html", status=404)

def custom_403(request, exception):
    return render(request, "403.html", status=403)

def custom_400(request, exception):
    return render(request, "400.html", status=400)

def custom_500(request):
    return render(request, "500.html", status=500)

def debug_ip(request):
    data = {
        "REMOTE_ADDR": request.META.get("REMOTE_ADDR"),
        "X_FORWARDED_FOR": request.META.get("HTTP_X_FORWARDED_FOR"),
        "X_REAL_IP": request.META.get("HTTP_X_REAL_IP"),
        "CF_CONNECTING_IP": request.META.get("HTTP_CF_CONNECTING_IP"),
    }
    print("HELLO FUCKING WORLD!!!")
    return JsonResponse(data)

