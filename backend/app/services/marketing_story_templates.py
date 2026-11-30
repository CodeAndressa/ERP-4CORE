"""Stories montados sem modelo de imagem, na identidade que o feed já usa.

O story nasceu antes do feed e ficou no molde antigo: foto gerada por IA, frase
branca solta, filete e pílula. Os 41 stories agendados em 30/11/2026 saíam todos
com a mesma cara, e nenhum mostrava produto. Aqui a peça é desenhada inteira no
Pillow: degradê da marca (ou da data sazonal), título em caixas com barra de
acento e termo-chave em cor, curva de canto, e blocos opcionais de número, apoio,
tópicos e foto real do produto.

Zonas de segurança do Instagram em 1080x1920: o topo (avatar, nome, fechar) e a
base (barra de resposta) ficam sem conteúdo. Tudo o que importa mora entre 13,5%
e 86% da altura.
"""

from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from app.services import marketing_content_service as arte
from app.services.marketing_brand_system import normalize_pt_br_text, sentence_case

STORY_SIZE = (1080, 1920)
PRODUCT_DIR = Path(__file__).resolve().parents[1] / "assets" / "products"
LILAS = (214, 180, 255)


def local_product_photo(product: dict | None) -> bytes:
    """A foto do produto guardada no projeto, pelo nome do arquivo que o site usa.

    As fotos eram baixadas de 4core.site a cada arte. Em 28/11/2026 o domínio
    venceu e toda peça de produto passou a falhar; a cópia local tira essa
    dependência.
    """
    if not product:
        return b""
    nome = str(product.get("image_url") or "").rsplit("/", 1)[-1]
    caminho = PRODUCT_DIR / nome
    return caminho.read_bytes() if nome and caminho.is_file() else b""


def _camada(canvas: Image.Image) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    camada = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    return camada, ImageDraw.Draw(camada)


def vidro(
    tamanho: tuple[int, int], raio: int,
    tinta: tuple[int, int, int] = (255, 255, 255), alfa: int = 34,
) -> tuple[Image.Image, Image.Image]:
    """Placa de vidro: a película (tinta, brilho e borda) e a máscara do recorte.

    Quem chama desfoca o que está atrás, recorta pela máscara e põe a película
    por cima. A Andressa reprovou a caixa escura atrás das palavras em 30/11/2026
    e pediu vidro líquido: a placa deixa o fundo aparecer em vez de tapá-lo.
    """
    w, h = tamanho
    mascara = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, w - 1, h - 1), radius=raio, fill=255)

    # Tinta mais forte em cima e mais leve embaixo: é o que dá volume ao vidro.
    coluna = Image.new("RGBA", (1, h))
    for y in range(h):
        coluna.putpixel((0, y), (*tinta, round(alfa * (1.35 - 0.7 * y / max(1, h - 1)))))
    pelicula = coluna.resize((w, h), Image.Resampling.NEAREST)

    # Reflexo: uma faixa clara no terço de cima, que some para baixo.
    reflexo = Image.new("RGBA", (1, h), (0, 0, 0, 0))
    faixa = max(2, round(h * 0.38))
    for y in range(faixa):
        reflexo.putpixel((0, y), (255, 255, 255, round(46 * (1 - y / faixa) ** 2)))
    pelicula = Image.alpha_composite(pelicula, reflexo.resize((w, h), Image.Resampling.NEAREST))

    borda = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pincel = ImageDraw.Draw(borda)
    pincel.rounded_rectangle((0, 0, w - 1, h - 1), radius=raio, outline=(255, 255, 255, 120), width=2)
    pincel.rounded_rectangle((2, 2, w - 3, h - 3), radius=max(1, raio - 2), outline=(255, 255, 255, 34), width=1)
    pelicula = Image.alpha_composite(pelicula, borda)
    pelicula.putalpha(ImageChops.multiply(pelicula.getchannel("A"), mascara))
    return pelicula, mascara


