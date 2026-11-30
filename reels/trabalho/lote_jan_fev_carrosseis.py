"""Carrosséis de janeiro e fevereiro de 2027 (4:5), montados a partir dos vídeos da 4Core.

Uso: python lote_jan_fev_carrosseis.py  (grava em reels/prontos/jan-fev/carrosseis)
Falas: só o que está no indice.json (v03, v06, v07, v08, v12, v13, v15, v16, v17, v18,
v19, v20, v21, v22, v23, v24). Números: só RISK_FACTS e PRODUCT_CATALOG.
Fotos: quadros de reels/trabalho/frames_humanos (Larissa: v02, v12, v16, v19, v23;
Thay: v07, v20). Texto sempre na metade de baixo quando há foto de fundo.
"""
import io
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))
from PIL import Image  # noqa: E402

from app.services import marketing_story_templates as st  # noqa: E402
from app.services.marketing_brand_system import PRODUCT_CATALOG as P, RISK_FACTS as F  # noqa: E402

OUT = RAIZ / "reels" / "prontos" / "jan-fev" / "carrosseis"
OUT.mkdir(parents=True, exist_ok=True)
FRAMES = RAIZ / "reels" / "trabalho" / "frames_fotos"  # fotos reais da equipe, não quadro de vídeo (pedido de 30/11/2026)
logo = (RAIZ / "frontend/public/Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
SIZE = (1080, 1350)
ENVIO = "Envie para quem fecha o ponto"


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


def prod(i: int) -> bytes:
    return st.local_product_photo(P[i])


# Variações de roxo para cada carrossel ter cara própria (nunca vermelho).
ROXO_FUNDO = {"acento": "#5B21B6", "fundo": "#0E001A", "fundo_2": "#2A0A4A", "apoio": "#D6B4FF"}
ROXO_LILAS = {"acento": "#9D4EDD", "fundo": "#12001F", "fundo_2": "#3C096C", "apoio": "#E0C3FC"}
TAGS = "#controledeponto #pontoeletronico #departamentopessoal #rh #portaria671"


def n(i: int, total: int) -> str:
    return f"{i} de {total}"


CARROSSEIS = [
    {
        "data": "2027-01-06",
        "titulo": "REP-A, REP-P ou REP-C: qual é o seu?",
        "paleta": None,
        "cards": [
            dict(headline="REP-A, REP-P ou REP-C: você sabe qual é o seu ponto?",
                 label="Arraste para o lado", background=foto("v19_0.3")),
            dict(headline="A Portaria 671 definiu três tipos de relógio de ponto", label=n(1, 4),
                 number=F[1]["numero"], context=F[1]["contexto"], source=F[1]["fonte"]),
            dict(headline="REP-C: o relógio convencional", label=n(2, 4),
                 support="O equipamento físico, instalado na empresa, feito só para registrar o ponto."),
            dict(headline="REP-A: o registro alternativo", label=n(3, 4),
                 support="Só vale quando está autorizado em acordo ou convenção coletiva de trabalho."),
            dict(headline="REP-P: o ponto via programa", label=n(4, 4),
                 bullets=["Integrado à folha", "Com reconhecimento facial"], photo=prod(0)),
            dict(headline="Qual desses está aí na sua empresa?",
                 support="Conta nos comentários. Na dúvida, fale com uma de nossas especialistas.",
                 photo=mini("v19_4.5"), cta=ENVIO),
        ],
        "legenda": (
            "REP-A, REP-P ou REP-C: você sabe qual é o seu ponto?\n\n"
            "A Portaria 671 definiu três tipos de registrador eletrônico de ponto:\n"
            "• REP-C: o relógio convencional, equipamento físico na empresa\n"
            "• REP-A: o alternativo, que depende de acordo ou convenção coletiva\n"
            "• REP-P: o ponto via programa, integrado à folha e com reconhecimento facial\n\n"
            "Qual desses está aí na sua empresa? Conta nos comentários e envie para quem cuida do ponto.\n\n"
            + TAGS
        ),
    },
    {
        "data": "2027-01-15",
        "titulo": "Do zero ao controle total",
        "paleta": ROXO_FUNDO,
        "cards": [
            dict(headline="Do zero ao controle total: como é implantar o ponto com a 4Core",
                 label="Arraste para o lado", background=foto("v12_3")),
            dict(headline="Passo 1. Diagnóstico rápido", label=n(1, 5),
                 support="A gente ouve, entende a rotina da empresa e indica a solução que encaixa."),
            dict(headline="Passo 2. Escolha das ferramentas", label=n(2, 5),
                 bullets=["Software de gerenciamento", "Aplicativo para registro de ponto",
                          "Equipamento com reconhecimento facial ou biometria"]),
            dict(headline="Passo 3. Cadastro dos colaboradores", label=n(3, 5),
                 support="Implantação completa, com a equipe cadastrada antes da primeira batida."),
            dict(headline="Passo 4. Acesso de qualquer lugar", label=n(4, 5),
                 bullets=["Acesse de qualquer local do país", P[1]["selos"][0]], photo=prod(1)),
            dict(headline="Passo 5. Suporte ágil depois da instalação", label=n(5, 5),
                 support="Atendimento 100% humanizado, do suporte ao pós-venda.",
                 photo=mini("v12_6.6")),
            dict(headline="Quer começar do zero com a gente?",
                 support="Deixe seu contato nos comentários para um diagnóstico rápido. Ou envie para quem fecha o ponto.",
                 cta="Fale com a 4Core"),
        ],
        "legenda": (
            "Do zero ao controle total: como é implantar o ponto com a 4Core.\n\n"
            "1. Diagnóstico rápido da rotina da empresa\n"
            "2. Escolha das ferramentas: software, app e equipamento facial ou biométrico\n"
            "3. Cadastro dos colaboradores\n"
            "4. Acesso de qualquer local do país\n"
            "5. Suporte ágil e humanizado depois da instalação\n\n"
            "Deixe seu contato nos comentários ou envie para quem fecha o ponto aí.\n\n" + TAGS
        ),
    },
    {
        "data": "2027-01-27",
        "titulo": "O problema não é o relógio, é o desgaste",
        "paleta": ROXO_LILAS,
        "cards": [
            dict(headline="O problema não é o relógio. É o desgaste.",
                 label="Arraste para o lado", background=foto("v23_1")),
            dict(headline="Mais tempo conferindo ponto do que fazendo a empresa crescer",
                 label="Sem sistema confiável"),
            dict(headline="Funcionário contestando horário", label="Sem sistema confiável",
                 support="Marcação errada e hora extra descontrolada viram discussão no fim do mês."),
            dict(headline="RH perdido em planilha confusa", label="Sem sistema confiável",
                 support="Atraso, ajuste e reclamação, tudo em arquivos que não conversam."),
            dict(headline="E o medo de um processo por erro no ponto", label="Sem sistema confiável",
                 number=F[0]["numero"], context=F[0]["contexto"], source=F[0]["fonte"]),
            dict(headline="Já pensou abrir o sistema e estar tudo funcionando?",
                 label="Com sistema confiável",
                 bullets=["Horários organizados", "Equipe alinhada", "Suporte rápido",
                          "Sem dor de cabeça no fechamento"]),
            dict(headline="“Não instalamos só um relógio de ponto, devolvemos a tranquilidade.”",
                 support="Larissa, 4Core", photo=mini("v23_14"), cta=ENVIO),
        ],
        "legenda": (
            "O problema não é o relógio. É o desgaste.\n\n"
            "Quando a empresa não tem um sistema confiável:\n"
            "• mais tempo conferindo ponto do que fazendo a empresa crescer\n"
            "• funcionário contestando horário\n"
            "• RH perdido em planilha confusa\n"
            "• medo de processo trabalhista por erro no ponto\n\n"
            "Com o ponto em ordem: horários organizados, equipe alinhada e suporte rápido.\n\n"
            "Envie para quem fecha o ponto aí na sua empresa.\n\n" + TAGS
        ),
    },
    {
        "data": "2027-02-05",
        "titulo": "Comprou o ponto e o suporte sumiu?",
        "paleta": None,
        "cards": [
            dict(headline="Comprou o ponto e o suporte sumiu?", label="Arraste para o lado",
                 background=foto("v07_0.3")),
            dict(headline="1. Suporte falho", label="O que a gente mais ouve",
                 support="O problema aparece no dia do fechamento e ninguém atende."),
            dict(headline="2. Falta de orientação", label="O que a gente mais ouve",
                 support="O sistema foi instalado, mas ninguém explicou como usar no dia a dia."),
            dict(headline="3. Gestor perdido, sem apoio real", label="O que a gente mais ouve",
                 support="Um conjunto de frustrações que deixa o gestor sem clareza."),
            dict(headline="Foi desse cenário que nasceu a 4Core", label="O que a gente entrega",
                 bullets=["Suporte proativo", "Integração completa", "Conformidade real"],
                 photo=mini("v20_5")),
            dict(headline="“Nosso objetivo é ouvir, entender e atender o cliente.”",
                 support="Larissa, 4Core", photo=mini("v12_0.5")),
            dict(headline="Conhece alguém que resolve o ponto sozinho?",
                 support="Envie este post. E se for você, fale com a gente.", cta=ENVIO),
        ],
        "legenda": (
            "Comprou o ponto e o suporte sumiu?\n\n"
            "O que a gente mais ouve de quem chega na 4Core:\n"
            "1. Suporte falho\n"
            "2. Falta de orientação\n"
            "3. Gestor perdido, sem apoio real\n\n"
            "Foi desse cenário que nasceu a 4Core: suporte proativo, integração completa, "
            "conformidade real e atendimento 100% humanizado.\n\n"
            "Envie para quem resolve o ponto sozinho aí na sua empresa.\n\n" + TAGS
        ),
    },
    {
        "data": "2027-02-16",
        "titulo": "Instalou o relógio. E agora?",
        "paleta": ROXO_FUNDO,
        "cards": [
            dict(headline="Instalou o relógio de ponto. E agora?", label="Arraste para o lado",
                 background=foto("v16_2.5")),
            dict(headline="Não adianta instalar e esquecer a conformidade",
                 support="Técnica e jurídica. É aí que o ponto vira proteção ou vira problema."),
            dict(headline="1. Equipamento dentro da Portaria 671", label=n(1, 4),
                 bullets=P[0]["selos"], photo=prod(0)),
            dict(headline="2. Batida que chega na folha", label=n(2, 4),
                 support="Ponto integrado à folha evita digitar tudo de novo no fim do mês."),
            dict(headline="3. Relatórios de jornada prontos", label=n(3, 4),
                 bullets=P[1]["selos"], photo=prod(1)),
            dict(headline="4. Suporte de quem entende de ponto", label=n(4, 4),
                 support="Para o relógio ser um ativo de segurança, e não uma dor.",
                 photo=mini("v16_6.7")),
            dict(headline="Quer saber se o seu ponto está dentro da lei?",
                 support="Fale com uma de nossas especialistas. Ou envie para quem fecha o ponto.",
                 photo=mini("v02_19"), cta="Fale com a 4Core"),
        ],
        "legenda": (
            "Instalou o relógio de ponto. E agora?\n\n"
            "Não adianta instalar e esquecer a conformidade técnica e jurídica. Confira:\n"
            "1. Equipamento dentro da Portaria 671\n"
            "2. Batida que chega na folha\n"
            "3. Relatórios de jornada prontos\n"
            "4. Suporte de quem entende de ponto\n\n"
            "Quer saber se o seu ponto está dentro da lei? Comente aqui ou envie para quem fecha o ponto.\n\n"
            + TAGS
        ),
    },
    {
        "data": "2027-02-25",
        "titulo": "Qual ponto serve para a sua equipe?",
        "paleta": ROXO_LILAS,
        "cards": [
            dict(headline="Equipe presencial, externa ou mista: qual ponto serve para a sua?",
                 label="Arraste para o lado", background=foto("v20_0.3")),
            dict(headline="Equipe presencial: REP-P facial", label=n(1, 5),
                 bullets=[P[0]["resolve"], P[0]["selos"][0]], photo=prod(0)),
            dict(headline="Equipe na rua ou remota: App TopPonto", label=n(2, 5),
                 bullets=P[2]["selos"], photo=prod(2)),
            dict(headline="Quem fecha a folha: Ponto web TopPonto", label=n(3, 5),
                 bullets=[P[1]["resolve"], P[1]["selos"][1]], photo=prod(1)),
            dict(headline="Controle de acesso: catracas", label=n(4, 5),
                 support="Quem entra e quem sai, na mesma conversa da solução de ponto."),
            dict(headline="Equipe mista? Dá para combinar", label=n(5, 5),
                 support="Relógio facial na sede, app para quem está na rua e tudo no mesmo software."),
            dict(headline="Deixe seu contato e a gente faz um diagnóstico rápido",
                 support="Ou envie para quem fecha o ponto aí na sua empresa.",
                 photo=mini("v20_7.2"), cta="Fale com a 4Core"),
        ],
        "legenda": (
            "Equipe presencial, externa ou mista: qual ponto serve para a sua?\n\n"
            "• Presencial: REP-P facial, registro sem contato\n"
            "• Na rua ou remota: App TopPonto, com geolocalização e foto\n"
            "• Quem fecha a folha: Ponto web TopPonto, com relatórios de jornada prontos\n"
            "• Controle de acesso: catracas\n"
            "• Equipe mista: dá para combinar tudo\n\n"
            "Deixe seu contato nos comentários ou envie para quem fecha o ponto.\n\n" + TAGS
        ),
    },
]

plano = []
for car in CARROSSEIS:
    data, arquivos, ims, total = car["data"], [], [], 0
    for i, k in enumerate(car["cards"], 1):
        if car["paleta"]:
            k = {"palette": car["paleta"], **k}
        png = st.compose_story(logo, size=SIZE, **k)
        nome = f"{data}-{i:02d}.jpg"
        im = Image.open(io.BytesIO(png)).convert("RGB")
        im.save(OUT / nome, quality=88, optimize=True)
        total += (OUT / nome).stat().st_size
        arquivos.append(nome)
        ims.append(im.resize((324, 405)))
    assert total < 3.5 * 1024 * 1024, (data, total)
    sheet = Image.new("RGB", (len(ims) * 336 + 12, 430), (240, 240, 240))
    for i, im in enumerate(ims):
        sheet.paste(im, (12 + i * 336, 12))
    sheet.save(OUT / f"{data}-folha.jpg", quality=88)
    plano.append({"quando": f"{data}T22:00:00Z", "layout": "carousel", "titulo": car["titulo"],
                  "legenda": car["legenda"], "arquivos": arquivos})
    print(data, len(arquivos), "cards", round(total / 1024), "KB")

(OUT / "plano-carrosseis.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
texto = json.dumps(plano, ensure_ascii=False)
assert "—" not in texto and "ortini" not in texto
print("ok")
