"""Posts de feed (1080x1350) de janeiro e fevereiro de 2027, seguindo os vídeos da equipe.

Uso: python lote_jan_fev_posts.py  (grava em reels/prontos/jan-fev/posts)
Falas: só as do indice.json (sem v04, v05, v09). Fotos: frames_humanos.
Números: só RISK_FACTS e PRODUCT_CATALOG.
"""
import io
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))
from PIL import Image, ImageDraw  # noqa: E402

from app.services import marketing_story_templates as st  # noqa: E402
from app.services.marketing_brand_system import PRODUCT_CATALOG as P, RISK_FACTS as F  # noqa: E402

OUT = RAIZ / "reels" / "prontos" / "jan-fev" / "posts"
OUT.mkdir(parents=True, exist_ok=True)
FRAMES = RAIZ / "reels" / "trabalho" / "frames_fotos"  # fotos reais da equipe, não quadro de vídeo (pedido de 30/11/2026)
logo = (RAIZ / "frontend/public/Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
TAGS = "#controledeponto #pontoeletronico #departamentopessoal #rh #portaria671"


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


POSTS = [
    ("2027-01-02", "foto + citação", "v23_1 (Larissa)",
     dict(headline="“Perde mais tempo conferindo ponto do que fazendo a empresa crescer.”",
          support="Larissa, 4Core", background=foto("v23_1")),
     "Conferir ponto à mão",
     "Funcionário reclamando, RH perdido, atrasos e planilhas confusas. A Larissa já ouviu essa história "
     "muitas vezes, e o fim dela é sempre o mesmo: o dono da empresa virando conferente de batida.\n\n"
     "Ponto bem configurado devolve esse tempo.\n\nEnvie para aquele empresário que passa o fim do mês "
     "conferindo planilha.\n\n" + TAGS),
    ("2027-01-09", "número", "sem foto",
     dict(headline="Três modelos de relógio. Só um faz tudo isso.", label="Portaria 671",
          number=F[1]["numero"], context=F[1]["contexto"], source=F[1]["fonte"],
          bullets=["REP-A, REP-P e REP-C", "O REP-P é integrado à folha", "Com reconhecimento facial"]),
     "Os 3 modelos da Portaria 671",
     "A 671 define os modelos de relógio eletrônico: REP-A, REP-P e REP-C. O mais moderno é o REP-P, "
     "integrado à folha e com reconhecimento facial.\n\nVocê sabe qual modelo a sua empresa usa hoje? "
     "Conta aqui nos comentários.\n\n" + TAGS),
    ("2027-01-12", "produto", "foto do REP-P facial",
     dict(headline="O rosto virou a batida", label=P[0]["name"], bullets=P[0]["selos"],
          photo=st.local_product_photo(P[0])),
     "REP-P facial",
     "Sem crachá esquecido, sem digital que não lê. No REP-P facial, quem bate o ponto é o próprio rosto, "
     "com conformidade com a Portaria 671 e certificado pelo MTE.\n\nEnvie para quem cuida do ponto aí "
     "na sua empresa.\n\n" + TAGS),
    ("2027-01-20", "foto + problema", "v07_2 (Thay)",
     dict(headline="Suporte que some quando o ponto trava", bullets=["Suporte falho", "Falta de orientação", "Serviço que não atende o dia a dia"],
          background=foto("v07_2")),
     "Suporte que some",
     "A Thay resumiu o que muita empresa vive: suporte falho, falta de orientação e um serviço que não "
     "atende o dia a dia. O resultado é gestor perdido, sem clareza e sem apoio real.\n\n"
     "Qual desses três você já viveu? Comenta aqui.\n\n" + TAGS),
    ("2027-01-22", "pergunta", "sem foto",
     dict(headline="Já pensou abrir o sistema e estar tudo funcionando?", label="Pergunta sincera",
          support="Horários organizados, equipe alinhada e suporte rápido.", cta="Responda nos comentários"),
     "Sistema funcionando",
     "Quando a empresa não tem um sistema confiável, o problema não é o relógio, é o desgaste.\n\n"
     "Sim ou não: hoje você abre o seu sistema de ponto tranquilo? Responde aqui embaixo.\n\n" + TAGS),
    ("2027-01-29", "número", "sem foto",
     dict(headline="Medo de processo por erro no ponto?", label="O que está em jogo",
          number=F[0]["numero"], context=F[0]["contexto"], source=F[0]["fonte"]),
     "Multa por ponto irregular",
     "Marcação errada, horas extras descontroladas, funcionário contestando horário e sistema falhando. "
     "Cada item desses vira risco quando chega a fiscalização ou uma reclamatória.\n\n"
     "Envie para quem fecha o ponto da sua empresa.\n\n" + TAGS),
    ("2027-02-03", "foto + citação", "v02_19 (Larissa)",
     dict(headline="Do outro lado do suporte tem gente", label="Suporte 4Core",
          support="“Atendimento 100% humanizado.” Larissa, 4Core",
          photo=mini("v02_19")),
     "Suporte humanizado",
     "Ligou, alguém atende. Mandou mensagem, alguém responde. Do suporte ao pós-venda, quem fala com "
     "você é gente da equipe.\n\nMarque aqui quem já esperou dias por um retorno do suporte do ponto.\n\n"
     + TAGS),
    ("2027-02-08", "produto", "foto do App TopPonto",
     dict(headline="Trabalha no Carnaval? A batida vai no bolso", label=P[2]["name"], bullets=P[2]["selos"],
          photo=st.local_product_photo(P[2]), palette={"nome": "Carnaval"}),
     "App TopPonto no Carnaval",
     "Tem equipe que não para no Carnaval: evento, loja, entrega, plantão. Com o App TopPonto a batida "
     "sai do celular, com foto e localização.\n\nEnvie para o gestor que vai ter gente trabalhando "
     "nesses dias.\n\n" + TAGS),
    ("2027-02-12", "foto + citação", "v19_0.3 (Larissa)",
     dict(headline="“Não adianta instalar um equipamento e esquecer a conformidade.”",
          support="Larissa, 4Core", photo=mini("v19_0.3")),
     "Equipamento e conformidade",
     "O relógio é a parte que todo mundo vê. A conformidade técnica e jurídica é a parte que protege a "
     "empresa, e é nela que a gente fica de olho depois da instalação.\n\nEnvie para quem acha que "
     "comprar o relógio resolveu tudo.\n\n" + TAGS),
    ("2027-02-18", "produto", "print do Ponto web TopPonto",
     dict(headline="O ponto da empresa inteira em uma tela", label=P[1]["name"], bullets=P[1]["selos"],
          support="Acesso de qualquer lugar do país.", photo=st.local_product_photo(P[1])),
     "Ponto web TopPonto",
     "Cadastro de colaboradores, jornada e relatórios no mesmo lugar, acessando de qualquer local do país.\n\n"
     "Comenta \"quero ver\" que a gente te mostra como funciona.\n\n" + TAGS),
    ("2027-02-23", "foto + citação", "v20_7.2 (Thay)",
     dict(headline="“Mais que tecnologia, oferecemos confiança.”",
          support="Thay, 4Core", photo=mini("v20_7.2"), cta="Seu ponto está dentro da lei?"),
     "Confiança",
     "Suporte proativo, integração completa e conformidade real. É assim que a Thay descreve o que a "
     "4Core entrega.\n\nQuer saber se o seu ponto está realmente dentro da lei? Comenta \"quero\" ou "
     "envie para quem cuida do DP.\n\n" + TAGS),
]

plano, ims = [], []
# 29/01 (R$ 6 mil) saiu: já existe post com esse número (pedido de 30/11/2026).
POSTS = [p for p in POSTS if p[0] != "2027-01-29"]

for data, layout, origem, kw, titulo, legenda in POSTS:
    png = st.compose_story(logo, size=(1080, 1350), **kw)
    nome = f"{data}-post.png"
    (OUT / nome).write_bytes(png)
    assert len(png) < 4 * 1024 * 1024, nome
    assert "—" not in legenda + titulo + str(kw.get("headline")) + str(kw.get("support"))
    plano.append({"quando": f"{data}T15:00:00Z", "layout": "feed", "titulo": titulo,
                  "legenda": legenda, "arquivos": [nome]})
    ims.append((data, Image.open(io.BytesIO(png)).convert("RGB").resize((432, 540))))
    print(data, layout, origem, len(png) // 1024, "KB")

(OUT / "plano-posts.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
cols = 4
folha = Image.new("RGB", (cols * 448 + 16, ((len(ims) + cols - 1) // cols) * 580 + 16), (240, 240, 240))
d = ImageDraw.Draw(folha)
for i, (data, im) in enumerate(ims):
    x, y = 16 + (i % cols) * 448, 16 + (i // cols) * 580
    folha.paste(im, (x, y))
    d.text((x, y + 545), data, fill=(0, 0, 0))
folha.save(OUT / "folha-posts.jpg", quality=88)
