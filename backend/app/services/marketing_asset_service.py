from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import httpx
from fastapi import HTTPException
from fastapi.responses import FileResponse, Response

from app.core.config import settings

LOCAL_ASSET_DIR = Path(__file__).resolve().parents[2] / "uploads" / "marketing"
STORAGE_PREFIX = "supabase:"
_BUCKET_READY = False


def _configured() -> bool:
    return bool(
        settings.site_supabase_url
        and settings.site_supabase_service_role_key
        and settings.marketing_assets_bucket
    )


def _headers(content_type: str | None = None) -> dict[str, str]:
    key = settings.site_supabase_service_role_key
    result = {"apikey": key, "Authorization": f"Bearer {key}"}
    if content_type:
        result["Content-Type"] = content_type
    return result


def _object_url(object_path: str) -> str:
    base = settings.site_supabase_url.rstrip("/")
    bucket = settings.marketing_assets_bucket.strip("/")
    return f"{base}/storage/v1/object/{bucket}/{object_path}"


async def _ensure_bucket(client: httpx.AsyncClient) -> None:
    global _BUCKET_READY
    if _BUCKET_READY or not _configured():
        return
    base = settings.site_supabase_url.rstrip("/")
    bucket = settings.marketing_assets_bucket.strip("/")
    response = await client.get(f"{base}/storage/v1/bucket/{bucket}", headers=_headers())
    if response.status_code == 200:
        _BUCKET_READY = True
        return
    response = await client.post(
        f"{base}/storage/v1/bucket",
        headers=_headers("application/json"),
        json={"id": bucket, "name": bucket, "public": False},
    )
    if response.status_code not in {200, 201, 409}:
        raise HTTPException(502, f"Falha ao preparar o Storage de marketing: {response.text[:200]}")
    _BUCKET_READY = True


VIDEO_EXTENSIONS = {"video/mp4": ".mp4", "video/quicktime": ".mov"}
_VIDEO_MIME = {ext: mime for mime, ext in VIDEO_EXTENSIONS.items()}


def is_video_path(art_path: str) -> bool:
    return art_path.lower().endswith(tuple(VIDEO_EXTENSIONS.values()))


def storage_configured() -> bool:
    return _configured()


async def create_video_upload_url(content_type: str) -> dict[str, str]:
    """URL assinada para o navegador enviar o vídeo direto ao Supabase Storage.

    O backend roda na Vercel, que corta o corpo da requisição em ~4,5 MB; um Reel
    passa disso fácil. Então o arquivo nunca atravessa a API: ela só assina o
    upload e depois confirma o caminho."""
    extension = VIDEO_EXTENSIONS.get(content_type)
    if not extension:
        raise HTTPException(422, "Envie o Reel em MP4 ou MOV.")
    if not _configured():
        raise HTTPException(409, "Supabase Storage não configurado.")
    object_path = f"reels/{uuid4().hex}{extension}"
    base = settings.site_supabase_url.rstrip("/")
    bucket = settings.marketing_assets_bucket.strip("/")
    async with httpx.AsyncClient(timeout=20.0) as client:
        await _ensure_bucket(client)
        response = await client.post(
            f"{base}/storage/v1/object/upload/sign/{bucket}/{object_path}",
            headers=_headers("application/json"),
            json={},
        )
    if response.status_code >= 400:
        raise HTTPException(502, f"Falha ao preparar o envio do vídeo: {response.text[:200]}")
    signed = response.json().get("url") or response.json().get("signedURL") or ""
    if not signed:
        raise HTTPException(502, "O Storage não retornou a URL de envio do vídeo.")
    if not signed.startswith("http"):
        signed = f"{base}/storage/v1{signed if signed.startswith('/') else '/' + signed}"
    return {"upload_url": signed, "object_path": object_path}


async def storage_object_exists(object_path: str) -> bool:
    if not _configured():
        return False
    # Range de 1 byte: confirma que o arquivo chegou sem baixar o vídeo inteiro.
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(_object_url(object_path), headers={**_headers(), "Range": "bytes=0-0"})
    return response.status_code < 400


