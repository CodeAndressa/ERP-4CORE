"""Troca a arte dos stories agendados no ERP 4Core pelo molde novo (sem IA de imagem).

Rodar com o Python do backend (precisa de Pillow e httpx):

    backend\\.venv\\Scripts\\python.exe reels\\trabalho\\aplicar_erp.py            # dry-run, API de produção
    backend\\.venv\\Scripts\\python.exe reels\\trabalho\\aplicar_erp.py --arquivo itens.json   # dry-run offline
    backend\\.venv\\Scripts\\python.exe reels\\trabalho\\aplicar_erp.py --aplicar --ids 105,85

O token vem da variável ERP_TOKEN e nunca é impresso.

O upload (POST /marketing/content/{id}/art/upload, campo multipart "file") põe o
item em "awaiting_approval" e zera approved_at. Por isso, depois de cada upload, o
script chama POST /{id}/approve com o scheduled_at original, o que devolve o status
"scheduled" (approved_at passa a ser a hora da reaprovação), e relê o item para
conferir status e scheduled_at.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "backend"))

import httpx  # noqa: E402

from app.services.marketing_content_service import render_story_png  # noqa: E402

API = "https://4core-backend.vercel.app"
PREVIEW = RAIZ / "reels" / "prontos" / "erp-preview"


def _cliente() -> httpx.Client:
    token = os.environ.get("ERP_TOKEN", "").strip()
    if not token:
        sys.exit("Defina a variável de ambiente ERP_TOKEN (ou use --arquivo para o dry-run offline).")
    return httpx.Client(base_url=API, headers={"Authorization": f"Bearer {token}"}, timeout=60.0)


def _ler_itens(args, cliente: httpx.Client | None) -> list[dict]:
    if args.arquivo:
        dados = json.loads(Path(args.arquivo).read_text(encoding="utf-8"))
    else:
        resp = cliente.get("/marketing/content", params={"status": "scheduled"})
        resp.raise_for_status()
        dados = resp.json()
    itens = dados.get("items", dados) if isinstance(dados, dict) else dados
    itens = [i for i in itens if i.get("layout") == "story" and i.get("status") == "scheduled"]
    if args.ids:
        alvo = {int(x) for x in args.ids.split(",") if x.strip()}
        itens = [i for i in itens if int(i["id"]) in alvo]
    if args.limite:
        itens = itens[: args.limite]
    return itens


def _aplicar(cliente: httpx.Client, item: dict, png: bytes) -> str:
    cid = item["id"]
    status0, agenda0 = item.get("status"), item.get("scheduled_at")
    resp = cliente.post(
        f"/marketing/content/{cid}/art/upload",
        files={"file": (f"{cid}.png", png, "image/png")},
    )
    resp.raise_for_status()
    if resp.json().get("status") != status0:
        resp = cliente.post(f"/marketing/content/{cid}/approve", json={"scheduled_at": agenda0})
        resp.raise_for_status()
    atual = cliente.get(f"/marketing/content/{cid}")
    atual.raise_for_status()
    atual = atual.json()
    if atual.get("status") != status0 or atual.get("scheduled_at") != agenda0:
        return f"DIVERGENTE: status={atual.get('status')} scheduled_at={atual.get('scheduled_at')}"
    return "ok (status e agenda conferidos)"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--aplicar", action="store_true", help="envia as artes novas (sem isso, só gera prévias)")
    parser.add_argument("--ids", default="", help="restringe aos ids, ex.: 105,85")
    parser.add_argument("--limite", type=int, default=0, help="no máximo N itens")
    parser.add_argument("--arquivo", default="", help="lista salva em JSON, para dry-run offline")
    args = parser.parse_args()
    if args.aplicar and args.arquivo:
        sys.exit("--aplicar usa a API; não combine com --arquivo.")

    cliente = None if args.arquivo else _cliente()
    itens = _ler_itens(args, cliente)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    print(f"{len(itens)} story(s) agendado(s) selecionado(s). Modo: {'APLICAR' if args.aplicar else 'dry-run'}")

    falhas = 0
    for item in itens:
        png, variante = asyncio.run(
            render_story_png(
                item.get("headline") or item.get("title") or "",
                caption=item.get("caption") or "",
                title=item.get("title") or "",
                brief=item.get("brief") or "",
            )
        )
        destino = PREVIEW / f"{item['id']}.png"
        destino.write_bytes(png)
        linha = f"{item['id']}\t{item.get('scheduled_at')}\t{variante}\t{item.get('headline')}"
        if args.aplicar:
            try:
                resultado = _aplicar(cliente, item, png)
            except httpx.HTTPError as exc:
                resultado = f"ERRO: {exc}"
            falhas += not resultado.startswith("ok")
            linha += f"\t{resultado}"
        print(linha)
    print(f"Prévias em {PREVIEW}")
    if falhas:
        sys.exit(f"{falhas} item(ns) com problema; confira acima.")


if __name__ == "__main__":
    main()
