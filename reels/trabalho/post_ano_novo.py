"""Post de Ano Novo 2027 da 4Core, em fundo branco (pedido de 30/11/2026).

Uso: python post_ano_novo.py <saida.png>
Branco com brilho lilás, "2027" em degradê violeta, mensagem curta e a logo
com o "Core" escurecido, porque a logo oficial tem letra branca.
"""
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from app.services import marketing_content_service as arte  # noqa: E402

W, H = 1080, 1350
VIOLETA = (123, 0, 255)
LILAS = (178, 120, 255)
AMEIXA = (26, 0, 51)
LOGO = RAIZ / "frontend" / "public" / "Logo com Tipografia 4Core - Principal Transparente.png"


def fundo() -> Image.Image:
    base = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / H
        base.putpixel((0, y), tuple(round(255 - (255 - c) * t * 0.6) for c in (246, 241, 255)))
    canvas = base.resize((W, H)).convert("RGBA")
    # Dois brilhos lilás desfocados: dão profundidade sem sujar o branco.
    brilho = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(brilho)
    d.ellipse((520, -260, 1380, 560), fill=(*LILAS, 70))
    d.ellipse((-380, 900, 420, 1650), fill=(*VIOLETA, 34))
    return Image.alpha_composite(canvas, brilho.filter(ImageFilter.GaussianBlur(140)))


def orbitas(canvas: Image.Image) -> Image.Image:
    """Arcos finos, ecoando o símbolo da marca, atrás do número."""
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    for r, a in ((470, 60), (540, 34)):
        d.arc((W // 2 - r, 640 - r, W // 2 + r, 640 + r), start=200, end=340, fill=(*VIOLETA, a), width=3)
    return Image.alpha_composite(canvas, camada)


def estrela(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, cor) -> None:
    pts = []
    for k in range(8):
        ang = math.pi / 4 * k - math.pi / 2
        raio = r if k % 2 == 0 else r * 0.22
        pts.append((cx + raio * math.cos(ang), cy + raio * math.sin(ang)))
    d.polygon(pts, fill=cor)


def numero_degrade(texto: str, corpo: int) -> Image.Image:
    fonte = arte._font(corpo, "ExtraBold")
    rascunho = ImageDraw.Draw(Image.new("L", (10, 10)))
    x0, y0, x1, y1 = rascunho.textbbox((0, 0), texto, font=fonte)
    mascara = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mascara).text((-x0, -y0), texto, font=fonte, fill=255)
    coluna = Image.new("RGBA", (1, mascara.height))
    for y in range(mascara.height):
        t = y / max(1, mascara.height - 1)
        coluna.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(VIOLETA, LILAS)) + (255,))
    cor = coluna.resize(mascara.size)
    cor.putalpha(mascara)
    return cor


def logo_escura() -> Image.Image:
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    px = logo.load()
    for y in range(logo.height):
        for x in range(logo.width):
            r, g, b, a = px[x, y]
            if a and r > 200 and g > 200 and b > 200:
                # O símbolo fica no terço esquerdo: ali o branco vira lilás, para
                # o anel não ganhar contorno escuro; no "Core", vira ameixa.
                px[x, y] = ((*LILAS, a) if x < logo.width * 0.36 else (*AMEIXA, a))
    largura = 250
    return logo.resize((largura, round(logo.height * largura / logo.width)), Image.Resampling.LANCZOS)


def centro(d: ImageDraw.ImageDraw, y: int, texto: str, fonte, cor, espaco: float = 1.0) -> None:
    if espaco == 1.0:
        d.text(((W - d.textlength(texto, font=fonte)) / 2, y), texto, font=fonte, fill=cor)
        return
    larg = sum(d.textlength(c, font=fonte) * espaco for c in texto)
    x = (W - larg) / 2
    for c in texto:
        d.text((x, y), c, font=fonte, fill=cor)
        x += d.textlength(c, font=fonte) * espaco


def main() -> None:
    canvas = orbitas(fundo())
    d = ImageDraw.Draw(canvas)

    centro(d, 200, "FELIZ ANO NOVO", arte._font(34, "Bold"), (*VIOLETA, 255), 1.35)

    numero = numero_degrade("2027", 330)
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    halo = Image.new("RGBA", numero.size, (*VIOLETA, 0))
    halo.putalpha(numero.getchannel("A").point(lambda v: int(v * 0.18)))
    sombra.alpha_composite(halo, ((W - numero.width) // 2, 330 + 26))
    canvas = Image.alpha_composite(canvas, sombra.filter(ImageFilter.GaussianBlur(28)))
    canvas.alpha_composite(numero, ((W - numero.width) // 2, 330))
    d = ImageDraw.Draw(canvas)

    for cx, cy, r in ((W // 2 + numero.width // 2 + 30, 330, 30), (W // 2 + numero.width // 2 - 10, 300, 13),
                      (W // 2 - numero.width // 2 - 28, 330 + numero.height - 30, 18)):
        estrela(d, cx, cy, r, (*VIOLETA, 230))

    y = 330 + numero.height + 90
    d.rounded_rectangle((W // 2 - 60, y, W // 2 + 60, y + 4), radius=2, fill=(*VIOLETA, 255))
    y += 60
    fonte = arte._font(44, "SemiBold")
    for linha in ("Obrigado por confiar o ponto", "da sua equipe à 4Core."):
        centro(d, y, linha, fonte, (*AMEIXA, 255))
        y += 58
    y += 26
    fonte = arte._font(34, "Medium")
    for linha in ("Que 2027 venha com menos retrabalho", "e mais tranquilidade no fechamento."):
        centro(d, y, linha, fonte, (92, 70, 130, 255))
        y += 48

    logo = logo_escura()
    canvas.alpha_composite(logo, ((W - logo.width) // 2, H - 120 - logo.height))
    d = ImageDraw.Draw(canvas)
    centro(d, H - 92, "4core.site", arte._font(26, "SemiBold"), (120, 96, 160, 255))

    canvas.convert("RGB").save(sys.argv[1], optimize=True)
    print("ok", sys.argv[1])


if __name__ == "__main__":
    main()
