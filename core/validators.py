from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError
import logging
logger = logging.getLogger(__name__)

def validate_image_file(upload_file, max_size= 5 * 1024 * 1024, allowed_types=('image/jpeg', 'image/png', 'image/webp')):
    size = getattr(upload_file, 'size', None)
    if size is None:
        raise ValidationError(_("Arquivo inválido"))
    
    if size > max_size:
        raise ValidationError(_("Arquivo muito grande: Máx: %(mb)d mb"), params={'mb': max_size // (1024*1024)})
    
    content_type = getattr(upload_file, "content_type", None)
    if content_type and content_type not in allowed_types:
        raise ValidationError(_('Tipo de arquivo não permitido'))
    
    try:
        upload_file.seek(0)

    except Exception:
        pass
    
    try:
        img = Image.open(upload_file)
        img.verify()
    except (UnidentifiedImageError, Exception):
        raise ValidationError(_("Arquivo enviado não é uma imagem válida"))
    
    except Exception:
        logger.exeception("Erro inesperado ao validar imagem")
        raise ValidationError(_("Arquivo inválido"))
    
    finally:
        try:
            upload_file.seek(0)
        except Exception:
            pass
    