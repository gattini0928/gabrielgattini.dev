from functools import wraps
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.utils.translation import gettext as _

def anonymous_required(redirect_to="core:homepage", session_flag="from_auth"):
    """
    Bloqueia acesso a views de login/signup quando o usuário já está autenticado,
    exceto se houver o flag session_flag na session (fluxo pós-auth). Se o flag
    existir, ele é consumido (removido) para evitar mensagens duplicadas.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request,*args, **kwargs):
            from_get = bool(request.GET.get(session_flag))
            from_session = request.session.get(session_flag, False)

            # se veio do fluxo pós-auth, consome o flag para não reaparecer
            if from_session:
                try:
                    del request.session[session_flag]
                except KeyError:
                    pass
            from_auth = from_get or from_session
            # usuário autenticado e NÃO veio do fluxo pós-auth -> bloquear
            if request.user.is_authenticated and not from_auth:
                messages.info(request, _("Você já está logado"))
                return redirect(reverse(redirect_to))
        
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator