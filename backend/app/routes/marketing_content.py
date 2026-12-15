from __future__ import annotations

from datetime import datetime, time, timezone
import io
import json
import secrets
from typing import Literal
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.marketing import MarketingContent
from app.services.marketing_art_learning import (
    ASPECT_LABELS,
    delete_feedback,
    learned_guidance,
    learning_snapshot,
    list_feedback,
    record_feedback,
)
from app.services.marketing_asset_service import (
    STORAGE_PREFIX,
    VIDEO_EXTENSIONS,
    art_response,
    create_video_upload_url,
    is_video_path,
    read_art_bytes,
    signed_art_url,
    storage_configured,
    storage_object_exists,
    store_generated_art,
)
from app.services.marketing_canva_service import build_canva_pptx
from app.services.marketing_content_service import (
    active_story_palette,
    render_story_png,
    FALLBACK_TOPIC_SUGGESTIONS,
    cloudflare_image_models,
    generate_art,
    generate_caption_only,
    generate_copy_and_prompt,
    normalize_uploaded_art,
    suggest_content_topics,
)
from app.services.meta_marketing_service import ContainerExpired, MetaMarketingService
from app.core.config import settings

router = APIRouter(prefix="/marketing/content", tags=["marketing-content"])

ALLOWED_CHANNELS = {"instagram", "facebook", "both"}
ALLOWED_FORMATS = {"image", "video"}
ALLOWED_LAYOUTS = {"feed", "story", "reel", "carousel"}
EDITABLE_STATUSES = {"draft", "awaiting_approval", "rejected", "failed", "approved", "scheduled"}
BRAZIL_TZ = ZoneInfo("America/Sao_Paulo")
# "processing": vídeo ou carrossel com contêiner criado na Meta, esperando ela
# terminar de processar; a fila de /process-due conclui numa rodada seguinte.
BUSY_STATUSES = {"generating", "publishing", "processing", "published"}
# Vídeo serve a Reel e a story em vídeo (a equipe falando no story, desde 30/11/2026).
VIDEO_LAYOUTS = {"story", "reel"}
# Upload direto pela API só serve no ambiente local: na Vercel o corpo é cortado
# em ~4,5 MB, e lá o vídeo vai do navegador direto para o Supabase Storage.
MAX_DIRECT_VIDEO_BYTES = 200 * 1024 * 1024


class ContentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    brief: str = Field(default="", max_length=4000)
    caption: str = Field(default="", max_length=10000)
    channel: Literal["instagram", "facebook", "both"] = "instagram"
    format: Literal["image", "video"] = "image"
    layout: Literal["feed", "story", "reel", "carousel"] = "feed"
    scheduled_at: datetime | None = None


class VideoUploadRequest(BaseModel):
    content_type: Literal["video/mp4", "video/quicktime"] = "video/mp4"


class VideoConfirmRequest(BaseModel):
    object_path: str = Field(min_length=8, max_length=300)


class ContentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    brief: str | None = Field(default=None, max_length=4000)
    caption: str | None = Field(default=None, max_length=10000)
    image_prompt: str | None = Field(default=None, max_length=10000)
    channel: Literal["instagram", "facebook", "both"] | None = None
    scheduled_at: datetime | None = None


class ApprovalRequest(BaseModel):
    scheduled_at: datetime | None = None


class RejectRequest(BaseModel):
    reason: str = Field(default="Ajustes solicitados", max_length=1000)
    aspects: list[str] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    sentiment: Literal["liked", "disliked"]
    notes: str = Field(default="", max_length=2000)
    aspects: list[str] = Field(default_factory=list)


def _append_revision_note(item: MarketingContent, note: str) -> None:
    """Acumula os pedidos numerados em vez de sobrescrever: quando a peça precisa de
    duas rodadas de ajuste, a nova versão tem que resolver as duas, não só a última."""
    note = " ".join(note.strip().split())
    if not note:
        return
    existing = [line for line in (item.revision_notes or "").splitlines() if line.strip()]
    existing.append(f"{len(existing) + 1}) {note}")
    item.revision_notes = "\n".join(existing)[-2000:]


