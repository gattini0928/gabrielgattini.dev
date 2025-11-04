import os
import logging
import logging.handlers
from pathlib import Path
import sentry_sdk
from django.conf import settings
from django.utils.html import strip_tags
from django.core.mail import EmailMultiAlternatives
from threading import Thread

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
        maxBytes=5 * 1024 * 1024, 
        backupCount=3,
        encoding='utf-8'
    )
else:
    handler = logging.StreamHandler()

formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)

logger = logging.getLogger('email')
logger.setLevel(logging.DEBUG if DEBUG else logging.INFO)
if not logger.handlers:
    logger.addHandler(handler)
    logger.propagate = False

def send_email_async(email_message):
    try:
        email_message.send()
    except Exception as exc:
        logger.exception("Erro ao enviar e-mail")
        sentry_sdk.capture_exception(exc)

def send_email_sync(subject, html_message, to_email):
    text_content = strip_tags(html_message)
    email_content = EmailMultiAlternatives(subject, text_content, settings.DEFAULT_FROM_EMAIL, [to_email])
    email_content.attach_alternative(html_message, 'text/html')
    email_content.send()

def send_email_async_thread(subject, html_message, to_email):
    t = Thread(target=send_email_sync, args=(subject, html_message, to_email))
    t.daemon = True
    t.start()