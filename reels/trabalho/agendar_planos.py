"""Agenda no ERP o que estiver nos planos JSON (feed e carrossel).

Uso: python agendar_planos.py <plano.json> [<plano.json> ...] [--aplicar]
Cada item: {"quando", "layout": "feed"|"carousel", "titulo", "legenda", "arquivos"}.
Os arquivos ficam na mesma pasta do plano. Pula título que já existe, então
pode rodar de novo sem duplicar. Token em ~/.claude/db/.erp_token, nunca impresso.
"""
import json
import sys
from pathlib import Path

import httpx

API = "https://4core-backend.vercel.app/marketing/content"


def main() -> None:
    aplicar = "--aplicar" in sys.argv
    planos = [Path(a) for a in sys.argv[1:] if not a.startswith("--")]
    token = (Path.home() / ".claude" / "db" / ".erp_token").read_text().strip()
    h = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=180) as c:
        existentes = {i["title"]: i for i in c.get(API, headers=h).raise_for_status().json()["items"]}
        for plano in planos:
            for x in json.loads(plano.read_text(encoding="utf-8")):
                pasta = plano.parent
                print(f"{x['quando']}  {x['layout']:8}  {x['titulo']}  ({len(x['arquivos'])} arquivo)")
                if not aplicar:
                    continue
                item = existentes.get(x["titulo"])
                if item and item["status"] == "scheduled" and "--forcar" not in sys.argv:
                    print("   já agendado, pulei")
                    continue
                if not item:
                    item = c.post(API, headers=h, json={"title": x["titulo"], "layout": x["layout"], "channel": "instagram"}).raise_for_status().json()
                i = item["id"]
                c.patch(f"{API}/{i}", headers=h, json={"caption": x["legenda"]}).raise_for_status()
                tipo = lambda n: "image/jpeg" if n.lower().endswith(".jpg") else "image/png"  # noqa: E731
                if x["layout"] == "carousel":
                    arquivos = [("files", (n, (pasta / n).read_bytes(), tipo(n))) for n in x["arquivos"]]
                    c.post(f"{API}/{i}/carousel/upload", headers=h, files=arquivos).raise_for_status()
                else:
                    n = x["arquivos"][0]
                    c.post(f"{API}/{i}/art/upload", headers=h, files={"file": (n, (pasta / n).read_bytes(), tipo(n))}).raise_for_status()
                fim = c.post(f"{API}/{i}/approve", headers=h, json={"scheduled_at": x["quando"]}).raise_for_status().json()
                print(f"   ok id {fim['id']} {fim['status']} {fim['scheduled_at']}")


if __name__ == "__main__":
    main()
