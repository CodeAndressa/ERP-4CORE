from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.session import Base, get_db
from app.routes import proposals
from app.services.price_table import calculate_quote, software_tier


def test_faixa_de_software_pelos_funcionarios():
    assert software_tier(10)["price"] == 39.90
    assert software_tier(11)["price"] == 59.90
    assert software_tier(1000)["price"] == 1490.90
    assert software_tier(1001) is None


def test_orcamento_soma_avista_e_mensal_com_desconto():
    quote = calculate_quote(
        employees=35,
        items=[
            {"id": "vd_leitora_facial", "quantity": 2},
            {"id": "cd_inner_rep_plus_prox", "quantity": 1},
            {"id": "sv_treinamento_presencial", "quantity": 1},
        ],
        discount_percent=10,
        discount_target="unico",
    )
    t = quote["totals"]
    assert t["one_time"] == 2 * 1350 + 320
    assert t["monthly"] == round(129.90 + 112.05, 2)
    assert t["discount_one_time"] == 302.0
    assert t["discount_monthly"] == 0
    assert t["first_year"] == round(2718 + (129.90 + 112.05) * 12, 2)
    assert t["comodato_months"] == 12


def test_catracas_sem_licenca_geram_aviso():
    quote = calculate_quote(None, [{"id": "ac_catraca_fit4_prox", "quantity": 3}])
    assert any("2 licença" in w for w in quote["warnings"])


def test_item_fora_da_tabela_e_recusado():
    import pytest
    with pytest.raises(ValueError):
        calculate_quote(None, [{"id": "inventado", "quantity": 1}])


def _client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)

    def db():
        s = Session()
        try:
            yield s
        finally:
            s.close()

    app = FastAPI()
    app.include_router(proposals.router)
    app.dependency_overrides[get_db] = db
    return TestClient(app)


def test_proposta_salva_valor_calculado_e_patch_nao_zera():
    client = _client()
    body = {"client": "Cliente X", "value_total": 1, "quote": {"employees": 8, "items": [{"id": "vd_leitora_facial", "quantity": 1}]}}
    created = client.post("/proposals", json=body).json()
    assert created["value_total"] == round(1350 + 39.90 * 12, 2)
    assert created["quote"]["lines"][0]["category"] == "software"
    patched = client.patch(f"/proposals/{created['id']}", json={"status": "enviada"}).json()
    assert patched["value_total"] == created["value_total"]
    assert client.get("/proposals/price-table").json()["version"] == "02-2026"


def _pdf_text(content: bytes) -> list[str]:
    from pypdf import PdfReader
    import io
    return [(page.extract_text() or "") for page in PdfReader(io.BytesIO(content)).pages]


def test_pdf_da_proposta_tem_5_paginas_com_preco_e_sem_custo_interno():
    client = _client()
    body = {"client": "Cliente X", "quote": {"employees": 8, "items": [{"id": "cd_leitora_facial", "quantity": 1}], "client_info": {"cnpj": "00.000.000/0001-00", "campo_estranho": "x"}}}
    created = client.post("/proposals", json=body).json()
    assert created["quote"]["client_info"] == {"cnpj": "00.000.000/0001-00"}
    response = client.get(f"/proposals/{created['id']}/pdf")
    assert response.status_code == 200
    pages = _pdf_text(response.content)
    assert len(pages) == 5
    assert "Cliente X" in pages[0]
    assert "172,65" in pages[1]  # 39,90 do software + 132,75 do comodato, já na página 2
    everything = " ".join(pages)
    assert "721" not in everything  # custo do equipamento nunca vai para o cliente
    assert "Somos 4" not in everything
    assert len(response.content) < 1_500_000


