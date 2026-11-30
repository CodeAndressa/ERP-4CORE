"""Monta um reel 1080x1920 na identidade da 4Core a partir dos vídeos brutos.

Uso: python montar_reel.py <spec.json> <saida.mp4>

O spec diz quais clipes entram (ids do indice.json), o gancho escrito que abre o
vídeo, o cartão final e correções de palavras que o transcritor errou. O script
corta o silêncio das pontas pelo tempo das palavras, normaliza o áudio, liga os
clipes com transição, põe o logo no topo, a legenda em caixas da marca e fecha
com um cartão no mesmo molde dos stories.

Regra do projeto: nenhum arquivo com "fortini" no nome entra, e nenhuma legenda
pode conter esse nome. O script recusa os dois casos.
"""
import io
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

from PIL import Image, ImageDraw  # noqa: E402

from app.services import marketing_content_service as arte  # noqa: E402
from app.services import marketing_story_templates as story  # noqa: E402

AQUI = Path(__file__).resolve().parent
BRUTOS = AQUI.parent / "brutos"
TMP = AQUI / "tmp"
LOGO = RAIZ / "frontend" / "public" / "Logo com Tipografia 4Core - Principal Transparente.png"
W, H, FPS = 1080, 1920, 30
XF = 0.35          # duração da transição entre clipes
CARTAO = 1.8       # cartão final curto: tela parada derruba o tempo assistido
PROIBIDO = ("fortini", "foritni")


def proibido(texto: str) -> bool:
    return any(p in texto.lower() for p in PROIBIDO)


TINTA = (44, 12, 82)   # vidro escurecido: o vídeo é claro e a letra é branca


def vidro_png(conteudo: Image.Image, destino: Path, pad_h: int, pad_v: int, raio: int) -> tuple[int, int]:
    """Grava a película de vidro com o conteúdo por cima, e a máscara ao lado.

    O desfoque do que está atrás é feito pelo ffmpeg, quadro a quadro, usando a
    máscara: é isso que faz a placa parecer vidro e não um retângulo colorido.
    """
    w, h = conteudo.width + pad_h * 2, conteudo.height + pad_v * 2
    w, h = w + w % 2, h + h % 2   # par: o recorte em yuv420p arredonda ímpar
    pelicula, mascara = story.vidro((w, h), raio, TINTA, 112)
    pelicula.alpha_composite(conteudo, (pad_h, pad_v))
    pelicula.save(destino)
    mascara.save(destino.with_suffix(".mask.png"))
    return w, h


