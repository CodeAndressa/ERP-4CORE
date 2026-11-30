"""Cria, envia e agenda no ERP os stories em vídeo.

Uso: python agendar_stories_video.py [--aplicar]
Sem --aplicar só mostra o que faria. O token vem de ~/.claude/db/.erp_token,
gravado pelo entrar-erp.ps1, e nunca é impresso.
"""
import sys
from pathlib import Path

import httpx

API = "https://4core-backend.vercel.app/marketing/content"
PASTA = Path(__file__).resolve().parents[1] / "prontos" / "stories-video" / "envio"

# Horário em UTC: 21h UTC = 18h em Brasília, fora do horário dos stories de
# imagem (9h), para não brigar com eles no mesmo dia.
AGENDA = [
    ("story-video-1-suporte-tem-gente.mp4", "Story vídeo: do outro lado do suporte tem gente", "2026-12-02T21:00:00Z"),
    ("story-video-3-thay-confianca.mp4", "Story vídeo: mais que tecnologia, confiança (Thay)", "2026-12-04T21:00:00Z"),
    ("story-video-4-rep-p.mp4", "Story vídeo: o mais moderno é o REP-P", "2026-12-08T21:00:00Z"),
    ("story-video-2-larissa-ativo.mp4", "Story vídeo: relógio como ativo de segurança (Larissa)", "2026-12-10T21:00:00Z"),
]


def main() -> None:
    aplicar = "--aplicar" in sys.argv
    token = (Path.home() / ".claude" / "db" / ".erp_token").read_text().strip()
    h = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=120) as c:
        existentes = {i["title"] for i in c.get(API, headers=h).raise_for_status().json()["items"]}
        for arquivo, titulo, quando in AGENDA:
            video = PASTA / arquivo
            if titulo in existentes:
                print("já existe, pulei:", titulo)
                continue
            print(f"{quando}  {titulo}  ({video.stat().st_size / 1e6:.1f} MB)")
            if not aplicar:
                continue
            item = c.post(API, headers=h, json={"title": titulo, "layout": "story", "channel": "instagram"}).raise_for_status().json()
            with video.open("rb") as f:
                c.post(f"{API}/{item['id']}/video/upload", headers=h,
                       files={"file": (arquivo, f, "video/mp4")}).raise_for_status()
            final = c.post(f"{API}/{item['id']}/approve", headers=h, json={"scheduled_at": quando}).raise_for_status().json()
            print("   ok id", final["id"], final["status"], final["scheduled_at"], final["format"])


if __name__ == "__main__":
    main()
