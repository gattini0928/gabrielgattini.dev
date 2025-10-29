def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return email or ""
    local, domain = email.split("@", 1)
    if len(local) <= 1:
        return f"...@{domain}"
    return f"{local[0]}...@{domain}"

def mask_username(u: str) -> str:
    """Mascarar email ou deixar só parte do username para evitar PII completa."""
    if not u:
        return "-"
    if "@" in u:
        local, domain = u.split("@", 1)
        if len(local) <= 2:
            return f"{local[:1]}*@{domain}"
        return f"{local[:1]}...{local[-1]}@{domain}"
    if len(u) <= 4:
        return u[0] + "..." 
    return f"{u[:2]}...{u[-2:]}"