def caixa_png(texto: str, corpo: int, destino: Path, largura_max: int = 900) -> tuple[int, int]:
    """Texto sobre uma placa de vidro, com o termo-chave em lilás."""
    fonte = arte._font(corpo, "ExtraBold")
    rascunho = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    linhas = arte._wrap_headline(rascunho, texto, fonte, largura_max)
    asc, desc = fonte.getmetrics()
    passo = round(corpo * 1.1)
    larg = max(round(rascunho.textlength(l, font=fonte)) for l in linhas)
    img = Image.new("RGBA", (larg + 4, passo * (len(linhas) - 1) + asc + desc + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    destacadas = arte._destaque(texto.split())
    i = 0
    for n, linha in enumerate(linhas):
        x, y = 0, n * passo
        for palavra in linha.split():
            cor = (*story.LILAS, 255) if i in destacadas else (255, 255, 255, 255)
            d.text((x + 2, y + 3), palavra, font=fonte, fill=(20, 4, 40, 120))
            d.text((x, y), palavra, font=fonte, fill=cor)
            x += round(d.textlength(palavra + " ", font=fonte))
            i += 1
    return vidro_png(img, destino, round(corpo * 0.55), round(corpo * 0.30), round(corpo * 0.62))


def frases(palavras: list[dict], max_palavras: int = 4, max_letras: int = 22) -> list[dict]:
    """Agrupa as palavras em trechos curtos, quebrando em pontuação e em pausa."""
    grupos, atual = [], []
    for p in palavras:
        letras = sum(len(x["w"]) + 1 for x in atual) + len(p["w"])
        pausa = atual and p["s"] - atual[-1]["e"] > 0.45
        if atual and (len(atual) >= max_palavras or letras > max_letras or pausa):
            grupos.append(atual)
            atual = []
        atual.append(p)
        if p["w"][-1] in ".?!":
            grupos.append(atual)
            atual = []
    if atual:
        grupos.append(atual)
    return [{"t": " ".join(x["w"] for x in g).rstrip(".,"), "s": g[0]["s"], "e": g[-1]["e"]} for g in grupos]


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    saida = Path(sys.argv[2])
    TMP.mkdir(exist_ok=True)
    indice = {i["id"]: i for i in json.loads((AQUI / "indice.json").read_text(encoding="utf-8"))}
    troca = {k.lower(): v for k, v in spec.get("corrigir", {}).items()}

    entradas, filtros, legendas = [], [], []
    relogio = 0.0
    # Acelera o clipe inteiro (vídeo e voz) quando a fala ficou arrastada.
    # Até 1,15 a voz ainda soa natural; acima disso fica com cara de acelerada.
    vel = float(spec.get("velocidade", 1.0))
    for n, pedido in enumerate(spec["clipes"]):
        # "v01" usa o clipe inteiro; "v01:3-12" usa da palavra 3 até antes da 12.
        # É assim que a versão curta pega só a frase forte de cada gravação.
        cid, _, faixa = pedido.partition(":")
        item = indice[cid]
        if proibido(item["arquivo"]):
            sys.exit(f"Clipe recusado: {item['arquivo']}")
        palavras = json.loads((AQUI / "words" / f"{cid}.words.json").read_text(encoding="utf-8"))
        if faixa:
            de, _, ate = faixa.partition("-")
            palavras = palavras[int(de or 0): int(ate) if ate else None]
        ini = max(0.0, palavras[0]["s"] - 0.18)
        fim = min(item["dur"], palavras[-1]["e"] + 0.30)
        dur = fim - ini
        entradas += ["-ss", f"{ini:.2f}", "-t", f"{dur:.2f}", "-i", str(BRUTOS / item["arquivo"])]
        hdr = item["arquivo"].upper().endswith(".MOV") and "larissa" not in item["arquivo"].lower()[:8] and "IMG_64" not in item["arquivo"]
        tom = "zscale=t=linear:npl=100,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:p=bt709:r=tv," if hdr else ""
        # Aproximação a cada frase nova, alternando: com uma câmera só, é o
        # corte que dá ritmo. O tempo aqui é o do clipe já aparado.
        inicios = [palavras[0]["s"]] + [
            palavras[k + 1]["s"] for k in range(len(palavras) - 1) if palavras[k]["w"][-1] in ".?!"
        ]
        inicios = [x - ini for x in inicios] + [dur]
        perto = "+".join(
            rf"between(t\,{inicios[k]:.2f}\,{inicios[k + 1]:.2f})"
            for k in range(1 if n % 2 == 0 else 0, len(inicios) - 1, 2)
        ) or "0"
        z = f"(1+0.13*({perto}))"
        filtros.append(
            f"[{n}:v]{tom}fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,"
            f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.30,setsar=1,format=yuv420p,setpts=(PTS-STARTPTS)/{vel},fps={FPS}[v{n}]"
        )
        filtros.append(f"[{n}:a]aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,asetpts=PTS-STARTPTS,atempo={vel}[a{n}]")
        for p in palavras:
            p["w"] = troca.get(p["w"].lower().strip(".,?!"), p["w"])
            p["s"], p["e"] = (p["s"] - ini) / vel + relogio, (p["e"] - ini) / vel + relogio
        legendas += frases([p for p in palavras if p["w"]])
        relogio += dur / vel - XF

    total_fala = relogio + XF
    n_clipes = len(spec["clipes"])

    # cartão final, no molde dos stories
    cartao = TMP / "cartao.png"
    cartao.write_bytes(story.compose_story(LOGO.read_bytes(), **spec["cartao"]))
    entradas += ["-loop", "1", "-t", f"{CARTAO + XF:.2f}", "-i", str(cartao)]
    entradas += ["-f", "lavfi", "-t", f"{CARTAO + XF:.2f}", "-i", "anullsrc=r=48000:cl=stereo"]
    ic, ia = n_clipes, n_clipes + 1
    filtros.append(f"[{ic}:v]fps={FPS},format=yuv420p,setsar=1[vc]")

    # encadeia as transições
    v, a, acumulado = "v0", "a0", 0.0
    passagens = []
    duracoes = []
    for n in range(n_clipes):
        duracoes.append(float(entradas[entradas.index("-t", n * 6) + 1]) / vel)
    for n in range(1, n_clipes):
        acumulado += duracoes[n - 1] - XF
        estilo = spec.get("transicao", "hblur")
        passagens.append(acumulado)
        filtros.append(f"[{v}][v{n}]xfade=transition={estilo}:duration={XF}:offset={acumulado:.2f}[x{n}]")
        filtros.append(f"[{a}][a{n}]acrossfade=d={XF}:c1=tri:c2=tri[y{n}]")
        v, a = f"x{n}", f"y{n}"
    filtros.append(f"[{v}][vc]xfade=transition=fade:duration={XF}:offset={total_fala - XF:.2f}[xf]")
    filtros.append(f"[{a}][{ia}:a]acrossfade=d={XF}[fala]")
    passagens.append(total_fala - XF)
    final = total_fala - XF + CARTAO

    # música por baixo da fala: abaixa sozinha quando há voz e sobe no cartão
    trilha = AQUI.parent / "trilhas" / spec.get("trilha", "trilha-4core.wav")
    sopro = AQUI.parent / "trilhas" / "passagem.wav"
    entradas += ["-stream_loop", "-1", "-i", str(trilha)]
    im = n_clipes + 2
    for _ in passagens:
        entradas += ["-i", str(sopro)]
    filtros.append(f"[fala]asplit[fala1][fala2]")
    filtros.append(
        f"[{im}:a]atrim=0:{final:.2f},volume={spec.get('volume_musica', 0.30)},"
        f"afade=t=in:d=0.6,afade=t=out:st={final - 0.9:.2f}:d=0.9[mus]"
    )
    filtros.append("[mus][fala2]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=320[musd]")
    sopros = ""
    for k, tp in enumerate(passagens):
        filtros.append(f"[{im + 1 + k}:a]adelay={int(max(0, tp - 0.12) * 1000)}:all=1,volume=0.5[s{k}]")
        sopros += f"[s{k}]"
    filtros.append(f"[fala1][musd]{sopros}amix=inputs={2 + len(passagens)}:normalize=0:duration=longest,alimiter=limit=0.95[af]")
    n_audio_extra = 1 + len(passagens)

    # varredura violeta que atravessa a tela em cada passagem
    faixa = Image.new("RGBA", (1500, H), (0, 0, 0, 0))
    linha = Image.new("RGBA", (1500, 1), (0, 0, 0, 0))
    for x in range(1500):
        forca = max(0.0, 1 - abs(x - 750) / 750) ** 1.6
        linha.putpixel((x, 0), (150 + round(70 * forca), 60 + round(120 * forca), 255, round(215 * forca)))
    faixa = linha.resize((1500, H), Image.Resampling.NEAREST).transform(
        (1500, H), Image.Transform.AFFINE, (1, 0.22, -210, 0, 1, 0), Image.Resampling.BILINEAR)
    faixa.save(TMP / "varredura.png")

    # camadas: logo, gancho e legendas
    camadas = []
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    logo = logo.resize((250, round(logo.height * 250 / logo.width)), Image.Resampling.LANCZOS)
    lw0, lh0 = vidro_png(logo, TMP / "logo.png", 30, 22, 30)
    camadas.append((TMP / "logo.png", 70, 250, 0.0, total_fala - XF, lw0, lh0))

    # Altura do texto: abaixo do rosto por padrão; quem enquadra a pessoa
    # baixa na tela (sentada atrás da mesa) passa "texto_y" menor no spec.
    texto_y = int(spec.get("texto_y", 1330))
    gancho_fim = min(spec.get("gancho_ate", 3.2), total_fala)
    if spec.get("gancho"):
        gw, gh = caixa_png(spec["gancho"], 84, TMP / "gancho.png", 880)
        # O gancho mora na faixa da legenda, abaixo do rosto: no topo ele tapava
        # a cara de quem fala em metade dos enquadramentos. Enquanto ele está na
        # tela, a legenda espera.
        camadas.append((TMP / "gancho.png", (W - gw) // 2, texto_y - gh // 2, 0.0, gancho_fim, gw, gh))
    else:
        gancho_fim = 0.0

    for k, f in enumerate(legendas):
        if spec.get("sem_legenda"):
            break
        if proibido(f["t"]):
            sys.exit(f"Legenda recusada: {f['t']}")
        fim = min(legendas[k + 1]["s"], f["e"] + 0.35) if k + 1 < len(legendas) else f["e"] + 0.2
        fim = min(fim, total_fala - XF)
        if fim <= gancho_fim:
            continue
        f["s"] = max(f["s"], gancho_fim)
        if fim <= f["s"]:
            continue
        lw, lh = caixa_png(f["t"], 62, TMP / f"leg{k:03d}.png", 900)
        camadas.append((TMP / f"leg{k:03d}.png", (W - lw) // 2, texto_y - lh // 2, f["s"], fim, lw, lh))

    # Cada placa: recorta o vídeo desfocado no lugar dela, aplica a máscara de
    # cantos arredondados, e põe a película com o texto por cima.
    n_cam = len(camadas)
    entradas += ["-i", str(TMP / "varredura.png")]
    iv = n_clipes + 2 + n_audio_extra
    filtros.append(f"[{iv}:v]split={len(passagens)}" + "".join(f"[w{k}]" for k in range(len(passagens))))
    xv = "xf"
    for k, tp in enumerate(passagens):
        t0, d = tp - 0.10, XF + 0.25
        filtros.append(
            f"[{xv}][w{k}]overlay=x='-1500+(t-{t0:.2f})/{d:.2f}*2600':y=0:"
            f"enable='between(t,{t0:.2f},{t0 + d:.2f})'[xw{k}]"
        )
        xv = f"xw{k}"
    filtros.append(f"[{xv}]split[m0][pb]")
    filtros.append("[pb]gblur=sigma=24[bl]")
    filtros.append(f"[bl]split={n_cam}" + "".join(f"[b{k}]" for k in range(n_cam)))
    atual = "m0"
    for k, (png, x, y, s, e, w, h) in enumerate(camadas):
        entradas += ["-i", str(png), "-i", str(png.with_suffix(".mask.png"))]
        ip = n_clipes + 3 + n_audio_extra + k * 2
        liga = f"enable='between(t,{s:.2f},{e:.2f})'"
        filtros.append(f"[b{k}]crop={w}:{h}:{x}:{y}[c{k}]")
        filtros.append(f"[{ip + 1}:v]format=gray[k{k}]")
        filtros.append(f"[c{k}][k{k}]alphamerge[g{k}]")
        filtros.append(f"[{atual}][g{k}]overlay={x}:{y}:{liga}[t{k}]")
        filtros.append(f"[t{k}][{ip}:v]overlay={x}:{y}:{liga}[o{k}]")
        atual = f"o{k}"

    roteiro = TMP / "filtro.txt"
    roteiro.write_text(";\n".join(filtros), encoding="utf-8")
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros),
           "-map", f"[{atual}]", "-map", "[af]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
           "-t", f"{total_fala - XF + CARTAO:.2f}", str(saida)]
    subprocess.run(cmd, check=True)
    print("ok", saida, f"{total_fala - XF + CARTAO:.1f}s", len(legendas), "legendas")
    for f in legendas:
        print(f"  {f['s']:5.2f}  {f['t']}")


if __name__ == "__main__":
    main()