async def store_generated_art(content: bytes, content_type: str = "image/png") -> str:
    extension = VIDEO_EXTENSIONS.get(content_type) or (
        ".jpg" if content_type == "image/jpeg" else ".webp" if content_type == "image/webp" else ".png"
    )
    folder = "reels" if content_type in VIDEO_EXTENSIONS else "generated"
    object_path = f"{folder}/{uuid4().hex}{extension}"
    if _configured():
        async with httpx.AsyncClient(timeout=120.0) as client:
            await _ensure_bucket(client)
            response = await client.post(
                _object_url(object_path),
                headers={**_headers(content_type), "x-upsert": "false"},
                content=content,
            )
        if response.status_code >= 400:
            raise HTTPException(502, f"Falha ao salvar a arte no Storage: {response.text[:200]}")
        return f"{STORAGE_PREFIX}{object_path}"

    LOCAL_ASSET_DIR.mkdir(parents=True, exist_ok=True)
    target = LOCAL_ASSET_DIR / f"{uuid4().hex}{extension}"
    target.write_bytes(content)
    return str(target)


async def art_response(art_path: str):
    if not art_path:
        raise HTTPException(404, "Esta publicação ainda não possui arte.")
    if art_path.startswith(STORAGE_PREFIX):
        if not _configured():
            raise HTTPException(500, "Supabase Storage não configurado.")
        object_path = art_path.removeprefix(STORAGE_PREFIX)
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(_object_url(object_path), headers=_headers())
        if response.status_code == 404:
            raise HTTPException(404, "Arte não encontrada.")
        if response.status_code >= 400:
            raise HTTPException(502, f"Falha ao ler a arte: {response.text[:200]}")
        return Response(content=response.content, media_type=response.headers.get("content-type", "image/png"))

    path = Path(art_path)
    if not path.exists():
        raise HTTPException(404, "Arte não encontrada.")
    return FileResponse(path, media_type=_VIDEO_MIME.get(path.suffix.lower()))


async def read_art_bytes(art_path: str) -> tuple[bytes, str]:
    if not art_path:
        raise HTTPException(404, "A publicação ainda não possui arte.")
    if art_path.startswith(STORAGE_PREFIX):
        if not _configured():
            raise HTTPException(500, "Supabase Storage não configurado.")
        object_path = art_path.removeprefix(STORAGE_PREFIX)
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(_object_url(object_path), headers=_headers())
        if response.status_code == 404:
            raise HTTPException(404, "Arte não encontrada.")
        if response.status_code >= 400:
            raise HTTPException(502, f"Falha ao ler a arte: {response.text[:200]}")
        return response.content, response.headers.get("content-type", "image/png")

    path = Path(art_path)
    if not path.exists():
        raise HTTPException(404, "Arte não encontrada.")
    extension = path.suffix.lower()
    content_type = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", **_VIDEO_MIME}.get(extension, "image/png")
    return path.read_bytes(), content_type


async def signed_art_url(art_path: str, expires_in: int = 3600) -> str:
    """Gera uma URL curta para a Meta baixar a arte somente durante a publicação."""
    if not art_path.startswith(STORAGE_PREFIX) or not _configured():
        raise HTTPException(
            409,
            "Para publicar na Meta, configure o Supabase Storage; arquivos locais não possuem URL pública segura.",
        )
    object_path = art_path.removeprefix(STORAGE_PREFIX)
    base = settings.site_supabase_url.rstrip("/")
    bucket = settings.marketing_assets_bucket.strip("/")
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(
            f"{base}/storage/v1/object/sign/{bucket}/{object_path}",
            headers=_headers("application/json"),
            json={"expiresIn": expires_in},
        )
    if response.status_code >= 400:
        raise HTTPException(502, f"Falha ao liberar a arte para publicação: {response.text[:200]}")
    signed = response.json().get("signedURL") or response.json().get("signedUrl")
    if not signed:
        raise HTTPException(502, "O Storage não retornou a URL temporária da arte.")
    if signed.startswith("http"):
        return signed
    if not signed.startswith("/storage/v1"):
        signed = f"/storage/v1{signed}" if signed.startswith("/") else f"/storage/v1/{signed}"
    return f"{base}{signed}"
