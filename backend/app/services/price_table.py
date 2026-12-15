"""Tabela de preços da 4Core (fev/2026) e cálculo de orçamentos.

Fonte: planilha "tabela preços 02-2026.xlsx", abas VENDA DIRETA, SOFTWARE,
COMODATO, ACESSO e SERVIÇOS ADICIONAIS. Os preços vivem aqui no backend para
que o valor de uma proposta salva nunca dependa do que o navegador mandou.

Regras:
- Venda direta, catracas e serviços: valor único (à vista) por unidade.
- Comodato: mensalidade por equipamento, contrato de 12 meses, com valor de
  quitação (compra antecipada) informado.
- Software: pacote mensal escolhido pela faixa de funcionários. Acima de
  1.000 funcionários não há faixa na tabela: o orçamento sai como "sob consulta".
- TopAcesso: licença para 2 equipamentos, R$ 135,00 por mês (o custo de
  R$ 772,50 e o % de 109,71% da planilha batem com 12 x R$ 135,00).
"""

from __future__ import annotations

import math
from typing import Literal

TABLE_VERSION = "02-2026"
COMODATO_MONTHS = 12

Billing = Literal["unico", "mensal"]

# item_id -> dados do item
ITEMS: dict[str, dict] = {
    # VENDA DIRETA
    "vd_leitora_facial": {"category": "venda_direta", "name": "Leitora facial", "price": 1350.00, "cost": 721.00, "billing": "unico"},
    "vd_inner_rep_plus_lc_bio_prox": {"category": "venda_direta", "name": "Inner Rep Plus LC Bio Prox", "price": 1578.75, "cost": 1246.30, "billing": "unico"},
    "vd_inner_rep_plus_prox": {"category": "venda_direta", "name": "Inner Rep Plus Prox", "price": 1182.52, "cost": 844.60, "billing": "unico"},
    # COMODATO (mensal, 12 meses)
    "cd_leitora_facial": {"category": "comodato", "name": "Leitora facial (comodato)", "price": 132.75, "cost": 721.00, "billing": "mensal", "payoff": 1593.00},
    "cd_inner_rep_plus_lc_bio_prox": {"category": "comodato", "name": "Inner Rep Plus LC Bio Prox (comodato)", "price": 165.00, "cost": 1246.30, "billing": "mensal", "payoff": 1980.00},
    "cd_inner_rep_plus_prox": {"category": "comodato", "name": "Inner Rep Plus Prox (comodato)", "price": 112.05, "cost": 844.60, "billing": "mensal", "payoff": 1344.60},
    # ACESSO
    "ac_catraca_fit4_facial_f4": {"category": "acesso", "name": "Catraca Fit 4 Facial F4", "price": 4990.00, "cost": 2976.70, "billing": "unico"},
    "ac_catraca_fit4_prox": {"category": "acesso", "name": "Catraca Fit 4 Prox", "price": 3820.00, "cost": 2286.60, "billing": "unico"},
    "ac_catraca_fit4_lc_prox": {"category": "acesso", "name": "Catraca Fit 4 LC Prox", "price": 4720.00, "cost": 3007.60, "billing": "unico"},
    "ac_catraca_revolution4_facial_f4_prox": {"category": "acesso", "name": "Catraca Revolution 4 Facial F4 Prox", "price": 6500.00, "cost": 3738.90, "billing": "unico"},
    # custo da licença na planilha é anual (772,50); por mês = 772,50 / 12
    "ac_topacesso_licenca": {"category": "acesso", "name": "TopAcesso - Licença para 2 equipamentos", "price": 135.00, "cost": round(772.50 / 12, 4), "billing": "mensal"},
    # SERVIÇOS ADICIONAIS
    "sv_atendimento_corporativo": {"category": "servicos", "name": "Atendimento corporativo", "price": 200.00, "cost": 0.0, "billing": "unico"},
    "sv_treinamento_presencial": {"category": "servicos", "name": "Treinamento presencial", "price": 320.00, "cost": 0.0, "billing": "unico"},
}

# SOFTWARE: (de, até, mensal, custo por funcionário)
SOFTWARE_TIERS: list[dict] = [
    {"min": 1, "max": 10, "price": 39.90, "cost_per_employee": 1.50},
    {"min": 11, "max": 20, "price": 59.90, "cost_per_employee": 1.50},
    {"min": 21, "max": 50, "price": 129.90, "cost_per_employee": 1.25},
    {"min": 51, "max": 100, "price": 219.90, "cost_per_employee": 1.05},
    {"min": 101, "max": 200, "price": 379.90, "cost_per_employee": 0.95},
    {"min": 201, "max": 500, "price": 849.90, "cost_per_employee": 0.85},
    {"min": 501, "max": 1000, "price": 1490.90, "cost_per_employee": 0.75},
]

CATEGORY_LABELS = {
    "software": "Software",
    "venda_direta": "Venda direta",
    "comodato": "Comodato",
    "acesso": "Controle de acesso",
    "servicos": "Serviços adicionais",
}


