from ipware import get_client_ip

def _get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    if xff:
        ip = xff.split(',')[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip

def _get_ip_for_log(request):
    """Retorna um IP plausível para logs (usa ipware e REMOTE_ADDR como fallback)."""
    if not request:
        return "-"
    try:
        ip, is_routable = get_client_ip(request)
        if ip:
            return ip
    except Exception:
        pass
    return request.META.get("REMOTE_ADDR") or "-"