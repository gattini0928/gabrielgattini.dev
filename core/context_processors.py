from core.forms import BugForm, CommentForm

def global_forms(request):
    bug_form = BugForm()
    comment_form = CommentForm()
    bug_errors = {}
    comment_errors = {}

    # Se alguma view salvou erros de form na sessão, reconstrói o form aqui
    session_err = request.session.pop('form_errors', None)
    if session_err:
        name = session_err.get("form_name")
        post = session_err.get("post", {}) or {}

        # Re-normaliza os valores do post salvo na sessão (por segurança)
        post = {k: v.strip() if isinstance(v, str) else v for k, v in post.items()}

        if name == "comment":
            comment_form = CommentForm(post)
            comment_errors = comment_form.errors
        elif name == "bug":
            bug_form = BugForm(post)
            bug_errors = bug_form.errors

    return {
        "bug_form": bug_form,
        "comment_form": comment_form,
        "bug_errors": bug_errors,
        "comment_errors": comment_errors,
    }

def device_type(request):
    user_agent = request.META.get('HTTP_USER_AGENT', '').lower()
    if 'mobile' in user_agent:
        return {'is_mobile': True, 'is_tablet': False}
    elif 'ipad' in user_agent or 'tablet' in user_agent:
        return {'is_mobile': False, 'is_tablet': True}
    return {'is_mobile': False, 'is_tablet': False} 