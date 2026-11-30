"""Gera as sequências de stories e o carrossel de amostra no modelo novo."""
import sys, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from PIL import Image
from app.services import marketing_story_templates as st
from app.services.marketing_brand_system import PRODUCT_CATALOG as P, RISK_FACTS as F
from app.services import marketing_seasonal as sz
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
logo = (Path(__file__).resolve().parents[2] / "frontend/public/Logo com Tipografia 4Core - Principal Transparente.png").read_bytes()
natal = next(x for v in vars(sz).values() if isinstance(v, list) and v and isinstance(v[0], dict) and "paleta" in v[0] for x in v if x["key"] == "natal")
pal = {"nome": "Natal"}  # sem vermelho: a Andressa vetou em 30/11/2026, fica só o selo
envio = "Envie para quem fecha o ponto"
seqs = {
 "seq1-fiscalizacao": [
  dict(headline="Se a fiscalização chegasse hoje, seu ponto passava?", label="Pergunta rápida"),
  dict(headline="Seu ponto aguenta uma fiscalização?", label="O que está em jogo", number=F[0]["numero"], context=F[0]["contexto"], source=F[0]["fonte"]),
  dict(headline="Registro sem contato e sem crachá emprestado", label=P[0]["name"], bullets=P[0]["selos"], photo=st.local_product_photo(P[0])),
  dict(headline="Diagnóstico do seu ponto, sem custo", support="A gente olha o seu ponto e diz o que está fora da Portaria 671.", cta="Chame no direct"),
 ],
 "seq2-fechamento": [
  dict(headline="Fechamento da folha virou maratona?", label="Para RH e DP"),
  dict(headline="O que trava o fechamento", bullets=["Batida ajustada à mão", "Hora extra sem conferência", "Planilha que ninguém confia"]),
  dict(headline="Feche a folha sem refazer o mês", label=P[1]["name"], bullets=P[1]["selos"], photo=st.local_product_photo(P[1])),
  dict(headline="Quer ver funcionando na sua empresa?", cta="Peça uma demonstração"),
 ],
 "seq3-natal": [
  dict(headline="Papai Noel também bate ponto?", support="Escala de dezembro com plantão, folga e hora extra, sem susto na folha.", palette=pal),
  dict(headline="Trabalhou no feriado: dobra ou folga", label="Regra de dezembro", bullets=["Feriado trabalhado paga em dobro", "Ou folga compensatória na semana", "Tudo registrado no ponto"], palette=pal),
  dict(headline="Equipe na rua no fim de ano? O ponto vai junto", label=P[2]["name"], bullets=P[2]["selos"], photo=st.local_product_photo(P[2]), palette=pal),
  dict(headline="Boas festas com o ponto em dia", cta=envio, palette=pal),
 ],
}
for nome, pecas in seqs.items():
    ims = []
    for i, k in enumerate(pecas, 1):
        png = st.compose_story(logo, **k); (out / f"{nome}-{i}.png").write_bytes(png)
        ims.append(Image.open(io.BytesIO(png)).resize((324, 576)))
    sheet = Image.new("RGB", (len(ims) * 336 + 12, 600), (240, 240, 240))
    for i, im in enumerate(ims): sheet.paste(im, (12 + i * 336, 12))
    sheet.save(out / f"{nome}-folha.jpg", quality=88)
car = [
 dict(headline="5 sinais de que seu ponto está te custando caro", label="Arraste para o lado"),
 dict(headline="1. Batida ajustada à mão todo mês", support="Ajuste manual sem registro de quem mudou é o primeiro item que a fiscalização pede."),
 dict(headline="2. Crachá emprestado", support="Um colega bate pelo outro e a empresa paga hora que ninguém trabalhou.", photo=st.local_product_photo(P[0])),
 dict(headline="3. Hora extra descoberta depois da folha", support="O erro aparece quando o pagamento já saiu."),
 dict(headline="4. Equipe externa sem registro", support="Ponto anotado de memória não prova onde o time estava.", photo=st.local_product_photo(P[2])),
 dict(headline="5. Relógio fora da Portaria 671", support="Equipamento antigo vira passivo trabalhista.", cta=envio),
]
ims = []
for i, k in enumerate(car, 1):
    png = st.compose_story(logo, size=(1080, 1350), **k); (out / f"carrossel-{i}.png").write_bytes(png)
    ims.append(Image.open(io.BytesIO(png)).resize((324, 405)))
sheet = Image.new("RGB", (len(ims) * 336 + 12, 430), (240, 240, 240))
for i, im in enumerate(ims): sheet.paste(im, (12 + i * 336, 12))
sheet.save(out / "carrossel-folha.jpg", quality=88); print("ok")
