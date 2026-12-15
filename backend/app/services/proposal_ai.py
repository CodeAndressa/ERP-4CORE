"""Transforma um pedido escrito em texto livre num orçamento da calculadora.

Exemplo: "Zoe Pet, CNPJ 45.303.407/0001-26, 35 funcionários, 2 leitoras faciais
em comodato e um treinamento, 10% de desconto nos equipamentos".

A IA só escolhe itens e quantidades entre os ids da tabela de preços; os
valores são sempre calculados por `price_table.calculate_quote`, nunca pela IA.
"""

from __future__ import annotations

import json
import logging

from fastapi import HTTPException

from app.core.config import settings
from app.services.marketing_agent_llm import (
    GROQ_ENDPOINT,
    OPENROUTER_ENDPOINT,
    _openrouter_headers,
    _post_with_retry,
    _unfence,
)
from app.services.groq_service import groq_model_id
from app.services.price_table import ITEMS, SOFTWARE_TIERS

CLIENT_FIELDS = (
    "razao_social", "nome_fantasia", "cnpj", "endereco", "cidade_uf",
    "representante", "cargo", "cpf_representante", "email", "telefone",
)


def _catalog() -> str:
    rows = [f'- "{item_id}": {data["name"]} ({data["category"]}, R$ {data["price"]:.2f}{"/mês" if data["billing"] == "mensal" else ""})' for item_id, data in ITEMS.items()]
    tiers = ", ".join(f'{t["min"]}-{t["max"]}' for t in SOFTWARE_TIERS)
    return "\n".join(rows) + f"\nSoftware de ponto: pacote mensal pela faixa de funcionários ({tiers})."


SYSTEM_PROMPT = """Você monta orçamentos da 4Core (relógio de ponto, catracas e software TopPonto).
Leia o pedido da vendedora e devolva SOMENTE um JSON com:
{
  "client": "nome do cliente para a proposta (nome fantasia ou razão social)",
  "client_info": {"razao_social": "", "nome_fantasia": "", "cnpj": "", "endereco": "", "cidade_uf": "", "representante": "", "cargo": "", "cpf_representante": "", "email": "", "telefone": ""},
  "employees": número de funcionários/colaboradores ou null,
  "items": [{"id": "id exato do catálogo", "quantity": número}],
  "options": [] ou, quando o pedido pedir alternativas para o cliente escolher, [{"label": "nome curto da opção", "employees": número ou null, "items": [{"id": "...", "quantity": número}]}],
  "discount_percent": número de 0 a 100 (0 se não houver),
  "discount_target": "unico" | "mensal" | "ambos",
  "validity_days": número (15 se não disser),
  "payment_terms": "forma de pagamento descrita" ou null,
  "notes": "o que foi pedido e não existe na tabela, ou dúvidas" ou null
}
Regras:
- Use apenas ids do catálogo abaixo. Nunca invente preço nem item.
- "comodato", "locação", "alugar", "mensal" para relógio/leitora = itens cd_*. "venda", "comprar", "à vista" = itens vd_*. Sem indicação, use comodato.
- "Leitora facial", "REP-P facial", "relógio facial", "REP-P Facial 671" = leitora facial.
- Catraca exige licença TopAcesso: 1 licença a cada 2 catracas. Inclua a licença se o pedido tiver catraca.
- Software entra pelo número de funcionários (campo employees), não pela lista de itens.
- Desconto "nos equipamentos"/"na instalação"/"à vista" = "unico"; "na mensalidade" = "mensal"; sem indicação = "ambos".
- Campos de client_info que o pedido não informa ficam como string vazia.
- Opções: use "options" (2 a 4) quando o pedido falar em "opção com e sem aparelho", "só o app ou tudo incluso", "duas propostas", "alternativas". Cada opção tem seus próprios items e employees; "items" de fora fica vazio.
  "Só o app"/"somente app"/"sem aparelho" = só o software (items vazio, employees preenchido). "Tudo incluso"/"com aparelho" = software + 1 leitora facial em comodato (cd_leitora_facial), salvo outra indicação.
  Rótulos curtos com as palavras do pedido: "leitor facial em outra proposta" vira "Leitor facial", não "Tudo incluso". Ex.: "Só o app", "Leitor facial", "Aparelho comprado".
  Uma opção com leitor/leitora facial sempre leva o software junto (mesmo employees), salvo pedido de "só o aparelho".

Catálogo:
"""


