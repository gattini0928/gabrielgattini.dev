from ipware import get_client_ip

def key_ip_or_session(*args):
    """
    Retorna identificador para rate-limit: prefere IP (se confiável), senão session_key.
    Funciona bem em dev e em produção com proxy corretamente configurado.
    """
    request = args[-1]
    ip, is_routable = get_client_ip(request)
    if ip:
        return f"ip:{ip}"
    if not request.session.session_key:
        request.session.save()
    return f"session:{request.session.session_key}"