from ipware import get_client_ip

def key_ip_or_session(*args):
    request = args[-1]
    # 1) tenta REMOTE_ADDR (mais difícil de falsificar quando há proxy configurado corretamente)
    remote = request.META.get("REMOTE_ADDR")
    if remote and remote != "127.0.0.1":
        return f"ip:{remote}"
    # 2) tenta ipware (lê X-Forwarded-For / X-Real-IP)
    ip, is_routable = get_client_ip(request)
    if ip and is_routable:
        return f"ip:{ip}"
    # 3) fallback para session
    if not request.session.session_key:
        request.session.save()
    return f"session:{request.session.session_key}"

def key_user_or_ip(*args):
    # prioriza user, senão session ou ip
    request = args[-1]
    if getattr(request, "user", None) and request.user.is_authenticated:
        return f"user:{request.user.pk}"
    visitor = request.COOKIES.get("visitor_id")
    if visitor:
        return f"visitor:{visitor}"
    return key_ip_or_session(request)
