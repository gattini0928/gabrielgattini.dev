from core.forms import BugForm, CommentForm

def global_forms(request):
    bug_form = BugForm()
    comment_form = CommentForm()
    bug_errors = {}
    comment_errors = {}

    session_err = request.session.pop('form_errors', None)
    if session_err:
        name = session_err.get("form_name")
        post = session_err.get("post", {}) or {}
        post = {k: v.strip() if isinstance(v, str) else v for k, v in request.POST.items()}
        if name == "comment":
            comment_form = CommentForm(post)
            comment_errors = comment_form.errors
        elif name == "bug":
            bug_form = BugForm(post)
            bug_errors = bug_form.errors            

    return {
        "bug_form":  bug_form,
        "content_form":comment_form,
        "bug_errors":bug_errors,
        "comment_errors":comment_errors,
    }