"""Fila de vídeo e carrossel depois de juntar as duas versões de Reel (15/12/2026).

A main tinha um motor só de Reel (status "publishing" com contêiner) e a branch de
stories um motor geral de vídeo e carrossel (status "processing"). Ficou o da
branch, que já roda em produção. Estes testes guardam o que a versão da main
cobria e a da branch não: o Reel do "Publicar agora" não tem data e mesmo assim
precisa voltar na rodada seguinte da fila."""

import asyncio
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.models.marketing import MarketingContent
from app.routes import marketing_content


class FilaDeVideoTests(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        MarketingContent.__table__.create(engine)
        self.db = Session(engine)

    def tearDown(self):
        self.db.close()

    def _item(self, **campos) -> MarketingContent:
        valores = dict(
            title="Reel de teste",
            layout="reel",
            format="video",
            channel="instagram",
            caption="legenda",
            art_path="reels/abc.mp4",
            approved_at=datetime(2026, 12, 15, tzinfo=timezone.utc),
            meta_container_id="cont-1",
        )
        valores.update(campos)
        item = MarketingContent(**valores)
        self.db.add(item)
        self.db.commit()
        return item

    def _rodar_fila(self, pronto: bool):
        meta = MagicMock()
        meta.container_ready = AsyncMock(return_value=pronto)
        meta.publish_ready = AsyncMock(return_value="ig-123")
        with patch.object(marketing_content, "MetaMarketingService", return_value=meta), patch.object(
            marketing_content, "signed_art_url", AsyncMock(return_value="https://video")
        ):
            return asyncio.run(marketing_content.process_due(self.db)), meta

    def test_reel_sem_data_que_a_meta_terminou_e_publicado_pela_fila(self):
        item = self._item(status="processing", scheduled_at=None)

        resultado, meta = self._rodar_fila(pronto=True)

        self.assertEqual(resultado["published"], [item.id])
        self.assertEqual(item.status, "published")
        self.assertEqual(item.instagram_media_id, "ig-123")
        meta.publish_ready.assert_awaited_once()

    def test_reel_ainda_processando_fica_na_fila(self):
        futuro = datetime.now(timezone.utc) + timedelta(days=1)
        item = self._item(status="processing", scheduled_at=futuro)

        resultado, _ = self._rodar_fila(pronto=False)

        self.assertEqual(resultado["processing"], [item.id])
        self.assertEqual(item.status, "processing")

    def test_story_em_video_nao_recebe_imagem_de_capa_nem_legenda_na_meta(self):
        item = self._item(
            layout="story",
            status="scheduled",
            scheduled_at=datetime.now(timezone.utc) - timedelta(minutes=1),
            meta_container_id="",
            art_path="reels/story.mov",
        )
        meta = MagicMock()
        meta.create_container = AsyncMock(return_value="cont-story")
        meta.container_ready = AsyncMock(return_value=False)
        with patch.object(marketing_content, "MetaMarketingService", return_value=meta), patch.object(
            marketing_content, "signed_art_url", AsyncMock(return_value="https://video")
        ):
            asyncio.run(marketing_content.process_due(self.db))

        dados = meta.create_container.await_args.args[0]
        self.assertEqual(dados["media_type"], "STORIES")
        self.assertNotIn("caption", dados)
        self.assertEqual(item.status, "processing")


if __name__ == "__main__":
    unittest.main()
