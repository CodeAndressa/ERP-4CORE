"""Preenche com story os dias de dez/2026 a fev/2027 que estão sem story no ERP.

Dia com post no feed ganha um story "post novo no feed" com a arte do post em
miniatura. Dia sem nada ganha um story próprio da lista CONTEUDOS (dica, verdadeiro
ou falso, produto, equipe, pergunta para o direct). Tudo às 12h de Brasília.
Uso: python lote_stories_vazios.py   (gera os PNG e o plano; agendar com agendar_planos.py)
"""
import datetime as dt
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

from PIL import Image  # noqa: E402

from app.services import marketing_story_templates as st  # noqa: E402
from app.services.marketing_brand_system import PRODUCT_CATALOG as P  # noqa: E402

API = "https://4core-backend.vercel.app/marketing/content"
OUT = RAIZ / "reels" / "prontos" / "jan-fev" / "stories"
OUT.mkdir(parents=True, exist_ok=True)
FOTOS = RAIZ / "reels" / "trabalho" / "frames_fotos"
LOGO = (RAIZ / "frontend" / "public" / "Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
SP = ZoneInfo("America/Sao_Paulo")


def mini(nome: str) -> bytes:
    im = Image.open(FOTOS / f"{nome}.jpg")
    w, h = im.size
    topo = int(h * 0.12)
    buf = io.BytesIO()
    im.crop((0, topo, w, topo + int(w * 1.25))).save(buf, "JPEG", quality=92)
    return buf.getvalue()


def foto_real(arquivo: str) -> bytes:
    """Foto inteira da pasta fotos/, recortada 4:5 ao redor do centro de cima."""
    im = Image.open(RAIZ / "reels" / "trabalho" / "fotos" / arquivo).convert("RGB")
    w, h = im.size
    alto = int(w * 1.25)
    topo = max(0, min(h - alto, int(h * 0.30)))
    buf = io.BytesIO()
    im.crop((0, topo, w, topo + alto)).save(buf, "JPEG", quality=90)
    return buf.getvalue()


# Dias sem nada recebem estes, na ordem. Regras citadas com a mesma fonte das
# pílulas; nada de número que não esteja na lei ou no catálogo.
CONTEUDOS = [
    dict(label="Verdadeiro ou falso?", headline="Toda empresa é obrigada a ter ponto?",
         support="Falso. A obrigação vale para estabelecimentos com mais de 20 trabalhadores.",
         source="CLT, art. 74, § 2º"),
    dict(label=P[0]["name"], headline="Batida com o rosto, sem crachá", bullets=P[0]["selos"],
         photo=st.local_product_photo(P[0]), cta="Peça uma demonstração"),
    dict(label="Dica de fechamento", headline="Confira o espelho de ponto antes de fechar a folha",
         support="Erro achado antes do fechamento é ajuste. Depois, vira retrabalho e contestação."),
    dict(label="Quem atende você", headline="Do outro lado do suporte tem gente",
         support="Atendimento 100% humanizado, do suporte ao pós-venda.", photo=mini("v12_3")),
    dict(label="Responde no direct", headline="Qual é a maior dor do seu fechamento de ponto?",
         support="Manda no direct. A gente responde e pode virar conteúdo aqui.", cta="Chame no direct"),
    dict(label="Verdadeiro ou falso?", headline="Atrasou 3 minutos: já é desconto?",
         support="Falso. Até 5 minutos por batida, com limite de 10 no dia, não são descontados.",
         source="CLT, art. 58, § 1º"),
    dict(label=P[2]["name"], headline="Equipe na rua também bate ponto", bullets=P[2]["selos"],
         photo=st.local_product_photo(P[2]), cta="Peça uma demonstração"),
    dict(label="Bastidores", headline="Roteiro na mão antes de gravar",
         support="Cada vídeo que você vê aqui foi escrito e gravado pelo nosso time.",
         photo=foto_real("larissa_lendo.jpg")),
    dict(label="Dica de fechamento", headline="Batida esquecida? Ajuste com motivo registrado",
         support="Ajuste sem justificativa é o primeiro ponto que uma auditoria questiona."),
    dict(label=P[1]["name"], headline="O ponto da empresa inteira em uma tela", bullets=P[1]["selos"],
         photo=st.local_product_photo(P[1]), cta="Peça uma demonstração"),
    dict(label="Verdadeiro ou falso?", headline="Banco de horas sempre precisa de sindicato?",
         support="Falso. Para compensar em até 6 meses, basta acordo individual escrito.",
         source="CLT, art. 59, § 5º"),
    dict(label="Quem atende você", headline="Mais que tecnologia, confiança",
         support="Suporte proativo e conformidade real.", photo=mini("v20_7.2")),
    dict(label="Responde no direct", headline="Seu ponto hoje é relógio, app ou planilha?",
         support="Conta no direct que a gente diz o que muda com a Portaria 671.", cta="Chame no direct"),
    dict(label="Dica de fechamento", headline="Hora extra se confere toda semana, não no dia 30",
         support="Quem acompanha a jornada no mês fecha a folha sem susto."),
    dict(label="Verdadeiro ou falso?", headline="Quem trabalha em casa nunca tem controle de jornada?",
         support="Falso. Só fica fora do controle quem é contratado por produção ou tarefa.",
         source="CLT, art. 62, III"),
    dict(label="Quem atende você", headline="Implantação do começo ao fim",
         support="Cadastro dos colaboradores, configuração e suporte depois da instalação.", photo=mini("v19_0.3")),
    dict(label="Dica de fechamento", headline="Guarde os arquivos do ponto por pelo menos 5 anos",
         support="É o prazo em que o empregado pode cobrar diferenças na Justiça.",
         source="Constituição Federal, art. 7º, XXIX"),
    dict(label=P[0]["name"], headline="Conformidade com a Portaria 671", bullets=P[0]["selos"],
         photo=st.local_product_photo(P[0]), cta="Fale com a 4Core"),
    dict(label="Responde no direct", headline="Quantas horas o seu RH gasta fechando o ponto?",
         support="Responde no direct. A gente mostra onde dá para ganhar tempo.", cta="Chame no direct"),
    dict(label="Verdadeiro ou falso?", headline="Ponto por exceção é ilegal?",
         support="Falso. É permitido com acordo individual escrito ou acordo coletivo.",
         source="CLT, art. 74, § 4º"),
    dict(label="Quem atende você", headline="Estamos aqui depois da venda",
         support="Fale com a gente sempre que o ponto precisar.", photo=mini("v02_3")),
    dict(label="Dica de fechamento", headline="Intervalo menor que 1 hora só com acordo coletivo",
         support="E com no mínimo 30 minutos, para jornadas acima de 6 horas.",
         source="CLT, art. 71 e art. 611-A, III"),
    dict(label=P[1]["name"], headline="Relatório de jornada pronto no dia do corte", bullets=P[1]["selos"],
         photo=st.local_product_photo(P[1]), cta="Peça uma demonstração"),
    dict(label="Responde no direct", headline="Sua empresa já teve ponto contestado?",
         support="Conta pra gente no direct. A gente ajuda a evitar a próxima.", cta="Chame no direct"),
]


def limpo(texto: str) -> str:
    texto = re.sub(r"^(Post|Carrossel|Produto)\s*[:—-]\s*", "", texto or "").replace("—", ":")
    return texto.strip()


def main() -> None:
    token = (Path.home() / ".claude" / "db" / ".erp_token").read_text().strip()
    h = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=120) as c:
        itens = c.get(API, headers=h).raise_for_status().json()["items"]
        dia = defaultdict(list)
        for i in itens:
            if i["status"] in ("scheduled", "processing", "published") and i["scheduled_at"]:
                d = dt.datetime.fromisoformat(i["scheduled_at"].replace("Z", "+00:00")).astimezone(SP).date()
                dia[d].append(i)

        plano, miniaturas, k = [], [], 0
        d = dt.date(2026, 12, 1)
        while d <= dt.date(2027, 2, 28):
            do_dia = dia[d]
            if not any(i["layout"] == "story" for i in do_dia):
                feed = next((i for i in do_dia if i["layout"] in ("feed", "carousel")), None)
                if feed:
                    arte = c.get(f"{API}/{feed['id']}/art", headers=h).raise_for_status().content
                    kw = dict(label="Post novo no feed", headline=limpo(feed["headline"] or feed["title"])[:90],
                              photo=arte, cta="Veja no perfil")
                    titulo = f"Story do feed: {limpo(feed['title'])}"[:180]
                elif k < len(CONTEUDOS):
                    kw = CONTEUDOS[k]
                    k += 1
                    titulo = f"Story: {kw['headline']}"[:180]
                else:
                    d += dt.timedelta(days=1)
                    continue
                png = st.compose_story(LOGO, **kw)
                nome = f"{d.isoformat()}-story.png"
                (OUT / nome).write_bytes(png)
                miniaturas.append(Image.open(io.BytesIO(png)).resize((216, 384)))
                plano.append({"quando": f"{d.isoformat()}T15:00:00Z", "layout": "story",
                              "titulo": titulo, "legenda": "", "arquivos": [nome]})
            d += dt.timedelta(days=1)

    (OUT / "plano-stories.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
    colunas = 10
    linhas = (len(miniaturas) + colunas - 1) // colunas
    folha = Image.new("RGB", (colunas * 226 + 10, linhas * 394 + 10), (240, 240, 240))
    for n, im in enumerate(miniaturas):
        folha.paste(im, (10 + (n % colunas) * 226, 10 + (n // colunas) * 394))
    folha.save(OUT / "folha-stories.jpg", quality=85)
    print("ok", len(plano), "stories,", k, "conteúdos próprios")


if __name__ == "__main__":
    main()
