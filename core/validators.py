from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from PIL import Image, UnidentifiedImageError
import logging
logger = logging.getLogger(__name__)

def validate_image_file(upload_file, max_size= 5 * 1024 * 1024, allowed_types=('image/jpeg', 'image/png', 'image/webp')):
    """
    Valida um arquivo de upload de imagem.

    Regras de validação:
    - Verifica se o arquivo possui atributo `size` e se é menor ou igual a `max_size`.
    - Verifica se o `content_type` (MIME type) está na lista `allowed_types`, se informado.
    - Usa Pillow (PIL) para abrir e verificar o arquivo como imagem:
        * `Image.open(upload_file)` tenta abrir o arquivo como imagem.
        * `img.verify()` checa se o conteúdo é de fato uma imagem válida
          (sem carregar tudo em memória).

    Parâmetros
    ----------
    upload_file : UploadedFile ou file-like
        Arquivo recebido via upload (ex.: `request.FILES['profile_picture']`).
        Deve expor pelo menos os atributos/métodos:
        - `.size`
        - `.content_type` (opcional, mas recomendado)
        - `.seek()` para reposicionar o cursor no stream.
    max_size : int, opcional
        Tamanho máximo do arquivo em bytes. Padrão: 5 MB.
    allowed_types : tuple[str], opcional
        Tipos MIME permitidos (ex.: 'image/jpeg', 'image/png').

    Exceções
    --------
    ValidationError
        - Se o arquivo não tiver tamanho (`size`) detectável.
        - Se o tamanho exceder `max_size`.
        - Se o tipo MIME não estiver em `allowed_types` (quando informado).
        - Se o arquivo não puder ser aberto/verificado como imagem válida.
        - Se ocorrer algum erro inesperado ao validar a imagem.

    Notas
    -----
    - A função reposiciona o ponteiro do arquivo (`seek(0)`) antes e depois
      da validação, para não interferir em usos posteriores do mesmo arquivo.
    - Usa `Image.open(...).verify()` do Pillow:
        * `Image.open` tenta interpretar o conteúdo como imagem.
        * `verify()` faz uma verificação básica de integridade do arquivo,
          levantando erro se o arquivo estiver corrompido ou não for imagem.
    """
    size = getattr(upload_file, 'size', None)
    if size is None:
        raise ValidationError(_("Arquivo inválido"))
    
    if size > max_size:
        raise ValidationError(_("Arquivo muito grande: Máx: %(mb)d mb"), params={'mb': max_size // (1024*1024)})
    
    content_type = getattr(upload_file, "content_type", None)
    if content_type and content_type not in allowed_types:
        raise ValidationError(_('Tipo de arquivo não permitido'))
    
    # Garante que o ponteiro do arquivo comece do início
    try:
        upload_file.seek(0)

    except Exception:
        pass
    
    try:
        # Tenta abrir a imagem com Pillow
        img = Image.open(upload_file)
        # Verifica integridade básica (não carrega tudo em memória)
        img.verify()
    except (UnidentifiedImageError, Exception):
        # Não é uma imagem válida ou está corrompida
        raise ValidationError(_("Arquivo enviado não é uma imagem válida"))
    
    except Exception:
        # Qualquer erro inesperado durante a validação
        logger.exeception("Erro inesperado ao validar imagem")
        raise ValidationError(_("Arquivo inválido"))
    
    finally:
        # Reposiciona o cursor para o início,
        # para que o arquivo possa ser lido novamente depois
        try:
            upload_file.seek(0)
        except Exception:
            pass
    