logger = logging.getLogger(__name__)


def _providers() -> list[tuple[str, str, str, dict[str, str]]]:
    """Groq primeiro; OpenRouter só se o Groq falhar (decisão de 15/12/2026)."""
    out = []
    if settings.groq_api_key:
        out.append(("groq", GROQ_ENDPOINT, groq_model_id(), {"Authorization": f"Bearer {settings.groq_api_key}", "Content-Type": "application/json"}))
    if settings.openrouter_api_key:
        model = settings.openrouter_text_model.strip() or settings.openrouter_creative_model.strip()
        if model:
            out.append(("openrouter", OPENROUTER_ENDPOINT, model, _openrouter_headers()))
    return out


async def _ask(text: str) -> dict:
    providers = _providers()
    if not providers:
        raise HTTPException(503, "Configure GROQ_API_KEY ou OPENROUTER_API_KEY para ler o pedido com IA.")
    errors = []
    for name, endpoint, model, headers in providers:
        body = {
            "model": model,
            "temperature": 0.1,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "system", "content": SYSTEM_PROMPT + _catalog()}, {"role": "user", "content": text}],
        }
        try:
            response = await _post_with_retry(endpoint, headers, body, 60.0)
            if response.status_code >= 400:
                raise RuntimeError(f"HTTP {response.status_code}")
            content = response.json()["choices"][0]["message"]["content"]
            data = json.loads(_unfence(content))
            if not isinstance(data, dict):
                raise ValueError("resposta não é um objeto JSON")
            return data
        except Exception as exc:  # cai para o próximo provedor
            logger.warning("Orçamento por IA: %s falhou (%s)", name, exc)
            errors.append(name)
    raise HTTPException(502, f"Não foi possível ler o pedido com a IA agora ({' e '.join(errors)} falharam). Preencha os itens à mão.")


async def interpret_request(text: str) -> dict:
    data = await _ask(text)

    items = []
    for entry in data.get("items") or []:
        item_id = str((entry or {}).get("id") or "")
        try:
            quantity = int((entry or {}).get("quantity") or 0)
        except (TypeError, ValueError):
            quantity = 0
        if item_id in ITEMS and 0 < quantity <= 9999:
            items.append({"id": item_id, "quantity": quantity})

    def _items(raw) -> list[dict]:
        out = []
        for entry in raw or []:
            item_id = str((entry or {}).get("id") or "")
            try:
                quantity = int((entry or {}).get("quantity") or 0)
            except (TypeError, ValueError):
                quantity = 0
            if item_id in ITEMS and 0 < quantity <= 9999:
                out.append({"id": item_id, "quantity": quantity})
        return out

    def _num(value, default, lo, hi):
        try:
            return max(lo, min(hi, float(value)))
        except (TypeError, ValueError):
            return default

    employees = data.get("employees")
    employees = int(_num(employees, 0, 0, 1_000_000)) or None if employees is not None else None
    raw_info = data.get("client_info") if isinstance(data.get("client_info"), dict) else {}
    client_info = {key: str(raw_info.get(key) or "").strip()[:200] for key in CLIENT_FIELDS}
    target = data.get("discount_target")
    options = []
    for opt in (data.get("options") or [])[:4]:
        if not isinstance(opt, dict):
            continue
        emp = opt.get("employees")
        options.append({
            "label": str(opt.get("label") or f"Opção {len(options) + 1}").strip()[:80],
            "employees": (int(_num(emp, 0, 0, 1_000_000)) or None) if emp is not None else employees,
            "items": _items(opt.get("items")),
        })
    if len(options) < 2:
        options = []

    return {
        "client": str(data.get("client") or client_info["nome_fantasia"] or client_info["razao_social"] or "").strip()[:180],
        "client_info": client_info,
        "employees": employees,
        "items": items,
        "options": options,
        "discount_percent": _num(data.get("discount_percent"), 0, 0, 100),
        "discount_target": target if target in ("unico", "mensal", "ambos") else "ambos",
        "validity_days": int(_num(data.get("validity_days"), 15, 1, 365)),
        "payment_terms": (str(data["payment_terms"]).strip()[:500] or None) if data.get("payment_terms") else None,
        "notes": (str(data["notes"]).strip()[:1000] or None) if data.get("notes") else None,
    }