def _titulo_em_caixas(
    canvas: Image.Image, texto: str, x: int, y: int, largura: int, altura_max: int,
    maior: int, menor: int, acento: tuple[int, int, int], fundo: tuple[int, int, int],
    destaque: tuple[int, int, int], desenhar: bool = True,
) -> tuple[Image.Image, int]:
    """O gancho sobre uma placa de vidro. Devolve o canvas e a base do bloco."""
    width, height = canvas.size
    draw = ImageDraw.Draw(canvas)
    pad_h, pad_v = round(width * 0.042), round(height * 0.017)
    fonte, linhas, passo = arte._fit_headline(
        draw, texto, largura - pad_h * 2, altura_max, maior, menor, max_lines=5
    )
    ascent, descent = fonte.getmetrics()
    placa_w = max(round(draw.textlength(l, font=fonte)) for l in linhas) + pad_h * 2
    placa_h = passo * (len(linhas) - 1) + ascent + descent + pad_v * 2
    base = y + placa_h
    if not desenhar:
        return canvas, base

    raio = round(height * 0.018)
    pelicula, mascara = vidro((placa_w, placa_h), raio)
    caixa = (x, y, x + placa_w, y + placa_h)
    fosco = canvas.crop(caixa).filter(ImageFilter.GaussianBlur(26))
    canvas.paste(fosco, caixa[:2], mascara)
    canvas.alpha_composite(pelicula, caixa[:2])

    draw = ImageDraw.Draw(canvas)
    destacadas = arte._destaque(texto.split())
    indice = 0
    for n, linha in enumerate(linhas):
        tx, ty = x + pad_h, y + pad_v + n * passo
        for palavra in linha.split():
            cor = (*destaque, 255) if indice in destacadas else (255, 255, 255, 255)
            draw.text((tx, ty), palavra, font=fonte, fill=cor)
            tx += round(draw.textlength(palavra + " ", font=fonte))
            indice += 1
    return canvas, base


