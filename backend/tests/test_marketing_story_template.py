"""Story sai do molde em código: nenhuma chamada a Cloudflare ou OpenRouter."""

import asyncio
import io
import unittest
from unittest.mock import AsyncMock, patch

from PIL import Image

from app.services import marketing_content_service as svc


def _fail(*_a, **_k):
    raise AssertionError("modelo de imagem chamado para story")


class StoryTemplateTests(unittest.TestCase):
    def setUp(self):
        self.stored: list[bytes] = []

        async def fake_store(content, mime):
            self.stored.append(content)
            return "marketing/fake.png"

        self.patches = [
            patch.object(svc, "store_generated_art", fake_store),
            patch.object(svc, "_generate_cloudflare_image", AsyncMock(side_effect=_fail)),
            patch.object(svc, "_generate_openrouter_image", AsyncMock(side_effect=_fail)),
            patch.object(svc, "_generate_openrouter_scene", AsyncMock(side_effect=_fail)),
            patch.object(svc, "_generate_cloudflare_art", AsyncMock(side_effect=_fail)),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def _assert_story_png(self, content: bytes):
        image = Image.open(io.BytesIO(content))
        self.assertEqual(image.format, "PNG")
        self.assertEqual(image.size, (1080, 1920))

    def test_generate_art_with_usage_story_sem_modelo(self):
        path, usage = asyncio.run(
            svc.generate_art_with_usage("prompt qualquer", "Seu ponto está em dia?", "story")
        )
        self.assertEqual(path, "marketing/fake.png")
        self.assertIsNone(usage)
        self._assert_story_png(self.stored[-1])

    def test_generate_art_story_sem_modelo(self):
        path = asyncio.run(
            svc.generate_art("p", "Multa por ponto irregular", caption="Evite autuação e multa na fiscalização.")
        )
        self.assertEqual(path, "marketing/fake.png")
        self._assert_story_png(self.stored[-1])

    def test_variantes(self):
        variante, kwargs = svc.story_variant("Multa na fiscalização", "ponto irregular gera autuação")
        self.assertEqual(variante, "dado")
        self.assertTrue(kwargs["number"])
        variante, kwargs = svc.story_variant(
            "Cultura de time forte", "Gente feliz entrega mais todos os dias. #rh"
        )
        self.assertEqual(variante, "titulo")
        self.assertEqual(kwargs["cta"], "Fale com a 4Core")
        self.assertEqual(kwargs["support"], "Gente feliz entrega mais todos os dias.")

    def test_variante_produto(self):
        from app.services.marketing_brand_system import PRODUCT_CATALOG

        produto = PRODUCT_CATALOG[0]
        variante, kwargs = svc.story_variant("x", product=produto)
        self.assertEqual(variante, "produto")
        self.assertEqual(kwargs["label"], produto["name"])
        self.assertEqual(kwargs["cta"], "Peça uma demonstração")
        self.assertLessEqual(len(kwargs["bullets"]), 2)

    def test_logo_local(self):
        self.assertTrue(svc.BRAND_LOGO_PATH.is_file())


if __name__ == "__main__":
    unittest.main()


def test_story_em_video_publica_com_video_url(monkeypatch):
    """Story com arte .mp4 vai para a Meta como video_url, e o de imagem como image_url."""
    import asyncio
    from app.services import meta_marketing_service as meta_mod

    enviados = []

    class Resp:
        def __init__(self, payload, code=200):
            self._p, self.status_code = payload, code

        def json(self):
            return self._p

    class Cliente:
        def __init__(self, *a, **k): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, url, data=None, **k):
            enviados.append(data)
            return Resp({"id": "c1"})
        async def get(self, url, params=None, **k):
            return Resp({"status_code": "FINISHED"})

    servico = meta_mod.MetaMarketingService()

    async def ig(*a, **k): return "ig1"
    async def tok(*a, **k): return (None, "t")
    async def pub(*a, **k): return "m1"
    monkeypatch.setattr(servico, "get_instagram_account_id", ig)
    monkeypatch.setattr(servico, "_page_token_async", tok)
    monkeypatch.setattr(servico, "_publish_container", pub)
    monkeypatch.setattr(meta_mod.httpx, "AsyncClient", Cliente)

    asyncio.run(servico.publish_instagram_story("https://x/v.mp4", video=True))
    asyncio.run(servico.publish_instagram_story("https://x/a.png"))
    assert enviados[0]["video_url"] == "https://x/v.mp4" and "image_url" not in enviados[0]
    assert enviados[1]["image_url"] == "https://x/a.png" and "video_url" not in enviados[1]
