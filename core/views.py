from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.contrib.auth import login as auth_login
from django.contrib.auth import authenticate
from django.contrib.auth import logout as django_logout
from django.shortcuts import get_object_or_404
from django.utils.translation import activate, get_language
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
from django.utils.html import strip_tags
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import IntegrityError
from django.http import HttpResponse
from threading import Thread
from .utils.emails.emails import send_email_async

load_dotenv()

def homepage(request):
    activate(request.LANGUAGE_CODE)
    projects = Project.objects.all()
    user_notifications = []
    if request.user.is_authenticated:
        user_notifications = Notification.objects.filter(usernotification__user=request.user, usernotification__seen=False).order_by("-created_at")
    return render(request, 'core/pages/homepage.html', {'projects':projects, "notifications":user_notifications, 'bug_form': BugForm(),
        'comment_form': CommentForm(),})

@require_POST
@login_required
def mark_notifications_as_seen(request):
    activate(request.LANGUAGE_CODE)
    UserNotification.objects.filter(user=request.user, seen=False).update(seen=True)
    return JsonResponse({'success': True})

def social_login_redirect(request):
    return render(request, 'core/pages/forms.html', {'next_page': reverse('core:homepage')})

def login_and_signup(request):
    activate(request.LANGUAGE_CODE)
    signup_errors = {}
    form_errors = {}
    temp_username = ''
    temp_email = ''
    form_type = ''
    if request.method == 'POST':
        form_type = request.POST.get('form-type', '').lower()
        if form_type == 'login':
            form = LoginForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password')
                remember_me = form.cleaned_data.get('remember_me')
                user = authenticate(request, username=username, password=password)
                if user is not None:
                    if remember_me:
                        request.session.set_expiry(1209600)
                    else:
                        request.session.set_expiry(0)
                    user.backend = 'core.backends.EmailOrUsernameModelBackend'
                    auth_login(request, user)
                    messages.success(request, _(
                        '@%(username)s logado com sucesso, bem vindo ao site!') % {'username': user.username})
                    return render(request, 'core/pages/forms.html', {
                                    'next_page': reverse('core:homepage')})
                else:
                    form_errors = {'__all__': [_('Usuário ou senha inválidos')]}
                return render(request, 'core/pages/forms.html',{'form':form ,'form_errors':form_errors})

        if form_type == 'signup':
            form = SignUpForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.set_password(form.cleaned_data['password'])
                user.save()
                user.backend = 'core.backends.EmailOrUsernameModelBackend'  
                auth_login(request, user)
                messages.success(request, _(
                        '@%(username)s cadastrado com sucesso, bem vindo ao site!') % {'username': user.username})
                return render(request, 'core/pages/forms.html', {'next_page': reverse('core:homepage')})
            else:
                signup_errors = form.errors
                temp_username = request.POST.get('create-account-username', '')
                temp_email = request.POST.get('create-account-email', '')
                return render(request, 'core/pages/forms.html', {
                        'form': form,
                        'signup_errors': signup_errors,
                        'temp_username': temp_username,
                        'temp_email': temp_email
                    })
    context = {'form_type': form_type,'bug_form': BugForm(),
        'comment_form': CommentForm(), }
    return render(request, 'core/pages/forms.html', context)        

def update_profile_picture(request):
    if request.method == 'POST':
        if 'photo' in request.FILES:
            user = request.user
            user.profile_picture = request.FILES['photo']
            user.save()
    return redirect('core:profile')

def forgot_password(request):
    activate(request.LANGUAGE_CODE)
    if request.method == 'POST':
        email = request.POST.get('email')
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
            text_content = strip_tags(message)
            email_content = EmailMultiAlternatives(
                'Redefinição de Senha', text_content, settings.DEFAULT_FROM_EMAIL, [user.email])
            email_content.attach_alternative(message, 'text/html')
            t = Thread(target=send_email_async, args=(email_content,))
            t.start()
            messages.success(request,_("Link para redefinição de senha enviado para %(email)s") % {"email": email})
            return redirect("core:forgot_password")
        else:
            messages.error(request, _("Nenhum usuário com este email"))
            return redirect("core:forgot_password")
    return render(request, 'core/forms/forgot_password.html')

def reset_password(request, uidb64, token):
    activate(request.LANGUAGE_CODE)
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        form_errors = {}
        if request.method == "POST":
            form = ResetPasswordForm(request.POST)
            if form.is_valid():
                user.set_password(form.cleaned_data["password"])
                user.save()
                return redirect('core:password_reseted')
            else:
                form_errors = form.errors
        return render(request, 'core/forms/reset_password.html', {"form_errors":form_errors})
    return render(request, 'core/forms/invalid_token.html')