def tier_label(tier: dict) -> str:
    return f"{tier['min']:02d} a {tier['max']:,}".replace(",", ".") + " funcionários"


def software_tier(employees: int) -> dict | None:
    for tier in SOFTWARE_TIERS:
        if tier["min"] <= employees <= tier["max"]:
            return tier
    return None


def price_table() -> dict:
    return {
        "version": TABLE_VERSION,
        "comodato_months": COMODATO_MONTHS,
        "categories": CATEGORY_LABELS,
        "items": [{"id": item_id, **data} for item_id, data in ITEMS.items()],
        "software_tiers": [
            {**tier, "label": tier_label(tier), "price_per_employee": round(tier["price"] / tier["max"], 2)}
            for tier in SOFTWARE_TIERS
        ],
    }


def _round(value: float) -> float:
    return round(value + 1e-9, 2)


def calculate_quote(
    employees: int | None,
    items: list[dict],
    discount_percent: float = 0.0,
    discount_target: Literal["unico", "mensal", "ambos"] = "ambos",
) -> dict:
    """Monta o orçamento: linhas, totais à vista e mensal, desconto e margem."""
    lines: list[dict] = []
    warnings: list[str] = []

    if employees:
        tier = software_tier(employees)
        if tier is None:
            warnings.append("Mais de 1.000 funcionários: software sob consulta (sem faixa na tabela).")
        else:
            lines.append({
                "id": "software",
                "category": "software",
                "name": f"Software de ponto - pacote {tier_label(tier)}",
                "quantity": 1,
                "unit_price": tier["price"],
                "billing": "mensal",
                "total": tier["price"],
                "cost_total": _round(tier["cost_per_employee"] * employees),
                "detail": f"{employees} funcionários",
            })

    for entry in items:
        item_id = entry.get("id")
        quantity = int(entry.get("quantity") or 0)
        if quantity <= 0:
            continue
        data = ITEMS.get(item_id)
        if data is None:
            raise ValueError(f"Item fora da tabela de preços: {item_id}")
        line = {
            "id": item_id,
            "category": data["category"],
            "name": data["name"],
            "quantity": quantity,
            "unit_price": data["price"],
            "billing": data["billing"],
            "total": _round(data["price"] * quantity),
        }
        if data["category"] == "comodato":
            # custo do comodato é o equipamento; diluído nos 12 meses para comparar com a mensalidade
            line["cost_total"] = _round(data["cost"] / COMODATO_MONTHS * quantity)
            line["payoff_total"] = _round(data["payoff"] * quantity)
            line["detail"] = f"contrato de {COMODATO_MONTHS} meses"
        else:
            line["cost_total"] = _round(data["cost"] * quantity)
        lines.append(line)

    # licença TopAcesso cobre 2 equipamentos: avisa se faltar licença
    turnstiles = sum(line["quantity"] for line in lines if line["id"].startswith("ac_catraca"))
    licenses = sum(line["quantity"] for line in lines if line["id"] == "ac_topacesso_licenca")
    needed = math.ceil(turnstiles / 2) if turnstiles else 0
    if licenses < needed:
        warnings.append(f"{turnstiles} catraca(s) pedem {needed} licença(s) TopAcesso (1 licença = 2 equipamentos).")

    one_time = _round(sum(line["total"] for line in lines if line["billing"] == "unico"))
    monthly = _round(sum(line["total"] for line in lines if line["billing"] == "mensal"))

    pct = max(0.0, min(float(discount_percent or 0), 100.0)) / 100
    discount_one_time = _round(one_time * pct) if discount_target in ("unico", "ambos") else 0.0
    discount_monthly = _round(monthly * pct) if discount_target in ("mensal", "ambos") else 0.0
    one_time_final = _round(one_time - discount_one_time)
    monthly_final = _round(monthly - discount_monthly)

    cost_one_time = _round(sum(line["cost_total"] for line in lines if line["billing"] == "unico"))
    cost_monthly = _round(sum(line["cost_total"] for line in lines if line["billing"] == "mensal"))

    def margin(price: float, cost: float) -> float | None:
        return _round((price - cost) / price * 100) if price else None

    has_comodato = any(line["category"] == "comodato" for line in lines)
    first_year = _round(one_time_final + monthly_final * 12)

    return {
        "table_version": TABLE_VERSION,
        "employees": employees,
        "lines": lines,
        "warnings": warnings,
        "discount_percent": round(pct * 100, 2),
        "discount_target": discount_target,
        "totals": {
            "one_time": one_time,
            "monthly": monthly,
            "discount_one_time": discount_one_time,
            "discount_monthly": discount_monthly,
            "one_time_final": one_time_final,
            "monthly_final": monthly_final,
            "first_year": first_year,
            "comodato_months": COMODATO_MONTHS if has_comodato else None,
        },
        "internal": {
            "cost_one_time": cost_one_time,
            "cost_monthly": cost_monthly,
            "margin_one_time": margin(one_time_final, cost_one_time),
            "margin_monthly": margin(monthly_final, cost_monthly),
        },
    }
