import re

# helper pequeno (pode colocar no topo do arquivo)
def normalize_text_for_form(s: str) -> str:
    if not s:
        return ''
    # normaliza CRLF -> LF
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    # remove zero-width spaces e BOM
    s = re.sub(r'[\u200B\u200C\u200D\uFEFF]', '', s)
    # trim
    return s.strip()