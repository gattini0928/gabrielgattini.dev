def sanitize_for_log(text: str | None, max_len: int = 200) -> str:
    if not text:
        return ""
    t = str(text).strip()
    # remove newlines e reduz espaços
    t = " ".join(t.split())
    if len(t) <= max_len:
        return t
    return t[:max_len] + "...(truncated)"