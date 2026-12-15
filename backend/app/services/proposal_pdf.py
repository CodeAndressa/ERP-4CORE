"""Proposta comercial da 4Core em PDF (A4 retrato, texto vetorial).

Ordem pensada para fechar: capa com o nome do cliente, preço logo na página 2
(opções lado a lado com a recomendada em destaque), o que está incluso, como
começa, respostas às objeções e um próximo passo de um toque (WhatsApp/QR).

Regras de conteúdo (decididas com a Andressa e registradas na memória do projeto):
- sem visita técnica: a implantação é guiada pelo WhatsApp;
- nada de "somos quatro" ou tamanho da equipe;
- nenhum número de terceiro apresentado como se fosse da 4Core;
- custo e margem (quote["internal"]) nunca entram no documento.
"""

from __future__ import annotations

import io
from datetime import date, datetime, timedelta
from urllib.parse import quote as urlquote

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from app.services.client_logo import logo_bytes
from app.services.proposal_pdf_kit import (
    ASSETS, INDIGO, LAV_TEXT, INK, INK_DIM, INK_MUTED, LAVENDER, LINE, PLUM, SOFT, SOFT_2, VIOLET, WHITE,
    arrow, check, dash, fit_size, image_cover, image_fit, money, paragraph, qr, register_fonts, round_rect, text, width, wrap,
)

W, H = A4
M = 46  # margem lateral
CONTENT_W = W - 2 * M

WHATSAPP = "5541988476431"
WHATSAPP_LABEL = "(41) 98847-6431"
SITE = "4core.site"
INSTAGRAM = "@4coreconsultoria"

LOGO_WHITE = ASSETS / "proposta" / "logo-sm.png"
MARK = ASSETS / "proposta" / "marca-sm.png"
COVER_BG = ASSETS / "proposta" / "capa.jpg"
READER = ASSETS / "proposta" / "leitor.png"
SOFTWARE = ASSETS / "proposta" / "software.png"
APP_PHOTO = ASSETS / "proposta" / "app-foto.jpg"

DEVICE_PREFIXES = ("vd_", "cd_")
MONTHS = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


# ---------------------------------------------------------------- dados

def _as_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value:
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            pass
    return date.today()


def _br(d: date) -> str:
    return d.strftime("%d/%m/%Y")


def _long(d: date) -> str:
    return f"{d.day} de {MONTHS[d.month - 1]} de {d.year}"


def _client_name(proposal: dict, quote: dict) -> str:
    info = quote.get("client_info") or proposal.get("client_info") or {}
    return (info.get("nome_fantasia") or proposal.get("client") or info.get("razao_social") or "sua empresa").strip()


def _options(quote: dict) -> list[dict]:
    opts = quote.get("options") or []
    if len(opts) > 1:
        return opts
    single = opts[0] if opts else quote
    return [{**single, "label": single.get("label") or "Plano proposto"}]


def _device_kind(line: dict) -> str | None:
    if not line["id"].startswith(DEVICE_PREFIXES):
        return None
    return line["name"].replace(" (comodato)", "")


def _client_line_name(line: dict) -> str:
    if line["id"] == "software":
        return "Software TopPonto + app"
    if line["id"] == "ac_topacesso_licenca":
        return "Licença TopAcesso (2 equipamentos)"
    name = line["name"].replace(" (comodato)", "")
    return f"{line['quantity']}× {name}" if line.get("quantity", 1) > 1 else name


def _features(options: list[dict]) -> list[tuple[str, list[str | bool | None]]]:
    """Linhas da tabela de comparação: (rótulo, célula por opção).
    Célula: True = incluso, None = não tem, texto = detalhe."""
    rows: list[tuple[str, list]] = []

    def cells(fn):
        return [fn(o) for o in options]

    if any(any(l["id"] == "software" for l in o["lines"]) for o in options):
        rows.append(("Software TopPonto", cells(lambda o: f"até {_cap(o.get('employees'))} pessoas" if any(l["id"] == "software" for l in o["lines"]) else None)))
        rows.append(("App Android e iOS", cells(lambda o: True if any(l["id"] == "software" for l in o["lines"]) else None)))

    kinds: list[str] = []
    for o in options:
        for l in o["lines"]:
            k = _device_kind(l)
            if k and k not in kinds:
                kinds.append(k)
    for kind in kinds:
        def cell(o, kind=kind):
            parts = []
            for l in o["lines"]:
                if _device_kind(l) == kind:
                    mode = "comodato" if l["category"] == "comodato" else "compra"
                    parts.append(f"{l['quantity']}× {mode}" if l["quantity"] > 1 else mode.capitalize())
            return " + ".join(parts) or None
        rows.append((kind, cells(cell)))

    other_ids: list[str] = []
    for o in options:
        for l in o["lines"]:
            if l["id"] != "software" and not _device_kind(l) and l["id"] not in other_ids:
                other_ids.append(l["id"])
    for item_id in other_ids:
        label = next(_client_line_name({**l, "quantity": 1}) for o in options for l in o["lines"] if l["id"] == item_id)
        rows.append((label, cells(lambda o, i=item_id: next((f"{l['quantity']}×" if l["quantity"] > 1 else True for l in o["lines"] if l["id"] == i), None))))

    # fidelidade: só o comodato tem prazo mínimo; o plano só com o app não tem (confirmado em 15/12/2026)
    lock = []
    for o in options:
        if any(l["category"] == "comodato" for l in o["lines"]):
            lock.append("12 meses")
        elif not any(_device_kind(l) or l["id"].startswith("ac_") for l in o["lines"]):
            lock.append("Sem fidelidade")
        else:
            lock.append(" ")  # compra de equipamento: regra não definida, fica em branco
    if any(v.strip() for v in lock):
        rows.append(("Fidelidade", lock))
    rows.append(("Implantação sem custo", [True] * len(options)))
    rows.append(("Suporte pelo WhatsApp", [True] * len(options)))
    return rows


