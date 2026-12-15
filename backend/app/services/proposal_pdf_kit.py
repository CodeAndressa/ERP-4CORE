"""Peças de desenho da proposta em PDF (ReportLab): fontes, cores, texto e ícones.

Texto vetorial com a Poppins da marca: o PDF fica leve, nítido no celular e o
cliente consegue selecionar e buscar o texto.
"""

from __future__ import annotations

from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# cores da marca (4core.site e DESIGN.md)
VIOLET = HexColor("#7b00ff")
INDIGO = HexColor("#2b165c")
INDIGO_LIGHT = HexColor("#3f2479")
PLUM = HexColor("#120224")
LAVENDER = HexColor("#b9a4ff")
LAV_TEXT = HexColor("#ddd3ff")  # texto claro sobre o roxo
SOFT = HexColor("#eeeaf6")
SOFT_2 = HexColor("#f6f3fb")
PAPER = HexColor("#ffffff")
INK = HexColor("#151127")
INK_MUTED = HexColor("#5f5872")
INK_DIM = HexColor("#9189a3")
LINE = HexColor("#e4def0")
GREEN = HexColor("#047857")
WHITE = HexColor("#ffffff")

FONT = {300: "Poppins-Light", 400: "Poppins", 600: "Poppins-SemiBold", 700: "Poppins-Bold"}
_registered = False


def register_fonts() -> None:
    global _registered
    if _registered:
        return
    for weight, name in FONT.items():
        pdfmetrics.registerFont(TTFont(name, str(ASSETS / "proposta" / f"poppins-{weight}.ttf")))
    _registered = True


def money(value: float) -> str:
    text = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {text}"


def width(text: str, weight: int, size: float) -> float:
    return pdfmetrics.stringWidth(text, FONT[weight], size)


def wrap(text: str, weight: int, size: float, max_w: float) -> list[str]:
    """Quebra por palavra respeitando a largura; parágrafos separados por \\n."""
    lines: list[str] = []
    for para in str(text).split("\n"):
        words, cur = para.split(), ""
        for word in words:
            test = f"{cur} {word}".strip()
            if width(test, weight, size) <= max_w or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def text(c: Canvas, x: float, y: float, s: str, weight: int = 400, size: float = 11, color: Color = INK, align: str = "left", spacing: float = 0) -> float:
    """Escreve uma linha (y = linha de base) e devolve a largura."""
    c.setFillColor(color)
    c.setFont(FONT[weight], size)
    w = width(s, weight, size) + spacing * max(len(s) - 1, 0)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    if spacing:
        t = c.beginText(x, y)
        t.setFont(FONT[weight], size)
        t.setCharSpace(spacing)
        t.setFillColor(color)
        t.textOut(s)
        t.setCharSpace(0)  # o espaçamento (Tc) fica no estado do PDF; zera para o próximo texto
        c.drawText(t)
    else:
        c.drawString(x, y, s)
    return w


def paragraph(c: Canvas, x: float, y: float, s: str, max_w: float, weight: int = 400, size: float = 11, color: Color = INK, leading: float | None = None, align: str = "left") -> float:
    """Escreve um parágrafo a partir da linha de base y e devolve o y abaixo dele."""
    leading = leading or size * 1.5
    for line in wrap(s, weight, size, max_w):
        text(c, x if align == "left" else x + (max_w / 2 if align == "center" else max_w), y, line, weight, size, color, align)
        y -= leading
    return y


def fit_size(s: str, weight: int, size: float, max_w: float, min_size: float = 7) -> float:
    while size > min_size and width(s, weight, size) > max_w:
        size -= 0.5
    return size


def round_rect(c: Canvas, x: float, y: float, w: float, h: float, r: float, fill: Color | None = None, stroke: Color | None = None, line_w: float = 1) -> None:
    c.saveState()
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke)
        c.setLineWidth(line_w)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)
    c.restoreState()


def check(c: Canvas, x: float, y: float, size: float = 9, color: Color = VIOLET, bg: Color | None = None) -> None:
    """Visto vetorial (a Poppins não tem ✓). (x, y) = canto inferior esquerdo."""
    c.saveState()
    if bg is not None:
        c.setFillColor(bg)
        c.circle(x + size / 2, y + size / 2, size * 0.75, stroke=0, fill=1)
    c.setStrokeColor(color)
    c.setLineWidth(size * 0.16)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(x + size * 0.12, y + size * 0.5)
    p.lineTo(x + size * 0.4, y + size * 0.2)
    p.lineTo(x + size * 0.9, y + size * 0.82)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def dash(c: Canvas, x: float, y: float, size: float = 9, color: Color = INK_DIM) -> None:
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(1.2)
    c.line(x + size * 0.2, y + size * 0.5, x + size * 0.8, y + size * 0.5)
    c.restoreState()


def arrow(c: Canvas, x: float, y: float, size: float = 10, color: Color = WHITE) -> None:
    """Seta para a direita (a Poppins não tem →). (x, y) = centro vertical à esquerda."""
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(size * 0.14)
    c.setLineCap(1)
    c.setLineJoin(1)
    c.line(x, y, x + size, y)
    p = c.beginPath()
    p.moveTo(x + size * 0.6, y + size * 0.38)
    p.lineTo(x + size, y)
    p.lineTo(x + size * 0.6, y - size * 0.38)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def qr(c: Canvas, value: str, x: float, y: float, size: float, color: Color = INK) -> None:
    widget = QrCodeWidget(value, barLevel="M")
    x0, y0, x1, y1 = widget.getBounds()
    d = Drawing(size, size, transform=[size / (x1 - x0), 0, 0, size / (y1 - y0), 0, 0])
    widget.barFillColor = color
    widget.barStrokeColor = color
    d.add(widget)
    renderPDF.draw(d, c, x, y)


def image_fit(c: Canvas, path: Path | str, x: float, y: float, w: float, h: float, anchor: str = "c") -> tuple[float, float, float, float]:
    """Desenha a imagem inteira dentro da caixa, mantendo a proporção; devolve a caixa usada."""
    from reportlab.lib.utils import ImageReader

    img = path if isinstance(path, ImageReader) else ImageReader(str(path))
    iw, ih = img.getSize()
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    dx = x + (w - dw) / 2 if anchor in ("c", "n", "s") else (x if anchor == "w" else x + w - dw)
    dy = y + (h - dh) / 2 if anchor in ("c", "w", "e") else (y if anchor == "s" else y + h - dh)
    c.drawImage(img, dx, dy, dw, dh, mask="auto")
    return dx, dy, dw, dh


def image_cover(c: Canvas, path: Path | str, x: float, y: float, w: float, h: float, radius: float = 0) -> None:
    """Preenche a caixa com a imagem (corta o excesso), com canto arredondado opcional."""
    from reportlab.lib.utils import ImageReader

    img = ImageReader(str(path))
    iw, ih = img.getSize()
    scale = max(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    c.saveState()
    p = c.beginPath()
    if radius:
        p.roundRect(x, y, w, h, radius)
    else:
        p.rect(x, y, w, h)
    c.clipPath(p, stroke=0, fill=0)
    c.drawImage(img, x + (w - dw) / 2, y + (h - dh) / 2, dw, dh, mask="auto")
    c.restoreState()
