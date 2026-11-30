"""Cria, envia e agenda no ERP o lote de 30/11/2026: 6 reels, 1 carrossel e os
stories humanos. Uso: python agendar_lote.py [--aplicar]

Sem --aplicar só mostra a grade. Pula o que já existe com o mesmo título, então
pode rodar de novo sem duplicar. O token vem de ~/.claude/db/.erp_token
(entrar-erp.ps1) e nunca é impresso. Horários em UTC: 15:00Z = 12h em Brasília,
22:00Z = 19h.
"""
import sys
from pathlib import Path

import httpx

API = "https://4core-backend.vercel.app/marketing/content"
PRONTOS = Path(__file__).resolve().parents[1] / "prontos"
ENVIO = PRONTOS / "envio"
HUMANOS = PRONTOS / "stories-humanos"
CARROSSEL = PRONTOS / "stories-e-carrossel" / "envio"
TAGS = "#controledeponto #pontoeletronico #departamentopessoal #rh #portaria671"

REELS = [
    ("2026-12-02T22:00:00Z", "reel-a-medo-de-processo.mp4", "Reel: medo de processo trabalhista",
     "Marcação errada, hora extra sem conferência e funcionário contestando horário: é assim que um processo trabalhista começa.\n\n"
     "Ponto conferido é processo evitado. A 4Core instala, configura e acompanha o seu controle de ponto do começo ao fim.\n\n"
     "Conhece alguém que fecha o ponto na mão? Manda este vídeo para essa pessoa.\n\n" + TAGS),
    ("2026-12-05T22:00:00Z", "reel-b-conferente-de-ponto.mp4", "Reel: empresário ou conferente de ponto",
     "Tem empresário que passa mais tempo conferindo ponto do que cuidando da empresa.\n\n"
     "Com o ponto organizado, o fechamento sai pronto e o suporte responde rápido. Você volta a fazer o que importa.\n\n"
     "Envie para quem vive nas planilhas de ponto.\n\n" + TAGS),
    ("2026-12-09T22:00:00Z", "reel-c-rep-p-671.mp4", "Reel: REP-A, REP-P ou REP-C",
     "A Portaria 671 define três tipos de registrador de ponto: REP-A, REP-P e REP-C. O REP-P é o mais moderno, com reconhecimento facial e integração com a folha.\n\n"
     "Mas equipamento sozinho não resolve: a conformidade técnica e jurídica precisa vir junto.\n\n"
     "Quer saber se o seu ponto está dentro da lei? Chame a gente no direct.\n\n" + TAGS + " #repp"),
    ("2026-12-11T22:00:00Z", "reel-d-do-zero-ao-controle.mp4", "Reel: do zero ao controle total",
     "Implantação completa, cadastro dos colaboradores e acesso de qualquer lugar do país.\n\n"
     "Software de gestão, aplicativo para registrar o ponto e relógio com reconhecimento facial e biometria, tudo com a 4Core.\n\n"
     "Deixe o seu contato que a gente faz um diagnóstico rápido do seu ponto.\n\n" + TAGS),
    ("2026-12-14T22:00:00Z", "reel-e-fornecedor-que-some.mp4", "Reel: fornecedor de ponto que some",
     "Suporte que não responde, orientação que não chega e um serviço que não atende o dia a dia. Muita empresa passa por isso depois de comprar o relógio de ponto.\n\n"
     "Foi por isso que a 4Core nasceu: para estar perto depois da venda.\n\n"
     "Envie para quem já ficou sem resposta do fornecedor.\n\n" + TAGS),
    ("2026-12-17T22:00:00Z", "reel-f-nao-e-so-um-relogio.mp4", "Reel: não é só um relógio de ponto",
     "Fundamos a 4Core para ajudar empresas de verdade: produtos e serviços dentro da lei e um pós-venda com atendimento humano.\n\n"
     "O nosso trabalho é transformar o relógio de ponto em segurança para a sua empresa.\n\n" + TAGS),
]

CARROSSEIS = [
    ("2026-12-03T22:00:00Z", [f"carrossel-{i}.jpg" for i in range(1, 7)], "Carrossel: 5 sinais de que seu ponto está te custando caro",
     "Cinco sinais de que o controle de ponto está custando caro para a sua empresa. Quantos você reconhece aí?\n\n"
     "1. Batida ajustada à mão todo mês\n2. Crachá emprestado\n3. Hora extra descoberta depois da folha\n"
     "4. Equipe externa sem registro\n5. Relógio fora da Portaria 671\n\n"
     "Salve para conferir no próximo fechamento e envie para quem cuida do ponto aí.\n\n" + TAGS),
]

# Sequências de stories: no mesmo dia, cinco minutos de intervalo, ao meio-dia
# (o story diário de 9h já existe). O seq4-conversa-1 tem enquete e fica fora:
# figurinha de enquete só se põe pelo celular.
STORIES = []
for dia, seq, n in (("2026-12-03", "seq3-gente-4core", 3), ("2026-12-09", "seq4-conversa", 0),
                    ("2026-12-15", "seq1-dezembro-no-dp", 4), ("2026-12-29", "seq2-pov-dia-30", 3)):
    pecas = [2] if n == 0 else range(1, n + 1)
    for k, p in enumerate(pecas):
        STORIES.append((f"{dia}T15:{k * 5:02d}:00Z", f"{seq}-{p}.png", f"Story humano: {seq} {p}"))


def main() -> None:
    aplicar = "--aplicar" in sys.argv
    token = (Path.home() / ".claude" / "db" / ".erp_token").read_text().strip()
    h = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=180) as c:
        existentes = {i["title"] for i in c.get(API, headers=h).raise_for_status().json()["items"]}

        def criar(titulo, layout, quando, legenda, envio):
            print(f"{quando}  {layout:8}  {titulo}")
            if titulo in existentes:
                print("   já existe, pulei")
                return
            if not aplicar:
                return
            item = c.post(API, headers=h, json={"title": titulo, "layout": layout, "channel": "instagram"}).raise_for_status().json()
            if legenda:
                c.patch(f"{API}/{item['id']}", headers=h, json={"caption": legenda}).raise_for_status()
            envio(item["id"])
            fim = c.post(f"{API}/{item['id']}/approve", headers=h, json={"scheduled_at": quando}).raise_for_status().json()
            print(f"   ok id {fim['id']} {fim['status']} {fim['scheduled_at']}")

        for quando, arquivo, titulo, legenda in REELS:
            def envio(i, arquivo=arquivo):
                with (ENVIO / arquivo).open("rb") as f:
                    c.post(f"{API}/{i}/video/upload", headers=h, files={"file": (arquivo, f, "video/mp4")}).raise_for_status()
            criar(titulo, "reel", quando, legenda, envio)

        for quando, cartoes, titulo, legenda in CARROSSEIS:
            def envio(i, cartoes=cartoes):
                arquivos = [("files", (n, (CARROSSEL / n).read_bytes(), "image/jpeg")) for n in cartoes]
                c.post(f"{API}/{i}/carousel/upload", headers=h, files=arquivos).raise_for_status()
            criar(titulo, "carousel", quando, legenda, envio)

        for quando, arquivo, titulo in STORIES:
            def envio(i, arquivo=arquivo):
                c.post(f"{API}/{i}/art/upload", headers=h,
                       files={"file": (arquivo, (HUMANOS / arquivo).read_bytes(), "image/png")}).raise_for_status()
            criar(titulo, "story", quando, "", envio)


if __name__ == "__main__":
    main()