def _serialize_feedback(feedback) -> dict:
    return {
        "id": feedback.id,
        "content_id": feedback.content_id,
        "sentiment": feedback.sentiment,
        "aspects": [value for value in (feedback.aspects or "").split(",") if value],
        "notes": feedback.notes,
        "headline": feedback.headline,
        "created_at": _iso(feedback.created_at),
    }


def _utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _serialize(item: MarketingContent) -> dict:
    error_message = item.error_message or ""
    cloudflare_ready = bool(settings.cloudflare_account_id and settings.cloudflare_api_token)
    legacy_openai_billing = any(
        marker in error_message.lower()
        for marker in ("billing hard limit", "limite de cobrança", "insufficient_quota")
    )
    if cloudflare_ready and legacy_openai_billing:
        error_message = ""
    return {
        "id": item.id,
        "title": item.title,
        "brief": item.brief,
        "caption": item.caption,
        "headline": item.headline,
        "image_prompt": item.image_prompt,
        "revision_notes": item.revision_notes,
        "channel": item.channel,
        "format": item.format,
        "layout": item.layout,
        "status": item.status,
        "scheduled_at": _iso(item.scheduled_at),
        "approved_at": _iso(item.approved_at),
        "published_at": _iso(item.published_at),
        "art_ready": bool(item.art_path),
        "meta_container_id": item.meta_container_id,
        "instagram_media_id": item.instagram_media_id,
        "facebook_post_id": item.facebook_post_id,
        "error_message": error_message,
        "created_at": _iso(item.created_at),
        "updated_at": _iso(item.updated_at),
    }


def _get(db: Session, content_id: int) -> MarketingContent:
    item = db.query(MarketingContent).filter(MarketingContent.id == content_id).first()
    if not item:
        raise HTTPException(404, "Publicação não encontrada.")
    return item


async def _publish(item: MarketingContent, db: Session) -> MarketingContent:
    if not item.art_path:
        raise HTTPException(409, "Envie o vídeo antes de publicar." if item.layout == "reel" else "Gere a arte antes de publicar.")
    if not item.approved_at:
        raise HTTPException(409, "A publicação precisa ser aprovada antes do envio.")
    if item.status == "published":
        return item

    item.status = "publishing"
    item.error_message = ""
    db.commit()
    db.refresh(item)
    try:
        image_url = await signed_art_url(item.art_path)
        meta = MetaMarketingService()
        video = is_video_path(item.art_path)
        if item.layout == "carousel" or video:
            # Reel, story em vídeo e carrossel: o contêiner é criado uma vez e
            # publicado quando a Meta terminar, talvez numa rodada seguinte.
            if not item.meta_container_id:
                if item.layout == "carousel":
                    extras = json.loads(item.extra_art_paths or "[]")
                    urls = [await signed_art_url(p, 86400) for p in [item.art_path, *extras]]
                    item.meta_container_id = await meta.create_carousel_container(urls, item.caption)
                else:
                    url = await signed_art_url(item.art_path, 86400)
                    dados = {"video_url": url, "media_type": "STORIES" if item.layout == "story" else "REELS"}
                    if item.layout != "story":
                        dados.update({"caption": item.caption, "share_to_feed": "true"})
                    item.meta_container_id = await meta.create_container(dados, "o vídeo")
                db.commit()
            try:
                ready = await meta.container_ready(item.meta_container_id, "do vídeo" if video else "do carrossel", 12)
            except ContainerExpired:
                # Ficou mais de 24 h esperando (fila parada, por exemplo): a Meta
                # descarta o contêiner. Limpa o id para a próxima rodada criar outro.
                item.meta_container_id = ""
                item.status = "processing"
                db.commit()
                db.refresh(item)
                return item
            if not ready:
                item.status = "processing"
                db.commit()
                db.refresh(item)
                return item
            item.instagram_media_id = await meta.publish_ready(item.meta_container_id, "a publicação")
        elif item.layout == "story":
            result = await meta.publish_instagram_story(image_url, video=video)
            item.meta_container_id = result["container_id"]
            item.instagram_media_id = result["media_id"]
        else:
            if item.channel in {"instagram", "both"}:
                result = await meta.publish_instagram_image(image_url, item.caption)
                item.meta_container_id = result["container_id"]
                item.instagram_media_id = result["media_id"]
            if item.channel in {"facebook", "both"}:
                item.facebook_post_id = await meta.publish_facebook_image(image_url, item.caption)
        item.status = "published"
        item.published_at = datetime.now(timezone.utc)
    except HTTPException as exc:
        item.status = "failed"
        item.error_message = str(exc.detail)
        db.commit()
        raise
    except Exception as exc:
        item.status = "failed"
        item.error_message = "Falha inesperada ao publicar na Meta."
        db.commit()
        raise HTTPException(502, item.error_message) from exc
    db.commit()
    db.refresh(item)
    return item


