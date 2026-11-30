"""Lote de stories com lado humano: humor de DP, foto da equipe e falas reais.

Uso: python lote_humanos.py  (grava em reels/prontos/stories-humanos)
Fotos da equipe: quadros tirados dos brutos em reels/trabalho/frames_humanos.
Citações: só falas que estão no indice.json (v16 Larissa, v20 Thay, v15, v19).
Números: só RISK_FACTS e PRODUCT_CATALOG.
"""
import io
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))
from PIL import Image  # noqa: E402

from app.services import marketing_seasonal as sz  # noqa: E402
from app.services import marketing_story_templates as st  # noqa: E402
from app.services.marketing_brand_system import PRODUCT_CATALOG as P, RISK_FACTS as F  # noqa: E402

OUT = RAIZ / "reels" / "prontos" / "stories-humanos"
OUT.mkdir(parents=True, exist_ok=True)
FRAMES = RAIZ / "reels" / "trabalho" / "frames_fotos"  # fotos reais da equipe, não quadro de vídeo (pedido de 30/11/2026)
logo = (RAIZ / "frontend/public/Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
natal = next(
    x for v in vars(sz).values()
    if isinstance(v, list) and v and isinstance(v[0], dict) and "paleta" in v[0]
    for x in v if x["key"] == "natal"
)
pal = {"nome": "Natal"}  # sem vermelho: a Andressa vetou em 30/11/2026, fica só o selo


def foto(nome: str) -> bytes:
    return (FRAMES / f"{nome}.jpg").read_bytes()


def mini(nome: str) -> bytes:
    """A foto como miniatura (recorte 4:5 do rosto ao peito), para entrar na arte
    com canto arredondado em vez de ocupar a tela toda."""
    import io as _io
    from PIL import Image as _Im
    im = _Im.open(FRAMES / f"{nome}.jpg")
    w, h = im.size
    alto = int(w * 1.25)
    topo = int(h * 0.12)
    out = _io.BytesIO()
    im.crop((0, topo, w, topo + alto)).save(out, "JPEG", quality=92)
    return out.getvalue()


ouvido = "Ouvido no DP"
seqs = {
    "seq1-dezembro-no-dp": [
        dict(headline="Coisas que o DP ouve em dezembro", label="Série de fim de ano",
             support="Toque para o lado e veja quantas você já ouviu.", palette=pal),
        dict(headline="“Esqueci de bater, mas eu vim, juro.”", label=ouvido,
             support="Com o App TopPonto, a batida sai do celular, com foto e localização.", palette=pal),
        dict(headline="“O relógio comeu minha digital.”", label=ouvido,
             bullets=["No REP-P facial, o rosto é a digital", P[0]["selos"][0]],
             photo=st.local_product_photo(P[0]), palette=pal),
        dict(headline="“Papai Noel conta como hora extra?”", label=ouvido,
             support="Só se ele bater o ponto. O resto da equipe a gente ajuda a registrar certinho.",
             cta="Envie para quem fecha o ponto", palette=pal),
    ],
    "seq2-pov-dia-30": [
        dict(headline="POV: dia 30 e o RH descobrindo as batidas ajustadas à mão", label="POV"),
        dict(headline="Dia 30 sem susto no fechamento", label=P[1]["name"],
             bullets=P[1]["selos"], photo=st.local_product_photo(P[1])),
        dict(headline="Ponto irregular não é só dor de cabeça", label="O que está em jogo",
             number=F[0]["numero"], context=F[0]["contexto"], source=F[0]["fonte"],
             cta="Peça um diagnóstico"),
    ],
    "seq3-gente-4core": [
        dict(headline="Do outro lado do suporte tem gente", label="Por trás da 4Core",
             support="Atendimento 100% humanizado, do suporte ao pós-venda.",
             background=foto("v02_3")),
        dict(headline="“Transformar o relógio de ponto em um ativo de segurança, e não em uma dor.”",
             support="Larissa, 4Core", photo=mini("v19_6.2")),
        dict(headline="“Mais que tecnologia, oferecemos confiança.”",
             support="Thay, 4Core", photo=mini("v20_7.2"), cta="Fale com a gente"),
    ],
    "seq4-conversa": [
        dict(headline="Qual desculpa você mais ouve no DP?", label="Enquete",
             support="Vote na figurinha aqui embaixo.", anchor="top"),
        dict(headline="Seu ponto está dentro da lei?",
             support="Fale com uma de nossas especialistas.",
             background=foto("v02_19"), cta="Chame no direct"),
    ],
}

for nome, pecas in seqs.items():
    ims = []
    for i, k in enumerate(pecas, 1):
        png = st.compose_story(logo, **k)
        (OUT / f"{nome}-{i}.png").write_bytes(png)
        ims.append(Image.open(io.BytesIO(png)).resize((432, 768)))
    folha = Image.new("RGB", (len(ims) * 448 + 16, 800), (240, 240, 240))
    for i, im in enumerate(ims):
        folha.paste(im, (16 + i * 448, 16))
    folha.save(OUT / f"{nome}-folha.jpg", quality=88)
    print(nome, len(pecas))
