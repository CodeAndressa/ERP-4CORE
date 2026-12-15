import json
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.commercial import Lead, Proposal
from app.services.price_table import calculate_quote, price_table
from app.services.proposal_ai import CLIENT_FIELDS, interpret_request
from app.services.client_logo import LogoError, normalize_logo
from app.services.proposal_pdf import build_proposal_pdf

router = APIRouter(prefix="/proposals", tags=["proposals"])

VALID_STATUSES = {"elaboracao", "enviada", "aprovada", "perdida"}


class QuoteItem(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    quantity: int = Field(ge=0, le=10000)


class QuoteOption(BaseModel):
    label: str = Field(default="Opção", max_length=80)
    employees: int | None = Field(default=None, ge=0, le=1_000_000)
    items: list[QuoteItem] = Field(default_factory=list, max_length=50)


class QuoteInput(BaseModel):
    employees: int | None = Field(default=None, ge=0, le=1_000_000)
    items: list[QuoteItem] = Field(default_factory=list, max_length=50)
    # opções lado a lado na mesma proposta (ex.: "Só o app" x "Tudo incluso").
    # Com opções, employees/items de cima são ignorados.
    options: list[QuoteOption] = Field(default_factory=list, max_length=4)
    # opção destacada como "Recomendada" no PDF (índice em options)
    recommended_option: int | None = Field(default=None, ge=0, le=3)
    discount_percent: float = Field(default=0, ge=0, le=100)
    discount_target: Literal["unico", "mensal", "ambos"] = "ambos"
    validity_days: int = Field(default=15, ge=1, le=365)
    payment_terms: str | None = Field(default=None, max_length=500)
    # dados do cliente para o contrato (razão social, CNPJ, endereço, representante...)
    client_info: dict[str, str] = Field(default_factory=dict)


class InterpretInput(BaseModel):
    text: str = Field(min_length=3, max_length=4000)


class ProposalCreate(BaseModel):
    client: str = Field(min_length=1, max_length=180)
    value_total: float | None = 0
    status: str = "elaboracao"
    next_action: str | None = None
    title: str | None = "Proposta comercial"
    lead_id: str | None = None
    notes: str | None = None
    quote: QuoteInput | None = None
    # data URL da imagem; vazio apaga
    client_logo: str | None = Field(default=None, max_length=4_500_000)


class ProposalUpdate(BaseModel):
    client: str | None = None
    value_total: float | None = None
    status: str | None = None
    next_action: str | None = None
    title: str | None = None
    lead_id: str | None = None
    notes: str | None = None
    quote: QuoteInput | None = None
    client_logo: str | None = Field(default=None, max_length=4_500_000)


def _build_quote(quote_input: QuoteInput) -> dict:
    options = quote_input.options or [QuoteOption(label="Proposta", employees=quote_input.employees, items=quote_input.items)]
    computed = []
    try:
        for option in options:
            calc = calculate_quote(
                employees=option.employees,
                items=[item.model_dump() for item in option.items],
                discount_percent=quote_input.discount_percent,
                discount_target=quote_input.discount_target,
            )
            calc["label"] = option.label.strip() or "Opção"
            computed.append(calc)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    # o topo do orçamento espelha a 1ª opção, para quem lê só lines/totals
    result = dict(computed[0])
    if len(computed) > 1:
        result["warnings"] = [f"{c['label']}: {w}" for c in computed for w in c["warnings"]]
    result["options"] = computed
    quote_input.client_info = {k: str(v)[:200] for k, v in quote_input.client_info.items() if k in CLIENT_FIELDS}
    result["input"] = quote_input.model_dump()
    result["client_info"] = quote_input.client_info
    result["validity_days"] = quote_input.validity_days
    result["payment_terms"] = quote_input.payment_terms
    rec = quote_input.recommended_option
    result["recommended_option"] = rec if rec is not None and len(computed) > 1 and rec < len(computed) else None
    return result


def _apply_quote(data: dict, quote_input: QuoteInput | None) -> dict:
    """Com orçamento, o valor da proposta vem do cálculo (valor do 1º ano), nunca do navegador."""
    data.pop("quote", None)
    if quote_input is None:
        return data
    quote = _build_quote(quote_input)
    data["quote"] = json.dumps(quote, ensure_ascii=False)
    data["value_total"] = quote["totals"]["first_year"]
    return data


def _serialize(item: Proposal, with_logo: bool = True) -> dict:
    quote = None
    if item.quote:
        try:
            quote = json.loads(item.quote)
        except ValueError:
            quote = None
    return {
        "id": item.id,
        "lead_id": item.lead_id,
        "code": item.code,
        "title": item.title,
        "client": item.client,
        "value_total": item.value_total,
        "status": item.status,
        "next_action": item.next_action,
        "notes": item.notes,
        "quote": quote,
        "has_logo": bool(item.client_logo),
        "client_logo": item.client_logo if with_logo else None,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


def _normalize(payload: dict, partial: bool = False) -> dict:
    status = payload.get("status")
    if status is not None and status not in VALID_STATUSES:
        raise HTTPException(status_code=422, detail="Status de proposta invalido.")
    # no PATCH, campo ausente fica como está (antes, mudar só o status zerava o valor)
    if (not partial or "value_total" in payload) and payload.get("value_total") is None:
        payload["value_total"] = 0
    if (not partial or "title" in payload) and payload.get("title") is None:
        payload["title"] = "Proposta comercial"
    if "client_logo" in payload:
        logo = payload["client_logo"]
        try:
            payload["client_logo"] = normalize_logo(logo) if logo else None
        except LogoError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    return payload


def _next_code(db: Session) -> str:
    year = datetime.now().year
    count = db.query(Proposal).count() + 1
    return f"{count:03d}/{year}"


@router.get("/price-table")
def get_price_table():
    return price_table()


@router.post("/quote")
def preview_quote(payload: QuoteInput):
    return _build_quote(payload)


@router.post("/interpret")
async def interpret_quote(payload: InterpretInput):
    return await interpret_request(payload.text)


@router.get("/{proposal_id}/pdf")
def proposal_pdf(proposal_id: int, db: Session = Depends(get_db)):
    item = db.get(Proposal, proposal_id)
    if not item:
        raise HTTPException(status_code=404, detail="Proposta nao encontrada.")
    data = _serialize(item)
    if not data["quote"] or not data["quote"].get("lines"):
        raise HTTPException(status_code=422, detail="Essa proposta nao tem orcamento da calculadora.")
    pdf = build_proposal_pdf(data, data["quote"])
    filename = f"Proposta 4Core - {item.client} - {item.code.replace('/', '-')}.pdf"
    safe = "".join(ch for ch in filename if ch.isalnum() or ch in " .-_")
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{safe}"'})


@router.get("")
def list_proposals(db: Session = Depends(get_db)):
    # a lista não leva o logo (pesaria a tela); has_logo diz se existe
    return [_serialize(item, with_logo=False) for item in db.query(Proposal).order_by(Proposal.created_at.desc()).all()]


@router.get("/{proposal_id}")
def get_proposal(proposal_id: int, db: Session = Depends(get_db)):
    item = db.get(Proposal, proposal_id)
    if not item:
        raise HTTPException(status_code=404, detail="Proposta nao encontrada.")
    return _serialize(item)


@router.post("")
def create_proposal(payload: ProposalCreate, db: Session = Depends(get_db)):
    data = _apply_quote(_normalize(payload.model_dump()), payload.quote)
    lead_id = data.get("lead_id")
    if lead_id and not db.get(Lead, lead_id):
        raise HTTPException(status_code=404, detail="Lead nao encontrado.")

    item = Proposal(**data, code=_next_code(db))
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.patch("/{proposal_id}")
def update_proposal(proposal_id: int, payload: ProposalUpdate, db: Session = Depends(get_db)):
    item = db.get(Proposal, proposal_id)
    if not item:
        raise HTTPException(status_code=404, detail="Proposta nao encontrada.")

    data = _normalize(payload.model_dump(exclude_unset=True), partial=True)
    if "quote" in data:
        data = _apply_quote(data, payload.quote)
    lead_id = data.get("lead_id")
    if lead_id and not db.get(Lead, lead_id):
        raise HTTPException(status_code=404, detail="Lead nao encontrado.")

    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return _serialize(item)