def _cap(employees) -> str:
    if not employees:
        return "—"
    for cap in (10, 20, 50, 100, 200, 500, 1000):
        if employees <= cap:
            return str(cap)
    return str(employees)


def _breakeven(options: list[dict]) -> int | None:
    """Mês em que a opção de compra fica mais barata que a de comodato (mesmo nº de pessoas)."""
    def kind(o):
        cats = {l["category"] for l in o["lines"]}
        return "comodato" if "comodato" in cats else ("compra" if any(l["id"].startswith("vd_") for l in o["lines"]) else None)
    for a in options:
        for b in options:
            if kind(a) == "comodato" and kind(b) == "compra" and a.get("employees") == b.get("employees"):
                ta, tb = a["totals"], b["totals"]
                diff = (ta.get("monthly_final") or 0) - (tb.get("monthly_final") or 0)
                extra = (tb.get("one_time_final") or 0) - (ta.get("one_time_final") or 0)
                if diff > 0 and extra > 0:
                    return int(extra // diff) + 1
    return None


def _has(options: list[dict], pred) -> bool:
    return any(pred(l) for o in options for l in o["lines"])


# ---------------------------------------------------------------- moldura

class Doc:
    def __init__(self, proposal: dict, quote: dict):
        register_fonts()
        self.buf = io.BytesIO()
        self.c = Canvas(self.buf, pagesize=A4)
        self.proposal = proposal
        self.quote = quote
        self.client = _client_name(proposal, quote)
        self.info = quote.get("client_info") or {}
        self.code = proposal.get("code") or ""
        self.options = _options(quote)
        rec = quote.get("recommended_option")
        self.recommended = rec if isinstance(rec, int) and 0 <= rec < len(self.options) and len(self.options) > 1 else None
        self.issued = _as_date(proposal.get("updated_at") or proposal.get("created_at"))
        self.valid_until = self.issued + timedelta(days=int(quote.get("validity_days") or 15))
        self.page = 0
        raw = logo_bytes(proposal.get("client_logo"))
        self.logo = ImageReader(io.BytesIO(raw)) if raw else None
        self.no_lock = [not any(l["category"] == "comodato" or _device_kind(l) or l["id"].startswith("ac_") for l in o["lines"]) for o in self.options]
        self.has_device = _has(self.options, lambda l: l["id"].startswith(DEVICE_PREFIXES))
        self.has_comodato = _has(self.options, lambda l: l["category"] == "comodato")
        self.has_purchase = _has(self.options, lambda l: l["id"].startswith("vd_"))
        self.has_software = _has(self.options, lambda l: l["id"] == "software")
        self.has_access = _has(self.options, lambda l: l["id"].startswith("ac_"))
        emps = sorted({o.get("employees") for o in self.options if o.get("employees")})
        self.employees_text = (f"{emps[0]} funcionários" if len(emps) == 1 else " ou ".join(f"{e}" for e in emps) + " funcionários") if emps else ""

    def wa_link(self, extra: str = "") -> str:
        msg = f"Olá! Quero seguir com a proposta nº {self.code} da 4Core{extra}."
        return f"https://wa.me/{WHATSAPP}?text={urlquote(msg)}"

    # y de cima para baixo
    @staticmethod
    def Y(top: float) -> float:
        return H - top

    def new_page(self, dark: bool = False) -> None:
        if self.page:
            self.c.showPage()
        self.page += 1
        if not dark:
            self.c.setFillColor(WHITE)
            self.c.rect(0, 0, W, H, stroke=0, fill=1)

    def chrome(self, total: int) -> None:
        """Cabeçalho e rodapé das páginas internas."""
        c = self.c
        image_fit(c, MARK, M, self.Y(44), 20, 20, "w")
        text(c, M + 26, self.Y(38), "4Core", 600, 10.5, INDIGO)
        label = f"Proposta nº {self.code} · {self.client}"
        right = W - M
        if self.logo is not None:
            _, _, lw, _ = image_fit(c, self.logo, W - M - 80, self.Y(46), 80, 22, "e")
            right = W - M - lw - 12
        size = fit_size(label, 400, 8.5, right - M - 110)
        text(c, right, self.Y(38), label, 400, size, INK_DIM, "right")
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        c.line(M, self.Y(52), W - M, self.Y(52))
        c.line(M, 46, W - M, 46)
        text(c, M, 32, f"{SITE}  ·  WhatsApp {WHATSAPP_LABEL}  ·  válida até {_br(self.valid_until)}", 400, 8, INK_DIM)
        text(c, W - M, 32, f"{self.page} / {total}", 400, 8, INK_DIM, "right")

    def eyebrow(self, top: float, s: str, color=VIOLET) -> None:
        text(self.c, M, self.Y(top), s.upper(), 600, 8.5, color, spacing=1.4)

    def title(self, top: float, s: str, size: float = 24, max_w: float = CONTENT_W, color=INK) -> float:
        """Título a partir do topo; devolve o topo logo abaixo."""
        y = top + size
        for line in wrap(s, 700, size, max_w):
            text(self.c, M, self.Y(y), line, 700, size, color)
            y += size * 1.18
        return y - size * 1.18 + size * 0.5

    def lead(self, top: float, s: str, max_w: float = CONTENT_W, size: float = 11.5, color=INK_MUTED) -> float:
        y = paragraph(self.c, M, self.Y(top + size), s, max_w, 400, size, color, size * 1.55)
        return H - y - size * 0.4

    def finish(self) -> bytes:
        self.c.setTitle(f"Proposta 4Core nº {self.code} - {self.client}")
        self.c.setAuthor("4Core")
        self.c.setSubject("Proposta comercial")
        self.c.save()
        return self.buf.getvalue()


# ---------------------------------------------------------------- páginas

def _cover(d: Doc) -> None:
    c = d.c
    d.new_page(dark=True)
    c.setFillColor(PLUM)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    image_cover(c, COVER_BG, 0, 0, W, H)
    # véu para leitura do texto à esquerda
    c.saveState()
    c.setFillColor(PLUM)
    c.setFillAlpha(0.55)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    c.restoreState()

    image_fit(c, LOGO_WHITE, M - 8, d.Y(118), 92, 92, "w")
    if d.logo is not None:
        # logo do cliente sobre cartão branco: logos escuros somem no roxo
        cw, ch = 176, 76
        cx0, cy0 = W - M - cw, d.Y(110)
        round_rect(c, cx0, cy0, cw, ch, 12, fill=WHITE)
        image_fit(c, d.logo, cx0 + 14, cy0 + 12, cw - 28, ch - 24)

    # produto real à direita
    if d.has_device:
        image_fit(c, READER, W - 250, 150, 210, 420, "c")
    elif d.has_software:
        image_fit(c, SOFTWARE, W - 300, 200, 270, 300, "c")

    text(c, M, d.Y(200), f"PROPOSTA COMERCIAL  ·  Nº {d.code}", 600, 9, LAVENDER, spacing=1.6)
    text(c, M, d.Y(248), "Proposta para", 300, 26, WHITE)
    max_w = W - 2 * M - (190 if (d.has_device or d.has_software) else 0)
    size = 36 if width(d.client, 700, 36) <= max_w else 30
    y = 290
    for line in wrap(d.client, 700, size, max_w)[:3]:
        text(c, M, d.Y(y), line, 700, size, WHITE)
        y += size * 1.15

    if d.has_device:
        promise = "Ponto registrado pelo rosto, horas calculadas pelo sistema e suporte pelo WhatsApp."
    else:
        promise = "Ponto pelo celular ou computador, horas calculadas pelo sistema e suporte pelo WhatsApp."
    y = paragraph(c, M, d.Y(y + 22), promise, min(max_w, 300), 400, 13, LAV_TEXT, 13 * 1.5)

    if d.employees_text:
        label = f"Para {d.employees_text}"
        w = width(label, 600, 10) + 28
        round_rect(c, M, y - 30, w, 26, 13, stroke=LAVENDER, line_w=0.8)
        text(c, M + 14, y - 21, label, 600, 10, WHITE)

    # rodapé da capa
    base = 150
    c.setStrokeColor(LAVENDER)
    c.setStrokeAlpha(0.35)
    c.line(M, base, W - M, base)
    c.setStrokeAlpha(1)
    who = d.info.get("representante")
    left = [("Preparada para", who or d.client), ("Emitida em", _long(d.issued)), ("Válida até", _long(d.valid_until))]
    x = M
    col = (W - 2 * M) / 3
    for label, value in left:
        text(c, x, base - 26, label.upper(), 600, 7.5, LAVENDER, spacing=1)
        vs = fit_size(value, 600, 11, col - 12)
        text(c, x, base - 44, value, 600, vs, WHITE)
        x += col
    text(c, M, 60, f"Comercial 4Core  ·  WhatsApp {WHATSAPP_LABEL}  ·  {SITE}", 400, 9, LAVENDER)


def _pricing(d: Doc) -> None:
    c = d.c
    d.new_page()
    n = len(d.options)
    d.eyebrow(84, "Investimento")
    if n > 1:
        top = d.title(96, f"{n} opções para a {d.client}" if len(d.client) < 28 else f"{n} opções para você escolher")
        sub = "Compare lado a lado. Os valores já estão calculados para o número de pessoas de cada opção."
    else:
        top = d.title(96, f"O plano para a {d.client}" if len(d.client) < 30 else "O plano para a sua empresa")
        sub = "Tudo o que está incluso e quanto custa, sem letra miúda."
    top = d.lead(top + 8, sub)

    if n == 1:
        top = _single_card(d, top + 14, d.options[0])
    else:
        top = _compare_table(d, top + 18)

    # condições
    top += 22
    terms = d.quote.get("payment_terms") or "Mensalidade por boleto ou cartão de crédito recorrente."
    notes = [terms]
    if d.quote.get("discount_percent"):
        pct = f"{d.quote['discount_percent']:g}".replace(".", ",")
        target = {"unico": "no pagamento único", "mensal": "na mensalidade", "ambos": ""}.get(d.quote.get("discount_target"), "")
        notes.append(f"Desconto de {pct}% {target} já aplicado nos valores.".replace("  ", " "))
    if d.has_comodato:
        notes.append("Comodato: o equipamento é cedido pela 4Core enquanto durar o contrato, sem desembolso no início, com prazo mínimo de 12 meses.")
    if d.has_purchase:
        notes.append("Compra: o equipamento passa a ser da sua empresa, com um pagamento único.")
    breakeven = _breakeven(d.options)
    if breakeven:
        notes.append(f"Comodato ou compra? Comparando as duas opções, a compra passa a sair mais em conta a partir do {breakeven}º mês. O comodato vale para quem prefere não investir de uma vez.")
    if len(d.options) == 1 and d.no_lock[0]:
        notes.append("Sem fidelidade: o plano é mensal, sem prazo mínimo.")
    notes.append(f"Valores garantidos até {_br(d.valid_until)}.")
    for note in notes:
        check(c, M, d.Y(top + 9), 8, VIOLET)
        y = paragraph(c, M + 16, d.Y(top + 8), note, CONTENT_W - 16, 400, 9.5, INK_MUTED, 14)
        top = H - y + 4


def _price_block(c, x: float, top_y: float, w: float, totals: dict, big: float = 24, center: bool = True, dark: bool = False) -> float:
    """Mensalidade grande + pagamento único; devolve o y (de baixo) depois do bloco."""
    ink = WHITE if dark else INK
    muted = LAV_TEXT if dark else INK_MUTED
    monthly, once = totals.get("monthly_final") or 0, totals.get("one_time_final") or 0
    cx = x + w / 2
    y = top_y
    if monthly:
        main = money(monthly)
        size = fit_size(main, 700, big, w - 50)
        mw = width(main, 700, size) + width("/mês", 400, 10) + 3
        sx = cx - mw / 2 if center else x
        text(c, sx, y - size, main, 700, size, ink)
        text(c, sx + width(main, 700, size) + 3, y - size, "/mês", 400, 10, muted)
        y -= size + 8
        if once:
            label = f"+ {money(once)} pagamento único"
            text(c, cx if center else x, y - 10, label, 600, fit_size(label, 600, 9.5, w - 16), muted, "center" if center else "left")
            y -= 18
        else:
            text(c, cx if center else x, y - 10, "sem pagamento à vista", 400, 9, muted, "center" if center else "left")
            y -= 18
    else:
        main = money(once)
        size = fit_size(main, 700, big, w - 20)
        text(c, cx if center else x, y - size, main, 700, size, ink, "center" if center else "left")
        y -= size + 8
        text(c, cx if center else x, y - 10, "pagamento único", 400, 9, muted, "center" if center else "left")
        y -= 18
    return y


def _compare_table(d: Doc, top: float) -> float:
    c = d.c
    n = len(d.options)
    rows = _features(d.options)
    label_w = 128 if n <= 3 else 104
    col_w = (CONTENT_W - label_w) / n
    head_h = 150
    row_h = 26
    x0 = M + label_w

    # cartões de cabeçalho por opção
    for i, opt in enumerate(d.options):
        x = x0 + i * col_w + 4
        w = col_w - 8
        rec = d.recommended == i
        full_h = head_h + row_h * len(rows) + 80
        if rec:
            round_rect(c, x, d.Y(top + full_h), w, full_h, 12, fill=SOFT_2, stroke=VIOLET, line_w=1.4)
            badge = "RECOMENDADA"
            bw = width(badge, 700, 7) + 0.6 * len(badge) + 18
            round_rect(c, x + w / 2 - bw / 2, d.Y(top + 8), bw, 16, 8, fill=VIOLET)
            text(c, x + w / 2, d.Y(top + 2.5), badge, 700, 7, WHITE, "center", spacing=0.6)
        label = opt.get("label") or f"Opção {i + 1}"
        lines = wrap(label, 600, 11, w - 12)[:2]
        ty = top + 30
        for line in lines:
            text(c, x + w / 2, d.Y(ty), line, 600, fit_size(line, 600, 11, w - 12), INK, "center")
            ty += 14
        if opt.get("employees"):
            text(c, x + w / 2, d.Y(ty + 2), f"até {_cap(opt['employees'])} pessoas", 400, 8.5, INK_DIM, "center")
        _price_block(c, x, d.Y(top + 82), w, opt["totals"], big=20 if n <= 3 else 16)

    # linhas de recursos
    y = top + head_h
    for r, (label, cells) in enumerate(rows):
        if r % 2 == 0:
            c.saveState()
            c.setFillColor(SOFT)
            c.setFillAlpha(0.45)
            c.rect(M, d.Y(y + row_h), CONTENT_W, row_h, stroke=0, fill=1)
            c.restoreState()
        ls = fit_size(label, 400, 9.5, label_w - 14)
        text(c, M + 8, d.Y(y + 17), label, 400, ls, INK)
        for i, cell in enumerate(cells):
            cx = x0 + i * col_w + col_w / 2
            if cell is True:
                check(c, cx - 5, d.Y(y + 18), 10, VIOLET)
            elif not cell:
                dash(c, cx - 5, d.Y(y + 18), 10)
            else:
                cs = fit_size(str(cell), 600, 9, col_w - 14)
                text(c, cx, d.Y(y + 17), str(cell), 600, cs, INDIGO, "center")
        y += row_h

    # quanto cada opção custa no tempo: deixa a conta comodato x compra às claras
    c.setStrokeColor(LINE)
    c.line(M, d.Y(y + 6), W - M, d.Y(y + 6))
    y += 6
    for months in (12, 24, 36):
        text(c, M + 8, d.Y(y + 19), f"Total em {months} meses", 600 if months == 12 else 400, 9.5, INK if months == 12 else INK_MUTED)
        for i, opt in enumerate(d.options):
            cx = x0 + i * col_w + col_w / 2
            t = opt["totals"]
            v = money((t.get("one_time_final") or 0) + (t.get("monthly_final") or 0) * months)
            text(c, cx, d.Y(y + 19), v, 600 if months == 12 else 400, fit_size(v, 600, 9.5, col_w - 14), INK if months == 12 else INK_MUTED, "center")
        y += 22
    return y + 8


def _single_card(d: Doc, top: float, opt: dict) -> float:
    c = d.c
    lines = opt["lines"]
    monthly = [l for l in lines if l["billing"] == "mensal"]
    once = [l for l in lines if l["billing"] == "unico"]
    rows_n = len(lines) + (1 if monthly and once else 0) * 2 + 2
    h = max(270, 76 + rows_n * 24)
    round_rect(c, M, d.Y(top + h), CONTENT_W, h, 14, fill=SOFT_2, stroke=LINE)

    # coluna de preço (direita, escura)
    pw = 176
    px = W - M - pw
    round_rect(c, px, d.Y(top + h), pw, h, 14, fill=INDIGO)
    text(c, px + pw / 2, d.Y(top + 40), "INVESTIMENTO", 600, 8, LAVENDER, "center", spacing=1.4)
    _price_block(c, px, d.Y(top + 58), pw, opt["totals"], big=26, dark=True)
    t = opt["totals"]
    if t.get("monthly_final"):
        ty = top + h - 82
        c.setStrokeColor(LAVENDER)
        c.setStrokeAlpha(0.3)
        c.line(px + 22, d.Y(ty), px + pw - 22, d.Y(ty))
        c.setStrokeAlpha(1)
        for months in (12, 24, 36):
            ty += 20
            text(c, px + 22, d.Y(ty), f"Em {months} meses", 400, 8.5, LAV_TEXT)
            text(c, px + pw - 22, d.Y(ty), money((t.get("one_time_final") or 0) + t["monthly_final"] * months), 600, 8.5, WHITE, "right")

    # itens (esquerda)
    x, w = M + 20, CONTENT_W - pw - 40
    y = top + 34
    text(c, x, d.Y(y), "O QUE ESTÁ INCLUSO", 600, 8, VIOLET, spacing=1.4)
    y += 22

    entries = []
    for l in monthly:
        label = _client_line_name(l) + (" (comodato)" if l["category"] == "comodato" else "")
        if l["id"] == "software" and opt.get("employees"):
            label = f"Software TopPonto + app, até {_cap(opt['employees'])} pessoas"
        entries.append((label, f"{money(l['total'])}/mês"))
    entries += [(_client_line_name(l), money(l["total"])) for l in once]
    entries += [("Implantação guiada pelo WhatsApp", "sem custo"), ("Suporte pelo WhatsApp", "incluso")]
    fs = 10.5
    for label, value in entries:
        fs = min(fs, fit_size(label, 400, 10.5, w - width(value, 600, 10) - 30, 8))

    def row(label, value):
        nonlocal y
        check(c, x, d.Y(y + 11), 9, VIOLET)
        text(c, x + 16, d.Y(y + 10), label, 400, fs, INK)
        if value:
            text(c, x + w, d.Y(y + 10), value, 600, 10, INK, "right")
        y += 24

    def group(title):
        nonlocal y
        text(c, x, d.Y(y + 8), title, 600, 8, INK_DIM, spacing=1)
        y += 18

    k = 0
    if monthly and once:
        group("MENSAL")
    for _ in monthly:
        row(*entries[k]); k += 1
    if monthly and once:
        y += 6
        group("PAGAMENTO ÚNICO")
    for _ in once:
        row(*entries[k]); k += 1
    y += 4
    for e in entries[k:]:
        row(*e)
    return top + h


def _whats_included(d: Doc) -> None:
    c = d.c
    d.new_page()
    d.eyebrow(84, "O que você recebe")
    top = d.title(96, "Ponto em dia, sem planilha e sem papel")
    top = d.lead(top + 8, "O registro vira dado no sistema na mesma hora. No fim do mês, as horas já estão somadas para a folha.")

    blocks = []
    if d.has_device:
        blocks.append((READER, "Leitor facial", [
            "Registro pelo rosto: ninguém bate o ponto pelo colega",
            "Tela touch e reconhecimento em poucos segundos",
            "Atende à Portaria 671/2021 do Ministério do Trabalho",
            "Envia as marcações pelo Wi-Fi direto para o sistema",
        ]))
    if d.has_software:
        blocks.append((SOFTWARE, "Software TopPonto", [
            "100% online: acesse de onde estiver, no computador ou celular",
            "Banco de horas, horas extras e atrasos calculados pelo sistema",
            "Espelho de ponto pronto para o fechamento da folha",
            "Escalas e jornadas configuradas para a sua operação",
        ]))
        blocks.append((APP_PHOTO, "App para Android e iOS", [
            "Cada pessoa registra e acompanha o próprio ponto no celular",
            "Útil para quem trabalha fora ou em mais de um local",
            "Consulta de marcações e banco de horas sem pedir ao RH",
        ]))
    if d.has_access:
        blocks.append((None, "Controle de acesso", [
            "Catracas e liberação de entrada integradas ao cadastro",
            "Licença TopAcesso para gerenciar os equipamentos",
        ]))

    top += 18
    avail = (H - 64) - top
    gap = 12

    def tw_for(img):
        return W - M - 20 - (M + 170 + 18 if img is not None else M + 24)

    def need(img, bullets):
        hgt = 34 + 20 + sum(len(wrap(b, 400, 9.8, tw_for(img) - 16)) * 13.5 + 15 for b in bullets) + 8
        return max(hgt, 120 if img is not None else 0)

    # corta o último tópico do bloco mais longo até tudo caber na página
    while sum(need(i, b) for i, _, b in blocks) + gap * (len(blocks) - 1) > avail and max(len(b) for _, _, b in blocks) > 2:
        idx = max(range(len(blocks)), key=lambda j: len(blocks[j][2]))
        blocks[idx] = (blocks[idx][0], blocks[idx][1], blocks[idx][2][:-1])
    y0 = top
    for img, title, bullets in blocks:
        bh = need(img, bullets)
        round_rect(c, M, d.Y(y0 + bh), CONTENT_W, bh, 14, fill=SOFT_2)
        iw = 170
        if img is not None:
            if img == APP_PHOTO:
                image_cover(c, img, M, d.Y(y0 + bh), iw, bh, radius=14)
            else:
                image_fit(c, img, M + 14, d.Y(y0 + bh - 12), iw - 28, bh - 24)
            tx = M + iw + 18
        else:
            tx = M + 24
        tw = W - M - 20 - tx
        ty = y0 + 34
        text(c, tx, d.Y(ty), title, 700, 15, INK)
        ty += 20
        for b in bullets:
            check(c, tx, d.Y(ty + 10), 9, VIOLET)
            yb = paragraph(c, tx + 16, d.Y(ty + 10), b, tw - 16, 400, 9.8, INK_MUTED, 13.5)
            ty = H - yb + 5
        y0 += bh + gap


def _how_it_starts(d: Doc) -> None:
    c = d.c
    d.new_page()
    d.eyebrow(84, "Como começa")
    top = d.title(96, "Do sim ao primeiro registro, com a gente junto")
    top = d.lead(top + 8, "Sem técnico na sua empresa e sem parar a operação. Nossa equipe orienta cada passo pelo WhatsApp.")

    steps = [("Você aprova", "Escolhe a opção e assina o contrato. Pode ser tudo pelo WhatsApp e por e-mail.")]
    if d.has_device:
        steps.append(("Preparamos tudo", "Criamos o acesso ao TopPonto e enviamos o equipamento para a sua empresa."))
        steps.append(("Instalação guiada", "Você fixa o leitor e conecta ao Wi-Fi com a nossa equipe orientando pelo WhatsApp."))
    else:
        steps.append(("Preparamos tudo", "Criamos o acesso ao TopPonto da sua empresa e enviamos o passo a passo."))
        steps.append(("Configuração guiada", "Montamos com você as escalas e as regras de jornada da sua operação."))
    steps.append(("Equipe registrando", "Cadastro das pessoas feito, o ponto começa a valer e o suporte segue com você."))

    top += 22
    sw = (CONTENT_W - 3 * 12) / 4
    for i, (t, body) in enumerate(steps):
        x = M + i * (sw + 12)
        round_rect(c, x, d.Y(top + 150), sw, 150, 12, fill=SOFT_2)
        c.setFillColor(VIOLET)
        c.circle(x + 26, d.Y(top + 28), 13, stroke=0, fill=1)
        text(c, x + 26, d.Y(top + 32), str(i + 1), 700, 11, WHITE, "center")
        text(c, x + 14, d.Y(top + 66), t, 600, fit_size(t, 600, 11.5, sw - 24), INK)
        paragraph(c, x + 14, d.Y(top + 86), body, sw - 26, 400, 8.8, INK_MUTED, 12.5)
    top += 150 + 34

    # perguntas frequentes
    d.eyebrow(top, "Perguntas frequentes")
    top += 14
    faq = []
    if d.has_device:
        faq.append(("Preciso chamar um técnico?", "Não. O leitor vai na parede, na tomada e no Wi-Fi. A nossa equipe acompanha a instalação pelo WhatsApp até o primeiro registro."))
    faq.append(("O ponto pelo sistema vale legalmente?", "Sim. A Portaria 671/2021 do Ministério do Trabalho permite o registro por programa (REP-P), sem homologação, com o software registrado no INPI. O TopPonto funciona nesse modelo, no leitor, no computador ou no app."))
    if d.has_comodato and any(d.no_lock):
        faq.append(("Tem fidelidade?", "Só no comodato: o contrato mínimo é de 12 meses, porque o equipamento é cedido pela 4Core. O plano só com o app não tem fidelidade."))
    elif d.has_comodato:
        faq.append(("Tem fidelidade?", "No comodato, sim: o contrato mínimo é de 12 meses, porque o equipamento é cedido pela 4Core. As condições de saída ficam escritas no contrato."))
    elif all(d.no_lock):
        faq.append(("Tem fidelidade?", "Não. O plano só com o app é mensal e não tem prazo mínimo."))
    if d.has_device:
        faq.append(("E a LGPD com a foto do rosto?", "A LGPD permite usar a biometria para cumprir obrigação legal, como o registro de ponto (art. 11, II, a). O contrato traz cláusula de proteção de dados e o rosto serve só para registrar o ponto."))
    faq.append(("E se a equipe estranhar a mudança?", "Cada pessoa passa a ver o próprio ponto e o banco de horas no app. A gente ajuda a explicar a mudança no primeiro dia."))
    faq.append(("E se eu precisar de ajuda depois?", "O suporte é pelo WhatsApp, com gente da 4Core respondendo, para dúvidas do sistema, de escala ou de fechamento."))

    col_w = (CONTENT_W - 18) / 2
    col_top = [top, top]
    for i, (q, a) in enumerate(faq):
        col = 0 if col_top[0] <= col_top[1] else 1
        x = M + col * (col_w + 18)
        t = col_top[col] + 8
        y = paragraph(c, x, d.Y(t + 11), q, col_w, 600, 10.5, INK, 14)
        y = paragraph(c, x, y - 3, a, col_w, 400, 9.3, INK_MUTED, 13.5)
        col_top[col] = H - y + 10


def _next_step(d: Doc) -> None:
    c = d.c
    d.new_page()
    d.eyebrow(84, "Próximo passo")
    top = d.title(96, "Vamos começar?")
    top = d.lead(top + 8, f"Para aprovar, responda no WhatsApp com a opção escolhida. A gente envia o contrato e marca a implantação. Os valores desta proposta valem até {_long(d.valid_until)}.")

    # bloco escuro com QR
    top += 16
    bh = 168
    round_rect(c, M, d.Y(top + bh), CONTENT_W, bh, 16, fill=INDIGO)
    qs = 120
    round_rect(c, W - M - qs - 40, d.Y(top + bh - 14), qs + 20, qs + 20, 10, fill=WHITE)
    qr(c, d.wa_link(), W - M - qs - 30, d.Y(top + bh - 24), qs, INK)
    text(c, M + 26, d.Y(top + 40), "APROVE PELO WHATSAPP", 600, 8.5, LAVENDER, spacing=1.4)
    text(c, M + 26, d.Y(top + 70), WHATSAPP_LABEL, 700, 24, WHITE)
    paragraph(c, M + 26, d.Y(top + 98), "Aponte a câmera para o código ou toque no botão. A mensagem já leva o número da proposta.", 250, 400, 9.5, LAV_TEXT, 14)
    bw, bx, by = 196, M + 26, d.Y(top + bh - 22)
    round_rect(c, bx, by, bw, 30, 15, fill=VIOLET)
    text(c, bx + 18, by + 11, "Aprovar esta proposta", 600, 10.5, WHITE)
    arrow(c, bx + bw - 32, by + 15, 11, WHITE)
    c.linkURL(d.wa_link(), (bx, by, bx + bw, by + 30), relative=0)
    c.linkURL(d.wa_link(), (W - M - qs - 40, d.Y(top + bh - 14), W - M - 20, d.Y(top + bh - 14) + qs + 20), relative=0)
    top += bh + 18
    text(c, M, d.Y(top + 10), "Vai decidir com o sócio ou o contador? Encaminhe este PDF: ele explica tudo sozinho.", 400, 9.5, INK_MUTED)
    top += 34

    # aceite para quem prefere assinar
    d.eyebrow(top, "Aceite da proposta")
    top += 18
    paragraph(c, M, d.Y(top + 10), "Prefere responder por escrito? Marque a opção, assine e envie uma foto desta página.", CONTENT_W, 400, 9.5, INK_MUTED, 14)
    top += 26
    for i, opt in enumerate(d.options):
        round_rect(c, M, d.Y(top + 14), 14, 14, 3, stroke=INDIGO, line_w=1)
        t = opt["totals"]
        price = f"{money(t['monthly_final'])}/mês" if t.get("monthly_final") else money(t.get("one_time_final") or 0)
        if t.get("monthly_final") and t.get("one_time_final"):
            price += f" + {money(t['one_time_final'])} único"
        label = opt.get("label") or "Plano proposto"
        text(c, M + 24, d.Y(top + 11), label, 600, 10.5, INK)
        text(c, W - M, d.Y(top + 11), price, 600, 10.5, INK, "right")
        c.setStrokeColor(LINE)
        c.line(M, d.Y(top + 22), W - M, d.Y(top + 22))
        top += 30
    top += 24
    fields = [("Nome", (d.info.get("representante") or "")), ("Cargo", d.info.get("cargo") or ""), ("Data", ""), ("Assinatura", "")]
    fw = (CONTENT_W - 24) / 2
    for i, (label, value) in enumerate(fields):
        x = M + (i % 2) * (fw + 24)
        y = top + (i // 2) * 48
        if value:
            text(c, x, d.Y(y + 22), value, 400, 10.5, INK)
        c.setStrokeColor(INK_DIM)
        c.setLineWidth(0.8)
        c.line(x, d.Y(y + 28), x + fw, d.Y(y + 28))
        text(c, x, d.Y(y + 40), label, 400, 8, INK_DIM)
    company = d.info.get("razao_social") or d.client
    cnpj = d.info.get("cnpj")
    text(c, M, d.Y(top + 120), f"{company}{'  ·  CNPJ ' + cnpj if cnpj else ''}", 400, 8.5, INK_DIM)


# ---------------------------------------------------------------- montagem

def build_proposal_pdf(proposal: dict, quote: dict) -> bytes:
    d = Doc(proposal, quote)
    pages = [_cover, _pricing, _whats_included, _how_it_starts, _next_step]
    total = len(pages)
    for fn in pages:
        fn(d)
        if fn is not _cover:
            d.chrome(total)
    return d.finish()