def compose_story(
    logo_content: bytes,
    headline: str,
    *,
    label: str = "",
    number: str = "",
    context: str = "",
    support: str = "",
    bullets: list[str] | None = None,
    photo: bytes = b"",
    source: str = "",
    cta: str = "",
    palette: dict | None = None,
    size: tuple[int, int] = STORY_SIZE,
    background: bytes = b"",
    anchor: str = "",
) -> bytes:
    """Monta um story 9:16 (ou, com `size`, um cartão de carrossel 4:5). Só o gancho é obrigatório; cada bloco entra se vier.

    Com foto, o texto fica em cima e o produto ocupa o que sobra. Sem foto, o
    miolo é centralizado na área útil, para não deixar meia tela vazia embaixo.

    `background` troca o degradê por uma foto (da equipe, por exemplo) em corte
    de capa, com um véu ameixa forte embaixo e leve em cima. Nesse caso o miolo
    desce e encosta na base da área útil, para nunca cobrir o rosto de ninguém.
    `anchor` ("top" ou "bottom") força a posição do miolo; "top" deixa a metade
    de baixo livre, por exemplo para a figurinha de enquete posta à mão.
    """
    width, height = size
    story_layout = height / width > 1.6
    acento = arte._hex_rgb(str((palette or {}).get("acento", "")), arte.VIOLET)
    fundo_caixa = arte._hex_rgb(str((palette or {}).get("fundo", "")), arte.PLUM)
    # O termo em cor precisa ler sobre a caixa escura: o violeta puro da marca
    # some ali, então a peça sem data usa o lilás; a sazonal usa o apoio dela.
    destaque = arte._hex_rgb(str((palette or {}).get("apoio", "")), LILAS)

    fundo_foto = None
    if background:
        fundo_foto = Image.open(io.BytesIO(background))
        fundo_foto = ImageOps.exif_transpose(fundo_foto).convert("RGBA")
    if fundo_foto is not None:
        # Corte de capa com o foco um pouco acima do centro, onde fica o rosto.
        escala = max(width / fundo_foto.width, height / fundo_foto.height)
        nova = (max(width, round(fundo_foto.width * escala)), max(height, round(fundo_foto.height * escala)))
        fundo_foto = fundo_foto.resize(nova, Image.Resampling.LANCZOS)
        x0 = (nova[0] - width) // 2
        y0 = round((nova[1] - height) * 0.4)
        canvas = fundo_foto.crop((x0, y0, x0 + width, y0 + height))
        # Véu ameixa: leve no topo (logo e interface), nada no meio (rosto) e
        # forte na metade de baixo, onde o texto branco precisa ler.
        veu = Image.new("RGBA", (1, height), (0, 0, 0, 0))
        for linha_y in range(height):
            t = linha_y / height
            if t < 0.22:
                a = 150 * (1 - t / 0.22) ** 1.4
            elif t < 0.42:
                a = 0
            elif t < 0.72:
                a = 238 * ((t - 0.42) / 0.30) ** 1.2
            else:
                a = 238
            veu.putpixel((0, linha_y), (*arte.PLUM, round(a)))
        canvas = Image.alpha_composite(canvas, veu.resize((width, height), Image.Resampling.NEAREST))
    else:
        canvas = arte._brand_gradient(width, height, palette)
        # O degradê é mais vivo em cima, justo onde vai o logo, e o "4" violeta do
        # logo some sobre violeta. Um véu escuro no topo devolve o contraste e ainda
        # ajuda a interface do Instagram a ler.
        veu = Image.new("RGBA", (1, height), (0, 0, 0, 0))
        faixa = round(height * 0.34)
        for linha_y in range(faixa):
            veu.putpixel((0, linha_y), (*fundo_caixa, round(215 * (1 - linha_y / faixa) ** 1.3)))
        canvas = Image.alpha_composite(canvas, veu.resize((width, height), Image.Resampling.NEAREST))
        canvas = Image.alpha_composite(canvas, arte._curva_de_canto(width, height, acento if palette else LILAS))
    draw = ImageDraw.Draw(canvas)

    margin = round(width * 0.08)
    content_width = width - margin * 2
    # No story, topo e base são da interface do Instagram; no carrossel, não.
    top_safe = round(height * (0.135 if story_layout else 0.07))
    bottom_safe = round(height * (0.14 if story_layout else 0.065))

    # ── topo: logo à esquerda, selo da data à direita ──
    logo = Image.open(io.BytesIO(logo_content)).convert("RGBA")
    logo = logo.crop(logo.getbbox() or (0, 0, logo.width, logo.height))
    logo_w = round(width * 0.27)
    logo = logo.resize((logo_w, round(logo.height * logo_w / logo.width)), Image.Resampling.LANCZOS)
    canvas.alpha_composite(logo, (margin, top_safe))

    selo = " ".join(str((palette or {}).get("nome", "")).split()).upper()[:18]
    if selo:
        fonte = arte._font(round(height * 0.0165), "ExtraBold")
        ascent, descent = fonte.getmetrics()
        largura = sum(round(draw.textlength(letra, font=fonte) * 1.08) for letra in selo)
        pad_x, pad_y = round(width * 0.022), round(height * 0.0075)
        caixa_h = ascent + descent + pad_y * 2
        x0 = width - margin - largura - pad_x * 2
        y0 = top_safe + (logo.height - caixa_h) // 2
        camada, pincel = _camada(canvas)
        pincel.rounded_rectangle((x0, y0, x0 + largura + pad_x * 2, y0 + caixa_h),
                                 radius=round(caixa_h * 0.28), fill=(*acento, 255))
        canvas = Image.alpha_composite(canvas, camada)
        draw = ImageDraw.Draw(canvas)
        cx = x0 + pad_x
        for letra in selo:
            draw.text((cx, y0 + pad_y), letra, font=fonte, fill=(255, 255, 255, 255))
            cx += round(draw.textlength(letra, font=fonte) * 1.08)

    # ── base: a chamada, em pílula, acima da barra de resposta ──
    texto_cta = " ".join((cta or arte.STORY_SITE_URL).split())[:36]
    cta_font = arte._font(round(height * 0.0215), "Bold")
    ascent, descent = cta_font.getmetrics()
    pad_x, pad_y = round(width * 0.036), round(height * 0.0105)
    cta_h = ascent + descent + pad_y * 2
    cta_y = height - bottom_safe - cta_h
    camada, pincel = _camada(canvas)
    pincel.rounded_rectangle(
        (margin, cta_y, margin + round(draw.textlength(texto_cta, font=cta_font)) + pad_x * 2, cta_y + cta_h),
        radius=cta_h // 2, fill=(255, 255, 255, 255),
    )
    canvas = Image.alpha_composite(canvas, camada)
    draw = ImageDraw.Draw(canvas)
    draw.text((margin + pad_x, cta_y + pad_y), texto_cta, font=cta_font, fill=(*fundo_caixa, 255))
    if cta and cta.strip().lower() != arte.STORY_SITE_URL:
        url_font = arte._font(round(height * 0.0175), "SemiBold")
        u_ascent, u_descent = url_font.getmetrics()
        draw.text(
            (width - margin - round(draw.textlength(arte.STORY_SITE_URL, font=url_font)),
             cta_y + (cta_h - (u_ascent + u_descent)) // 2),
            arte.STORY_SITE_URL, font=url_font, fill=(235, 225, 255, 230),
        )

    area_top = top_safe + logo.height + round(height * 0.038)
    area_bottom = cta_y - round(height * 0.028)
    com_foto = bool(photo)

    # ── miolo: desenhado duas vezes. A primeira só mede, para centralizar. ──
    # Sem sentence_case: ele baixa tudo depois da primeira letra e estragava
    # "Papai Noel", o início da frase depois de "?" e o "2. Crachá" do carrossel.
    # Aqui o texto já vem escrito à mão; só garante a maiúscula inicial.
    gancho = " ".join(normalize_pt_br_text(headline).split())[:90]
    gancho = gancho[:1].upper() + gancho[1:]
    numero = normalize_pt_br_text(number)
    contexto = normalize_pt_br_text(context)
    apoio = normalize_pt_br_text(support)
    if apoio and arte._echoes(gancho, apoio):
        apoio = ""
    topicos = [normalize_pt_br_text(item) for item in (bullets or []) if item][:4]
    # Com foto, o produto é a peça: o texto encolhe para sobrar pelo menos um
    # quarto da altura para ele. Apoio e tópicos juntos não cabem, ficam os tópicos.
    if com_foto:
        topicos = topicos[:2]
        if topicos:
            apoio = ""
    rotulo = normalize_pt_br_text(label).upper()[:34]

    def miolo(canvas: Image.Image, y: int, desenhar: bool) -> tuple[Image.Image, int]:
        draw = ImageDraw.Draw(canvas)
        if rotulo:
            fonte = arte._font(round(height * 0.0175), "Bold")
            if desenhar:
                y = arte._pill(canvas, draw, margin, y, rotulo, fonte,
                               round(width * 0.028), round(height * 0.008))
            else:
                a, d = fonte.getmetrics()
                y += a + d + round(height * 0.008) * 2
            y += round(height * 0.026)
        if numero:
            fonte = arte._font(round(height * 0.07), "ExtraBold")
            for corpo in range(round(height * 0.135), round(height * 0.06), -4):
                candidata = arte._font(corpo, "ExtraBold")
                if draw.textlength(numero, font=candidata) <= content_width:
                    fonte = candidata
                    break
            a, d = fonte.getmetrics()
            if desenhar:
                draw.text((margin, y - round(a * 0.12)), numero, font=fonte, fill=(255, 255, 255, 255))
            y += round((a + d) * 0.86)
            if contexto:
                fonte = arte._font(round(height * 0.0245), "Medium")
                a, d = fonte.getmetrics()
                for linha in arte._wrap_headline(draw, contexto, fonte, content_width)[:3]:
                    if desenhar:
                        draw.text((margin, y), linha, font=fonte, fill=(232, 220, 255, 255))
                    y += a + d
            y += round(height * 0.034)
        canvas, y = _titulo_em_caixas(
            canvas, gancho, margin, y, content_width, round(height * (0.19 if com_foto else 0.27)),
            round(height * (0.044 if numero or com_foto else 0.056)), round(height * 0.028),
            acento, fundo_caixa, destaque, desenhar,
        )
        draw = ImageDraw.Draw(canvas)
        if apoio:
            fonte = arte._font(round(height * 0.0235), "Medium")
            a, d = fonte.getmetrics()
            y += round(height * 0.024)
            for linha in arte._wrap_headline(draw, apoio, fonte, content_width)[:3]:
                if desenhar:
                    draw.text((margin, y), linha, font=fonte, fill=(236, 226, 255, 255))
                y += a + d
        if topicos:
            fonte = arte._font(round(height * 0.0225), "SemiBold")
            a, d = fonte.getmetrics()
            marca = round(height * 0.0105)
            recuo = marca * 2 + round(width * 0.022)
            y += round(height * 0.03)
            for item in topicos:
                linhas = arte._wrap_headline(draw, item, fonte, content_width - recuo)[:2]
                if desenhar:
                    arte._draw_check(draw, margin, y + (a + d) // 2, marca)
                    for n, linha in enumerate(linhas):
                        draw.text((margin + recuo, y + n * (a + d)), linha, font=fonte, fill=(245, 240, 255, 255))
                y += (a + d) * len(linhas) + round(height * 0.014)
            y -= round(height * 0.014)
        if source:
            fonte = arte._font(round(height * 0.0145), "Medium")
            a, d = fonte.getmetrics()
            y += round(height * 0.022)
            if desenhar:
                draw.text((margin, y), f"Fonte: {normalize_pt_br_text(source)}", font=fonte, fill=(214, 198, 245, 220))
            y += a + d
        return canvas, y

    _, fim = miolo(canvas, area_top, False)
    altura_miolo = fim - area_top

    produto = None
    if photo:
        produto = Image.open(io.BytesIO(photo)).convert("RGBA")
        if produto.getbbox() is None:
            produto = None

    if produto is not None:
        canvas, fim = miolo(canvas, area_top, True)
        foto_top = fim + round(height * 0.03)
        foto_h = area_bottom - foto_top
        if foto_h >= round(height * 0.14):
            encaixada = arte._fit_product(produto, content_width, foto_h)
            x = (
                width - margin - encaixada.width
                if encaixada.height > encaixada.width * 1.4
                else margin + (content_width - encaixada.width) // 2
            )
            canvas.alpha_composite(encaixada, (x, foto_top + (foto_h - encaixada.height) // 2))
    else:
        # Um pouco acima do centro: o olho lê o story de cima, e bloco no meio
        # exato parece ter escorregado. Com foto de fundo, o bloco encosta na
        # base: o rosto fica no terço de cima e texto nenhum pode cobri-lo.
        livre = max(0, area_bottom - area_top - altura_miolo)
        posicao = anchor or ("bottom" if fundo_foto is not None else "")
        fator = {"top": 0.0, "bottom": 1.0}.get(posicao, 0.42)
        canvas, _ = miolo(canvas, area_top + round(livre * fator), True)

    saida = io.BytesIO()
    arte._film_grain(canvas.convert("RGB")).save(saida, format="PNG", optimize=True)
    return saida.getvalue()