def test_orcamento_com_opcoes_so_app_e_tudo_incluso():
    client = _client()
    body = {"client": "Cliente 5 func", "quote": {"options": [
        {"label": "Só o app", "employees": 5, "items": []},
        {"label": "Tudo incluso", "employees": 5, "items": [{"id": "cd_leitora_facial", "quantity": 1}]},
    ]}}
    created = client.post("/proposals", json=body).json()
    opts = created["quote"]["options"]
    assert [o["label"] for o in opts] == ["Só o app", "Tudo incluso"]
    assert opts[0]["totals"]["monthly_final"] == 39.90
    assert opts[1]["totals"]["monthly_final"] == round(39.90 + 132.75, 2)
    assert client.get(f"/proposals/{created['id']}/pdf").status_code == 200


def test_opcao_recomendada_e_conta_comodato_x_compra():
    from app.services.proposal_pdf import _breakeven
    client = _client()
    body = {"client": "Cliente Y", "quote": {"recommended_option": 1, "options": [
        {"label": "Só app", "employees": 5, "items": []},
        {"label": "Leitor facial (comodato)", "employees": 5, "items": [{"id": "cd_leitora_facial", "quantity": 1}]},
        {"label": "Leitor facial (venda)", "employees": 5, "items": [{"id": "vd_leitora_facial", "quantity": 1}]},
    ]}}
    created = client.post("/proposals", json=body).json()
    assert created["quote"]["recommended_option"] == 1
    # compra de R$ 1.350 contra R$ 132,75/mês a mais no comodato: compensa a partir do 11º mês
    assert _breakeven(created["quote"]["options"]) == 11
    pages = _pdf_text(client.get(f"/proposals/{created['id']}/pdf").content)
    assert "11º mês" in pages[1]
    # recomendada sem várias opções não vale
    single = client.post("/proposals", json={"client": "Z", "quote": {"employees": 3, "recommended_option": 0}}).json()
    assert single["quote"]["recommended_option"] is None


def _png_data_url(size=(400, 200), box=(150, 80, 250, 120)) -> str:
    import base64
    import io
    from PIL import Image, ImageDraw
    im = Image.new("RGB", size, "white")
    ImageDraw.Draw(im).rectangle(box, fill=(45, 20, 5))
    out = io.BytesIO()
    im.save(out, "PNG")
    return "data:image/png;base64," + base64.b64encode(out.getvalue()).decode()


def test_logo_do_cliente_recortado_validado_e_no_pdf():
    import base64
    import io
    from PIL import Image
    client = _client()
    body = {"client": "Teodoro & Queiroz", "client_logo": _png_data_url(), "quote": {"employees": 5, "items": []}}
    created = client.post("/proposals", json=body).json()
    assert created["has_logo"] is True
    logo = Image.open(io.BytesIO(base64.b64decode(created["client_logo"].split(",", 1)[1])))
    assert logo.width < 200 and logo.height < 100  # margem branca cortada
    # a lista não carrega o logo
    listed = next(p for p in client.get("/proposals").json() if p["id"] == created["id"])
    assert listed["has_logo"] is True and listed["client_logo"] is None
    assert client.get(f"/proposals/{created['id']}/pdf").status_code == 200
    # PATCH sem o campo mantém; vazio remove
    assert client.patch(f"/proposals/{created['id']}", json={"status": "enviada"}).json()["has_logo"] is True
    assert client.patch(f"/proposals/{created['id']}", json={"client_logo": ""}).json()["has_logo"] is False
    # arquivo que não é imagem é recusado
    fake = "data:image/png;base64," + base64.b64encode(b"<script>alert(1)</script>").decode()
    response = client.post("/proposals", json={**body, "client_logo": fake})
    assert response.status_code == 422
    assert client.post("/proposals", json={**body, "client_logo": "data:text/html;base64,PGI+"}).status_code == 422


def test_so_app_sem_fidelidade_e_comodato_12_meses():
    from app.services.proposal_pdf import _features
    from app.services.price_table import calculate_quote
    so_app = calculate_quote(5, [])
    comodato = calculate_quote(5, [{"id": "cd_leitora_facial", "quantity": 1}])
    rows = dict(_features([so_app, comodato]))
    assert rows["Fidelidade"] == ["Sem fidelidade", "12 meses"]