def password_reseted(request):
    return render(request, "core/forms/password_reseted.html")

#Implementar Cache
def project(request, project_id, slug):
    activate(request.LANGUAGE_CODE)
    project = Project.get_by_id_and_lang_slug(project_id, slug)
    form_errors = {}
    if request.method == "POST":
        rating_value = request.POST.get('rating', "0")
        if rating_value == "":
            rating_value = 0
        post_data = request.POST.copy()
        post_data['rating'] = rating_value

        form = FeedbackProjectForm(post_data)
        if form.is_valid():
            try:
                feedback = form.save(commit=False)
                if request.user.is_authenticated:
                    feedback.user = request.user
                feedback.project = project
                feedback.save()

                # Salva ID do feedback na sessão para anônimos
                feedback_ids = request.session.get("anon_feedback_ids", [])
                feedback_ids.append(feedback.id)
                request.session["anon_feedback_ids"] = feedback_ids

                if request.user.is_authenticated:
                    messages.success(request, _("Obrigado pelo seu feedback @%(username)s") % {"username":request.user.username})
                else:
                    messages.success(request, _("Obrigado pelo seu feedback!"))
                
                subject= f"⭐ {request.user.username if request.user.is_authenticated else 'Anônimo'}"
                message = (
                f"Novo feedback para o projeto: {project.name_translated}\n"
                f"Nota: {feedback.rating}\n"
                f"Feedback:\n{feedback.content}\n"
                f"Projeto (URL): {request.build_absolute_uri(reverse('core:project', kwargs={'project_id': project.id, 'slug': project.slug_translated}))}")
                recipient = os.getenv('EMAIL_HOST_USER') or settings.DEFAULT_FROM_EMAIL
                to = [recipient]
                email = EmailMultiAlternatives(subject=subject,body=message,from_email=settings.DEFAULT_FROM_EMAIL, to=to)
                t = Thread(target=send_email_async, args=(email,))
                t.daemon = True
                t.start()
            # Conectado com o models.py, usuário só pode ter 1 feedback por projeto
            except IntegrityError:
                messages.error(request, _('Você já enviou um feedback para este projeto'))
                return redirect("core:project", project_id=project_id, slug=slug)
            return redirect('core:project', project_id=project.id, slug=project.slug_translated)
        else:
            form_errors = form.errors
    else:
        form = FeedbackProjectForm()
    return render(request, 'core/pages/project.html', {
        'project': project,
        'bug_form': BugForm(),
        'comment_form': CommentForm(),
        'feedback_form': form,
        'LANGUAGE_CODE': request.LANGUAGE_CODE,
        'form_errors':form_errors,
    })

def bug(request):
    activate(request.LANGUAGE_CODE)
    if request.method == 'POST':
        form = BugForm(request.POST)
        if form.is_valid():
            # Limite para usuários autenticados
            if request.user.is_authenticated:
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                bugs_count = Bug.objects.filter(
                    user=request.user,
                    created_at__gte=last_3days
                ).count()
                if bugs_count >= 2:
                    messages.error(request, _("Você já enviou 2 bugs nos últimos 3 dias"))
                    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

            # Limite para anônimos
            else:
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                bug_ids = request.session.get("anon_bug_ids", [])
                # Filtra só os bugs recentes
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

            # Salva o bug
            bug = form.save(commit=False)
            if request.user.is_authenticated:
                bug.user = request.user
            bug.content = request.POST.get("content")
            bug.save()

            # Atualiza a sessão para anônimos
            if not request.user.is_authenticated:
                recent_bug_ids.append(bug.id)
                request.session["anon_bug_ids"] = recent_bug_ids

            subject = f"🐞 Novo Bug Reportado por {request.user.username if request.user.is_authenticated else 'Anônimo'}"
            message = f"Descrição do Bug:\n\n{bug.content}"

            # destinatário como lista; tenta pegar da env, senão usa DEFAULT_FROM_EMAIL
            recipient = os.getenv("EMAIL_HOST_USER") or settings.DEFAULT_FROM_EMAIL
            to = [recipient]

            email = EmailMultiAlternatives(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=to
            )

            # dispara o envio em background (não bloqueia a request)
            t = Thread(target=send_email_async, args=(email,))
            t.daemon = True
            t.start()
            
            if request.user.is_authenticated:
                messages.success(request, _("Obrigado @%(username)s pela ajuda, o bug foi enviado para o Gabriel e será corrigido em breve!") % {"username":request.user.username})
            else:
                messages.success(request, _("Obrigado pela ajuda, o bug foi enviado para o Gabriel e será corrigido em breve!"))
    else:
        form = BugForm()
    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