@router.get("")
def list_content(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(MarketingContent)
    if status:
        query = query.filter(MarketingContent.status == status)
    items = query.order_by(MarketingContent.scheduled_at.asc(), MarketingContent.created_at.desc()).all()
    return {"items": [_serialize(item) for item in items], "total": len(items)}


@router.post("", status_code=201)
def create_content(payload: ContentCreate, db: Session = Depends(get_db)):
    is_reel = payload.layout == "reel"
    item = MarketingContent(
        title=payload.title.strip(),
        brief=payload.brief.strip(),
        caption=payload.caption.strip(),
        # Reel é vídeo e só existe no Instagram: a API de Reels do Facebook é outra.
        channel="instagram" if is_reel else payload.channel,
        format="video" if is_reel else "image",
        layout=payload.layout,
        scheduled_at=_utc(payload.scheduled_at),
        status="draft",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.get("/config/status")
def content_config_status():
    cloudflare_ready = bool(settings.cloudflare_account_id and settings.cloudflare_api_token)
    cloudflare_models = cloudflare_image_models() if cloudflare_ready else []
    return {
        "api_version": 3,
        "feedback_learning": True,
        # Story sai do molde em código desde 30/11/2026: não depende de provedor.
        # Os campos de modelo abaixo valem só para a cena e a foto do feed.
        "art_generation": True,
        "story_art": "template",
        "art_provider": "Cloudflare Workers AI" if cloudflare_ready else "OpenAI" if settings.openai_api_key else None,
        "art_model": (
            cloudflare_models[0]
            if cloudflare_models
            else settings.openai_image_model if settings.openai_api_key else None
        ),
        "art_fallback_model": cloudflare_models[1] if len(cloudflare_models) > 1 else None,
        "storage": bool(settings.site_supabase_url and settings.site_supabase_service_role_key),
        "meta": bool(
            (settings.meta_page_access_token or settings.meta_access_token)
            and (settings.meta_page_id or settings.instagram_business_account_id)
        ),
        "scheduler": bool(settings.marketing_cron_secret or settings.cron_secret),
    }


@router.post("/topic-suggestions")
async def topic_suggestions(db: Session = Depends(get_db)):
    existing_titles = [row[0] for row in db.query(MarketingContent.title).order_by(MarketingContent.created_at.desc()).limit(40).all()]
    try:
        recent = await MetaMarketingService().instagram_media()
        captions = [str(post.get("caption", ""))[:700] for post in recent if post.get("caption")]
    except Exception:
        captions = []
    learned = await learned_guidance(db)
    return {"suggestions": await suggest_content_topics(captions, existing_titles, learned.get("copy", ""))}


@router.get("/learning")
def content_learning(db: Session = Depends(get_db)):
    """O que a IA já aprendeu com os feedbacks, para a tela poder mostrar e auditar."""
    return learning_snapshot(db)


@router.delete("/learning/feedback/{feedback_id}", status_code=204)
def remove_feedback(feedback_id: int, db: Session = Depends(get_db)):
    if not delete_feedback(db, feedback_id):
        raise HTTPException(404, "Feedback não encontrado.")


@router.post("/process-due")
async def process_due(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    due = (
        db.query(MarketingContent)
        .filter(MarketingContent.status == "scheduled")
        .filter(MarketingContent.scheduled_at.isnot(None))
        .filter(MarketingContent.scheduled_at <= now)
        .order_by(MarketingContent.scheduled_at.asc())
        .limit(10)
        .all()
    )
    # Vídeo e carrossel que a Meta ainda processava na rodada anterior. Entram
    # com ou sem data: o "Publicar agora" de um Reel também para aqui.
    in_flight = (
        db.query(MarketingContent)
        .filter(MarketingContent.status == "processing")
        .order_by(MarketingContent.updated_at.asc())
        .limit(10)
        .all()
    )
    published: list[int] = []
    processing: list[int] = []
    failed: list[dict] = []
    for item in [*in_flight, *due]:
        try:
            await _publish(item, db)
            if item.status == "published":
                published.append(item.id)
            else:
                processing.append(item.id)
        except HTTPException as exc:
            failed.append({"id": item.id, "error": str(exc.detail)})
    return {
        "processed": len(due) + len(in_flight),
        "published": published,
        "processing": processing,
        "failed": failed,
    }


@router.post("/stories/ensure-daily")
async def ensure_daily_story(request: Request, db: Session = Depends(get_db)):
    """Cron diário — se não houver post de feed agendado/publicado pra hoje,
    gera um rascunho de Story por IA e deixa esperando aprovação no Estúdio.
    Não publica sozinho: a usuária revisa e agenda como qualquer outro item."""
    cron_secret = settings.marketing_cron_secret or settings.cron_secret
    authorization = request.headers.get('authorization', '')
    if not cron_secret or not secrets.compare_digest(authorization, f'Bearer {cron_secret}'):
        raise HTTPException(403, "Secret inválido.")

    today = datetime.now(BRAZIL_TZ).date()
    start = datetime.combine(today, time.min, tzinfo=BRAZIL_TZ).astimezone(timezone.utc)
    end = datetime.combine(today, time.max, tzinfo=BRAZIL_TZ).astimezone(timezone.utc)

    has_feed_today = (
        db.query(MarketingContent)
        .filter(
            MarketingContent.layout == "feed",
            MarketingContent.status.in_(["scheduled", "publishing", "published"]),
            MarketingContent.scheduled_at.isnot(None),
            MarketingContent.scheduled_at >= start,
            MarketingContent.scheduled_at <= end,
        )
        .first()
    )
    if has_feed_today:
        return {"created": False, "reason": "já existe um post de feed para hoje"}

    has_story_today = (
        db.query(MarketingContent)
        .filter(
            MarketingContent.layout == "story",
            MarketingContent.created_at >= start,
            MarketingContent.created_at <= end,
        )
        .first()
    )
    if has_story_today:
        return {"created": False, "reason": "o story de hoje já foi gerado"}

    existing_titles = [row[0] for row in db.query(MarketingContent.title).order_by(MarketingContent.created_at.desc()).limit(40).all()]
    try:
        recent = await MetaMarketingService().instagram_media()
        captions = [str(post.get("caption", ""))[:600] for post in recent if post.get("caption")]
    except Exception:
        captions = []
    learned = await learned_guidance(db)
    suggestions = await suggest_content_topics(captions, existing_titles, learned.get("copy", ""))
    topic = suggestions[0] if suggestions else FALLBACK_TOPIC_SUGGESTIONS[0]

    item = MarketingContent(
        title=topic["title"][:180],
        brief=topic.get("brief", "")[:4000],
        channel="instagram",
        format="image",
        layout="story",
        status="generating",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    try:
        generated = await generate_copy_and_prompt(item.title, item.brief, captions, learned=learned)
        item.caption = generated["caption"]
        item.headline = generated["headline"][:200]
        item.image_prompt = generated["image_prompt"]
        db.commit()
        item.art_path = await generate_art(
            item.image_prompt,
            generated["headline"],
            caption=item.caption or "",
            title=item.title or "",
            brief=item.brief or "",
        )
        item.status = "awaiting_approval"
    except HTTPException as exc:
        item.status = "failed"
        item.error_message = str(exc.detail)
    db.commit()
    db.refresh(item)
    return {"created": True, "id": item.id}


@router.get("/{content_id}")
def get_content(content_id: int, db: Session = Depends(get_db)):
    return _serialize(_get(db, content_id))


@router.patch("/{content_id}")
def update_content(content_id: int, payload: ContentUpdate, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    if item.status not in EDITABLE_STATUSES:
        raise HTTPException(409, "Esta publicação não pode mais ser editada.")
    values = payload.model_dump(exclude_unset=True)
    if item.layout == "reel" and values.get("channel", "instagram") != "instagram":
        raise HTTPException(422, "Reels são publicados só no Instagram.")
    if "scheduled_at" in values:
        values["scheduled_at"] = _utc(values["scheduled_at"])
    for key, value in values.items():
        setattr(item, key, value.strip() if isinstance(value, str) else value)
    if item.status in {"approved", "scheduled"} and item.scheduled_at:
        item.status = "scheduled"
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.get("/{content_id}/art")
async def get_art(content_id: int, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    return await art_response(item.art_path)


@router.get("/{content_id}/canva-export")
async def export_for_canva(content_id: int, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    if item.layout == "reel":
        raise HTTPException(409, "Reels são vídeo; edite no seu editor de vídeo e reenvie o arquivo.")
    art_content, _ = await read_art_bytes(item.art_path)
    try:
        content = await build_canva_pptx(art_content, item.title)
    except Exception as exc:
        raise HTTPException(502, "Não foi possível montar o arquivo editável para o Canva.") from exc
    filename = f"4core-conteudo-{item.id}-canva-editavel.pptx"
    return StreamingResponse(
        io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{content_id}/art/upload")
async def upload_edited_art(
    content_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    item = _get(db, content_id)
    if item.status in BUSY_STATUSES:
        raise HTTPException(409, "Esta publicação não pode receber uma nova arte agora.")
    if item.layout == "reel":
        raise HTTPException(409, "Reels recebem vídeo: use o envio de vídeo.")
    if file.content_type not in {"image/png", "image/jpeg", "image/webp"}:
        raise HTTPException(422, "Envie a arte exportada do Canva em PNG, JPG ou WEBP.")
    content = await file.read(15 * 1024 * 1024 + 1)
    if len(content) > 15 * 1024 * 1024:
        raise HTTPException(413, "A imagem deve ter no máximo 15 MB.")
    normalized = normalize_uploaded_art(content, (1080, 1920) if item.layout == "story" else (1080, 1350))
    item.art_path = await store_generated_art(normalized, "image/png")
    item.status = "awaiting_approval"
    item.approved_at = None
    item.error_message = ""
    item.meta_container_id = ""
    item.instagram_media_id = ""
    item.facebook_post_id = ""
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{content_id}/carousel/upload")
async def upload_carousel(
    content_id: int,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
):
    """Recebe de 2 a 10 cartões 4:5 de um carrossel, na ordem de exibição.

    Vai tudo numa requisição só, e o total precisa caber nos 4,5 MB da Vercel:
    mande os cartões em JPG."""
    item = _get(db, content_id)
    if item.layout != "carousel":
        raise HTTPException(409, "Este conteúdo não é um carrossel.")
    if item.status in {"generating", "publishing", "processing", "published"}:
        raise HTTPException(409, "Este carrossel não pode receber cartões agora.")
    if not 2 <= len(files) <= 10:
        raise HTTPException(422, "O carrossel precisa de 2 a 10 cartões.")
    caminhos = []
    for arquivo in files:
        if arquivo.content_type not in {"image/png", "image/jpeg", "image/webp"}:
            raise HTTPException(422, "Envie os cartões em PNG, JPG ou WEBP.")
        bruto = await arquivo.read(5 * 1024 * 1024)
        caminhos.append(await store_generated_art(normalize_uploaded_art(bruto, (1080, 1350)), "image/png"))
    item.art_path = caminhos[0]
    item.extra_art_paths = json.dumps(caminhos[1:])
    item.status = "awaiting_approval"
    item.approved_at = None
    item.error_message = ""
    item.meta_container_id = ""
    item.instagram_media_id = ""
    item.facebook_post_id = ""
    db.commit()
    db.refresh(item)
    return _serialize(item)


def _ready_for_video(item: MarketingContent) -> None:
    if item.layout not in VIDEO_LAYOUTS:
        raise HTTPException(409, "Vídeo é só para Stories e Reels.")
    if item.status in BUSY_STATUSES:
        raise HTTPException(409, "Esta publicação não pode receber um vídeo agora.")


def _attach_video(item: MarketingContent, art_path: str, db: Session) -> dict:
    item.art_path = art_path
    item.format = "video"
    # Vídeo novo invalida a aprovação anterior: quem aprovou viu outro vídeo.
    item.status = "awaiting_approval"
    item.approved_at = None
    item.error_message = ""
    item.meta_container_id = ""
    item.instagram_media_id = ""
    item.facebook_post_id = ""
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{content_id}/video/upload-url")
async def video_upload_url(content_id: int, payload: VideoUploadRequest, db: Session = Depends(get_db)):
    """Com Supabase: devolve URL assinada para o navegador subir o vídeo direto,
    sem passar pelo limite de 4,5 MB do corpo na Vercel. Sem Supabase (ambiente
    local): avisa que o envio é pela própria API."""
    item = _get(db, content_id)
    _ready_for_video(item)
    if not storage_configured():
        return {"mode": "direct"}
    return {"mode": "signed", **(await create_video_upload_url(payload.content_type))}


@router.post("/{content_id}/video/confirm")
async def confirm_video(content_id: int, payload: VideoConfirmRequest, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    _ready_for_video(item)
    object_path = payload.object_path.strip().lstrip("/")
    if not object_path.startswith("reels/") or ".." in object_path or not object_path.endswith(tuple(VIDEO_EXTENSIONS.values())):
        raise HTTPException(422, "Caminho de vídeo inválido.")
    if not await storage_object_exists(object_path):
        raise HTTPException(409, "O vídeo ainda não chegou ao Storage. Tente enviar de novo.")
    return _attach_video(item, f"{STORAGE_PREFIX}{object_path}", db)


@router.post("/{content_id}/video/upload")
async def upload_video_direct(content_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Envio pela própria API: no ambiente local e nos scripts de reels/trabalho.
    Na Vercel o corpo é cortado em ~4,5 MB, então lá o vídeo precisa sair
    comprimido do editor (ou ir pelo upload-url)."""
    item = _get(db, content_id)
    _ready_for_video(item)
    if file.content_type not in VIDEO_EXTENSIONS:
        raise HTTPException(422, "Envie o vídeo em MP4 ou MOV.")
    content = await file.read(MAX_DIRECT_VIDEO_BYTES + 1)
    if len(content) > MAX_DIRECT_VIDEO_BYTES:
        raise HTTPException(413, "O vídeo deve ter no máximo 200 MB.")
    return _attach_video(item, await store_generated_art(content, file.content_type), db)


@router.get("/{content_id}/video-url")
async def video_url(content_id: int, db: Session = Depends(get_db)):
    """Para o player da tela: URL temporária no Storage, sem passar o vídeo pela API
    (que na Vercel não devolve respostas grandes). Local: a tela usa /art."""
    item = _get(db, content_id)
    if not item.art_path or not is_video_path(item.art_path):
        raise HTTPException(404, "Este conteúdo não tem vídeo.")
    if not item.art_path.startswith(STORAGE_PREFIX):
        return {"url": None}
    return {"url": await signed_art_url(item.art_path, expires_in=3600)}


class RedoRequest(BaseModel):
    pedido: str = Field(min_length=3, max_length=600)


@router.post("/{content_id}/redo")
async def redo(content_id: int, payload: RedoRequest, db: Session = Depends(get_db)):
    """Refaz a peça aplicando um pedido escrito em português.

    Diferente de `/reject`, que marca e devolve para a fila esperando alguém
    rodar a esteira de novo: aqui o ajuste é aplicado na hora."""
    from app.services.marketing_agent_service import redo_piece

    return await redo_piece(db, content_id, payload.pedido)


@router.post("/{content_id}/rerender-story")
async def rerender_story(content_id: int, db: Session = Depends(get_db)):
    """Refaz só a arte do story no molde atual, sem mexer em texto, data ou status.

    Criado em 30/11/2026 para trocar a arte dos stories já agendados, que tinham
    saído de foto por IA. A paleta sazonal é a do dia do agendamento.
    """
    item = _get(db, content_id)
    if item.layout != "story":
        raise HTTPException(409, "Só stories são refeitos por aqui.")
    if item.status in {"publishing", "published"}:
        raise HTTPException(409, "Uma publicação enviada não pode ser refeita.")
    headline = item.headline or item.title
    if not headline:
        raise HTTPException(409, "O story não tem título para montar a arte.")
    dia = item.scheduled_at.astimezone(BRAZIL_TZ).date() if item.scheduled_at else None
    content, _variante = await render_story_png(
        headline,
        caption=item.caption or "",
        title=item.title or "",
        brief=item.brief or "",
        palette=active_story_palette(dia),
        use_active_palette=False,
    )
    item.art_path = await store_generated_art(content, "image/png")
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{content_id}/generate")
async def generate_content(content_id: int, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    if item.layout != "story":
        raise HTTPException(409, "Geração de arte por IA agora é só para Stories. Publicações de feed usam arte enviada pronta.")
    if item.status in {"publishing", "published"}:
        raise HTTPException(409, "Uma publicação enviada não pode ser regenerada.")
    item.status = "generating"
    item.error_message = ""
    db.commit()
    try:
        try:
            recent = await MetaMarketingService().instagram_media()
            captions = [str(post.get("caption", ""))[:600] for post in recent if post.get("caption")]
        except Exception:
            captions = []
        learned = await learned_guidance(db)
        generated = await generate_copy_and_prompt(
            item.title, item.brief, captions, item.revision_notes or "", learned
        )
        item.caption = generated["caption"]
        item.headline = generated["headline"][:200]
        item.image_prompt = generated["image_prompt"]
        db.commit()
        item.art_path = await generate_art(
            item.image_prompt,
            generated["headline"],
            caption=item.caption or "",
            title=item.title or "",
            brief=item.brief or "",
        )
        item.status = "awaiting_approval"
    except HTTPException as exc:
        item.status = "draft"
        item.error_message = str(exc.detail)
        db.commit()
        raise
    db.commit()
    db.refresh(item)
    return _serialize(item)


class CaptionRequest(BaseModel):
    caption_reference: str = Field(default="", max_length=4000)


@router.post("/{content_id}/generate-caption")
async def generate_content_caption(content_id: int, payload: CaptionRequest, db: Session = Depends(get_db)):
    """Só a legenda — usada quando a arte já existe (gerada aqui ou enviada
    pronta pela usuária) e não precisa passar pelo gerador de imagem de novo.
    Se caption_reference vier preenchida, a IA imita o tom/estrutura dela
    (trocando qualquer nome de empresa mencionado por "4Core")."""
    item = _get(db, content_id)
    if item.status in {"generating", "publishing", "published"}:
        raise HTTPException(409, "Esta publicação não pode ter a legenda gerada agora.")
    try:
        recent = await MetaMarketingService().instagram_media()
        captions = [str(post.get("caption", ""))[:600] for post in recent if post.get("caption")]
    except Exception:
        captions = []
    learned = await learned_guidance(db)
    item.caption = await generate_caption_only(
        item.title, item.brief, payload.caption_reference, captions, learned.get("copy", "")
    )
    item.error_message = ""
    if item.art_path:
        item.status = "awaiting_approval"
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{content_id}/approve")
def approve_content(content_id: int, payload: ApprovalRequest, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    if not item.art_path or (not item.caption and item.layout != "story"):
        if item.layout == "reel":
            raise HTTPException(409, "Envie o vídeo e escreva a legenda antes de aprovar o Reel.")
        raise HTTPException(409, "Gere e revise a arte antes de aprovar.")
    if payload.scheduled_at is not None:
        item.scheduled_at = _utc(payload.scheduled_at)
    item.approved_at = datetime.now(timezone.utc)
    item.error_message = ""
    item.status = "scheduled" if item.scheduled_at else "approved"
    db.commit()
    db.refresh(item)
    return _serialize(item)


@router.post("/{content_id}/reject")
def reject_content(content_id: int, payload: RejectRequest, db: Session = Depends(get_db)):
    """Um pedido de ajuste tem dois efeitos, de propósito: entra em revision_notes
    para a próxima versão desta peça resolver, e entra no aprendizado como feedback
    negativo, para não voltar nos stories seguintes. error_message fica limpo porque
    ajuste pedido não é falha de sistema e não deve aparecer como erro na tela."""
    item = _get(db, content_id)
    if item.status == "published":
        raise HTTPException(409, "Uma publicação enviada não pode ser rejeitada.")
    item.status = "rejected"
    item.approved_at = None
    item.error_message = ""
    _append_revision_note(item, payload.reason)
    db.commit()
    # O aprendizado alimenta o gerador de artes; vídeo de Reel é gravado fora do
    # ERP, então o ajuste dele fica só em revision_notes.
    if payload.reason.strip() and item.layout != "reel":
        record_feedback(
            db,
            content=item,
            sentiment="disliked",
            notes=payload.reason,
            aspects=payload.aspects,
        )
    db.refresh(item)
    return _serialize(item)


@router.get("/{content_id}/feedback")
def content_feedback(content_id: int, db: Session = Depends(get_db)):
    _get(db, content_id)
    return {"items": [_serialize_feedback(feedback) for feedback in list_feedback(db, content_id)], "aspects": ASPECT_LABELS}


@router.post("/{content_id}/feedback", status_code=201)
def add_content_feedback(content_id: int, payload: FeedbackRequest, db: Session = Depends(get_db)):
    """Feedback vale para sempre e para todas as artes, então funciona em qualquer
    status, inclusive depois de publicado: é justamente vendo o story no ar que se
    percebe o que não funcionou."""
    item = _get(db, content_id)
    if not payload.notes.strip() and not payload.aspects:
        raise HTTPException(422, "Escreva o que achou ou marque ao menos um aspecto.")
    feedback = record_feedback(
        db,
        content=item,
        sentiment=payload.sentiment,
        notes=payload.notes,
        aspects=payload.aspects,
    )
    return {"feedback": _serialize_feedback(feedback), "learning": learning_snapshot(db)}


@router.post("/{content_id}/publish")
async def publish_now(content_id: int, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    return _serialize(await _publish(item, db))


@router.delete("/{content_id}", status_code=204)
def delete_content(content_id: int, db: Session = Depends(get_db)):
    item = _get(db, content_id)
    if item.status in {"publishing", "published"}:
        raise HTTPException(409, "Publicações enviadas não podem ser excluídas.")
    db.delete(item)
    db.commit()
