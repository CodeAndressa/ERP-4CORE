"""Pílulas de conhecimento 4Core: uma regra de ponto por quarta, jan e fev de 2027.

Cada pílula traz a fonte da regra (CLT, Lei ou Portaria 671) na arte e na
legenda. Regra trabalhista errada em post de empresa de ponto é pior que post
nenhum: confira com quem cuida da parte legal antes de publicar.
Saída: reels/prontos/jan-fev/pilulas/ (PNG 4:5, folha e plano-pilulas.json).
"""
import io
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

from PIL import Image  # noqa: E402

from app.services import marketing_story_templates as st  # noqa: E402

OUT = RAIZ / "reels" / "prontos" / "jan-fev" / "pilulas"
OUT.mkdir(parents=True, exist_ok=True)
LOGO = (RAIZ / "frontend" / "public" / "Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
TAGS = "#controledeponto #pontoeletronico #departamentopessoal #rh #clt"
FECHO = "Salve para consultar depois e envie para quem cuida do ponto aí."

# (data, pergunta, resposta curta, tópicos, fonte, legenda)
PILULAS = [
    ("2027-01-06", "AFD e AEJ: qual a diferença?",
     "Os dois arquivos que a fiscalização pode pedir.",
     ["AFD: as marcações originais, geradas pelo relógio", "AEJ: a jornada já tratada, gerada pelo sistema"],
     "Portaria MTP 671/2021",
     "AFD é o Arquivo Fonte de Dados: o registro original de cada batida, gerado pelo relógio de ponto. "
     "AEJ é o Arquivo Eletrônico de Jornada: a jornada já tratada pelo programa de ponto, com ajustes e abonos. "
     "Os dois são definidos pela Portaria 671 e podem ser exigidos numa fiscalização."),
    ("2027-01-13", "Por quanto tempo guardar o registro de ponto?",
     "Pelo menos 5 anos.",
     ["É o prazo para cobrar diferenças na Justiça", "Vale até 2 anos depois que a pessoa sai da empresa"],
     "Constituição Federal, art. 7º, XXIX",
     "O trabalhador pode cobrar na Justiça os últimos 5 anos de contrato, e tem até 2 anos depois de sair "
     "da empresa para entrar com a ação. Sem o registro guardado, a empresa fica sem prova."),
    ("2027-01-20", "Almoço menor que 1 hora: pode?",
     "Só com acordo ou convenção coletiva, e com no mínimo 30 minutos.",
     ["Jornada acima de 6 horas: de 1 a 2 horas de intervalo", "Jornada de 4 a 6 horas: 15 minutos"],
     "CLT, art. 71 e art. 611-A, III",
     "Para quem trabalha mais de 6 horas por dia, o intervalo é de no mínimo 1 hora e no máximo 2. "
     "Ele pode cair para 30 minutos, desde que isso esteja em acordo ou convenção coletiva. "
     "De 4 a 6 horas de trabalho, o intervalo é de 15 minutos."),
    ("2027-01-27", "Os 5 minutos de tolerância na batida",
     "Até 5 minutos por batida não contam como atraso nem como hora extra.",
     ["O limite é de 10 minutos no dia", "Passou disso, conta o tempo inteiro"],
     "CLT, art. 58, § 1º",
     "Variações de até 5 minutos em cada marcação, somando no máximo 10 minutos no dia, não são descontadas "
     "nem pagas como hora extra. Se passar do limite, o tempo todo entra na conta."),
    ("2027-02-03", "Ponto por exceção é permitido?",
     "Sim: a empresa anota só o que foge da jornada normal.",
     ["Precisa de acordo individual escrito", "Ou de acordo ou convenção coletiva"],
     "CLT, art. 74, § 4º (Lei 13.874/2019)",
     "No ponto por exceção, só se registram horas extras, faltas, atrasos e saídas fora do horário. "
     "A Lei da Liberdade Econômica permitiu esse modelo, desde que esteja previsto em acordo individual "
     "escrito ou em acordo ou convenção coletiva."),
    ("2027-02-10", "Banco de horas: que acordo precisa?",
     "Depende do prazo para compensar as horas.",
     ["No mesmo mês: acordo individual", "Em até 6 meses: acordo individual escrito", "Em até 1 ano: acordo ou convenção coletiva"],
     "CLT, art. 59, §§ 2º, 5º e 6º",
     "Compensar no mesmo mês pode ser combinado em acordo individual. Em até 6 meses, o acordo individual "
     "precisa ser escrito. Para compensar em até 1 ano, só com acordo ou convenção coletiva."),
    ("2027-02-17", "A partir de quantos funcionários o ponto é obrigatório?",
     "Mais de 20 trabalhadores no estabelecimento.",
     ["Registro de entrada e saída", "Manual, mecânico ou eletrônico"],
     "CLT, art. 74, § 2º (Lei 13.874/2019)",
     "Estabelecimentos com mais de 20 trabalhadores são obrigados a registrar entrada e saída. "
     "O registro pode ser manual, mecânico ou eletrônico, seguindo as regras da Portaria 671."),
    ("2027-02-24", "Home office tem controle de ponto?",
     "Depende de como o trabalho é contratado.",
     ["Por jornada: tem controle e hora extra", "Por produção ou tarefa: fica fora do controle de jornada"],
     "CLT, art. 62, III (Lei 14.442/2022)",
     "Desde 2022, só fica fora do controle de jornada o teletrabalho contratado por produção ou por tarefa. "
     "Quem trabalha em casa por jornada tem horário controlado e direito a hora extra."),
]

plano, ims = [], []
for n, (data, pergunta, resposta, topicos, fonte, explica) in enumerate(PILULAS, 1):
    png = st.compose_story(
        LOGO, pergunta, label=f"Pílula 4Core #{n}", support=resposta, bullets=topicos,
        source=fonte, cta="Envie para quem cuida do ponto", size=(1080, 1350),
    )
    nome = f"{data}-pilula-{n}.png"
    (OUT / nome).write_bytes(png)
    ims.append(Image.open(io.BytesIO(png)).resize((360, 450)))
    plano.append({
        "quando": f"{data}T20:00:00Z", "layout": "feed",
        "titulo": f"Pílula 4Core #{n}: {pergunta}",
        "legenda": f"Pílula 4Core #{n}\n\n{pergunta}\n\n{explica}\n\nFonte: {fonte}.\n\n{FECHO}\n\n{TAGS}",
        "arquivos": [nome],
    })
(OUT / "plano-pilulas.json").write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
folha = Image.new("RGB", (4 * 372 + 12, 2 * 462 + 12), (240, 240, 240))
for i, im in enumerate(ims):
    folha.paste(im, (12 + (i % 4) * 372, 12 + (i // 4) * 462))
folha.save(OUT / "folha-pilulas.jpg", quality=88)
print("ok", len(plano))
