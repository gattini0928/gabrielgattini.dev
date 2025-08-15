import os
import logging
import logging.handlers
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get('DEBUG', 'true').lower() in ('1', 'true', 'yes')

# Em dev: grava em arquivo dentro do projeto (útil para debugar)
# Em prod: escreve para stdout (o Railway/host captura os logs)
if DEBUG:
    log_directory = BASE_DIR / 'email_error_log'
    log_directory.mkdir(parents=True, exist_ok=True)
    log_file = log_directory / 'email_error.log'
    handler = logging.handlers.RotatingFileHandler(
        filename=str(log_file),
        maxBytes=5 * 1024 * 1024,  # 5 MB por arquivo
        backupCount=3,
        encoding='utf-8'
    )
else:
    handler = logging.StreamHandler()  # stdout

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)

logger = logging.getLogger('email')
logger.setLevel(logging.DEBUG if DEBUG else logging.INFO)
if not logger.handlers:
    logger.addHandler(handler)
    logger.propagate = False  # evita duplicar mensagens caso o root logger também tenha handler


def send_email_async(email_message):
    try:
        email_message.send()
    except Exception:
        logger.exception("Erro ao enviar e-mail")