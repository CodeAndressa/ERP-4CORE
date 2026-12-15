"""Logo do cliente para a proposta: valida, corta a margem e grava como PNG leve.

O arquivo vem do navegador como data URL. Ele é aberto pelo Pillow (que confirma que
é mesmo imagem) e regravado do zero, então metadados e qualquer conteúdo escondido
no arquivo original não chegam ao banco nem ao PDF.
"""

from __future__ import annotations

import base64
import binascii
import io
import re

from PIL import Image, ImageChops, UnidentifiedImageError

MAX_BYTES = 3 * 1024 * 1024
MAX_PIXELS = 25_000_000  # barra "bomba de descompressão" antes de carregar a imagem
ALLOWED = {"PNG", "JPEG", "WEBP"}
BOX = (720, 320)  # o PDF usa no máximo ~180x80 pt; 4x dá nitidez no zoom
_DATA_URL = re.compile(r"^data:image/(png|jpe?g|webp);base64,(?P<data>[A-Za-z0-9+/=\s]+)$")


class LogoError(ValueError):
    pass


def _trim(im: Image.Image) -> Image.Image:
    """Corta a margem branca ou transparente em volta do desenho."""
    alpha = im.getchannel("A")
    # fundo = transparente ou quase branco
    white = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im.convert("RGB"), white).convert("L").point(lambda v: 255 if v > 18 else 0)
    visible = alpha.point(lambda v: 255 if v > 16 else 0)
    mask = ImageChops.multiply(diff, visible)
    box = mask.getbbox()
    if not box:
        raise LogoError("A imagem está em branco.")
    pad = max(4, int(max(box[2] - box[0], box[3] - box[1]) * 0.03))
    return im.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad)))


def normalize_logo(data_url: str) -> str:
    match = _DATA_URL.match((data_url or "").strip())
    if not match:
        raise LogoError("Envie o logo em PNG, JPG ou WEBP.")
    try:
        raw = base64.b64decode(match.group("data"), validate=False)
    except (binascii.Error, ValueError) as exc:
        raise LogoError("Não consegui ler a imagem do logo.") from exc
    if len(raw) > MAX_BYTES:
        raise LogoError("O logo passa de 3 MB. Use uma versão menor.")
    try:
        im = Image.open(io.BytesIO(raw))
        if im.format not in ALLOWED:
            raise LogoError("Envie o logo em PNG, JPG ou WEBP.")
        if im.width * im.height > MAX_PIXELS:
            raise LogoError("A imagem do logo é grande demais.")
        im.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise LogoError("O arquivo enviado não é uma imagem válida.") from exc
    im = _trim(im.convert("RGBA"))
    im.thumbnail(BOX, Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode("ascii")


def logo_bytes(data_url: str | None) -> bytes | None:
    if not data_url or not data_url.startswith("data:image/png;base64,"):
        return None
    try:
        return base64.b64decode(data_url.split(",", 1)[1])
    except (binascii.Error, ValueError):
        return None
