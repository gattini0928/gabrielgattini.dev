import traceback
import logging
from django.core.mail import mail_admins

logger = logging.getLogger('django')

class CustomErrorMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            response = self.get_response(request)
        except Exception as e:
            tb = traceback.format_exc()
            # Loga no arquivo e envia email
            logger.error(f"Erro no caminho {request.path}\n{tb}")
            mail_admins(
                subject=f"[SITE] Erro 500: {request.path}",
                message=f"Erro: {e}\n\nTraceback:\n{tb}"
            )
            raise  # Mantém o 500 padrão
        return response
