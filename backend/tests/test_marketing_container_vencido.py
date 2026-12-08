"""Contêiner de vídeo ou carrossel que venceu na Meta.

A Meta guarda o contêiner por 24 h. Em 30/11/2026 a fila parou por 8 dias, e o
Reel 145 voltou com um contêiner vencido, que o ERP tentava reaproveitar para
sempre. Agora o vencido é descartado e a rodada seguinte cria outro."""

import asyncio
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import httpx

from app.routes import marketing_content
from app.services.meta_marketing_service import ContainerExpired, MetaMarketingService


def _vencido(_request: httpx.Request) -> httpx.Response:
    return httpx.Response(
        200,
        json={"status_code": "EXPIRED", "status": "Finished: Media has been uploaded and it is ready to be published."},
    )


class ContainerVencidoTests(unittest.TestCase):
    def test_espera_do_conteiner_avisa_que_venceu(self):
        servico = MetaMarketingService()

        async def main():
            async with httpx.AsyncClient(transport=httpx.MockTransport(_vencido)) as client:
                await servico._await_container(client, "tok", "cont-velho", "do vídeo", 3)

        with self.assertRaises(ContainerExpired):
            asyncio.run(main())

    def test_reel_com_conteiner_vencido_volta_para_a_fila_sem_o_conteiner(self):
        item = SimpleNamespace(
            id=145,
            art_path="reels/abc.mp4",
            approved_at=datetime(2026, 11, 29, tzinfo=timezone.utc),
            status="processing",
            error_message="",
            layout="feed",
            caption="legenda",
            meta_container_id="cont-velho",
            instagram_media_id="",
        )
        meta = MagicMock()
        meta.container_ready = AsyncMock(side_effect=ContainerExpired("cont-velho"))
        meta.publish_ready = AsyncMock()
        db = MagicMock()

        with patch.object(marketing_content, "MetaMarketingService", return_value=meta), patch.object(
            marketing_content, "signed_art_url", AsyncMock(return_value="https://arte")
        ):
            asyncio.run(marketing_content._publish(item, db))

        self.assertEqual(item.meta_container_id, "")
        self.assertEqual(item.status, "processing")
        meta.publish_ready.assert_not_called()


if __name__ == "__main__":
    unittest.main()