def comment(request):
    activate(request.LANGUAGE_CODE)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            if request.user.is_authenticated:
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                comments_count = Comment.objects.filter(
                    user=request.user,
                    created_at__gte=last_3days
                ).count()
                if comments_count >= 2:
                    messages.error(request, _("Você enviou muitos comentários nos últimos 3 dias"))
                    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))
            else:
                now = timezone.now()
                last_3days = now - timedelta(days=3)
                comment_ids = request.session.get("anon_comment_ids", [])
                recent_comment_ids = []
                for comment_id in comment_ids:
                    try:
                        comment_obj = Comment.objects.get(id=comment_id)
                        if comment_obj.created_at >= last_3days:
                            recent_comment_ids.append(comment_id)
                    except Comment.DoesNotExist:
                        continue
                if len(recent_comment_ids) >= 2:
                    messages.error(request, _("Você enviou muitos comentários nos últimos 3 dias"))
                    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))
            # Salva o comentário
            comment = form.save(commit=False)
            if request.user.is_authenticated:
                comment.user = request.user
            comment.content = request.POST.get("content")
            comment.save()
            # Atualiza a sessão para anônimos
            if not request.user.is_authenticated:
                recent_comment_ids.append(comment.id)
                request.session["anon_comment_ids"] = recent_comment_ids

            subject=f"📰 Novo Comentário feito por {request.user.username if request.user.is_authenticated else 'Anônimo'}"
            message=f"Comentário:\n\n{comment.content}"
            recipient = os.getenv('EMAIL_HOST_USER') or settings.DEFAULT_FROM_EMAIL
            to = [recipient]
            email = EmailMultiAlternatives(subject=subject,body=message,from_email=settings.DEFAULT_FROM_EMAIL, to=to)
            t = Thread(target=send_email_async, args=(email,))
            t.daemon = True
            t.start()
            if request.user.is_authenticated:
                messages.success(request, _("Obrigado pelo comentário @%(username)s!") % {"username":request.user.username})
            else:
                messages.success(request, _("Obrigado pelo comentário!"))
    else:
        form = CommentForm()
    return redirect(request.META.get('HTTP_REFERER', 'core:homepage'))

def profile(request):
    activate(request.LANGUAGE_CODE)
    user = request.user
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if username and username != user.username:
            user.username = username
        if email and email != user.email:
            user.email = email
        if password:
            user.set_password(password)
            update_session_auth_hash(request, user)
        messages.success(request, _("Alterações feitas com sucesso!"))
        user.save()

    if request.user.is_authenticated:
        feedbacks = request.user.feedbacks.all()
        comments = request.user.comments.all()
    else:
        feedback_ids = request.session.get("anon_feedback_ids", [])
        feedbacks = Feedback.objects.filter(id__in=feedback_ids)
        comment_ids = request.session.get("anon_comment_ids", [])
        comments = Comment.objects.filter(id__in=comment_ids)

    return render(request, 'core/pages/profile.html', {
        'bug_form': BugForm(),
        'comment_form': CommentForm(),
        'feedbacks': feedbacks,
        'comments': comments,
    })

def update_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method == "POST":
        content = request.POST.get('content')
        feedback.content = content
        feedback.save()
        messages.success(request, _('Feedback atualizado com sucesso'))
    return redirect("core:profile")

def delete_feedback(request, feedback_id):
    feedback = get_object_or_404(Feedback, pk=feedback_id)
    if request.method == "POST":
        feedback.delete()
        messages.success(request, _('Feedback removido com sucesso'))
    return redirect("core:profile")

def update_comment(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    if request.method == "POST":
        content = request.POST.get('content')
        comment.content = content
        comment.save()
        messages.success(request, _('Comentário atualizado com sucesso'))
    return redirect("core:profile")

def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    if request.method == "POST":
        comment.delete()
        messages.success(request, _('Comentário deletado com sucesso'))
    return redirect("core:profile")

@login_required
def logout(request):
    user = request.user
    messages.success(request, _('%(username)s você foi deslogado com sucesso')
                      % {'username': user.username})
    django_logout(request)
    return render(request, 'core/pages/forms.html', {
    'next_page': reverse('core:login_and_signup')
})

def test_error_500(request):
    1 / 0
    return HttpResponse('Deu ruim puto')

#Futuramente
# def blog(request):
#     return render(request, "blog/pages/feed.html")