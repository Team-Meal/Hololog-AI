import asyncio
import unittest

import httpx

from app.agent.nodes import _save_meal
from app.core.config import settings


class AiCallbackContractTest(unittest.TestCase):
    def test_save_meal_uses_ai_callback_token_then_meals(self):
        calls = []

        def handler(request: httpx.Request) -> httpx.Response:
            calls.append((request.method, request.url.path, request.headers, request.read()))
            if request.url.path == "/diets/ai-callback":
                self.assertEqual(request.headers["x-internal-token"], settings.internal_api_key)
                return httpx.Response(201, json={"id": 9})
            if request.url.path == "/meals":
                return httpx.Response(201, json={"id": 9})
            return httpx.Response(404)

        async def run():
            async with httpx.AsyncClient(
                base_url="http://test",
                headers={"Authorization": "Bearer test", "Content-Type": "application/json"},
                transport=httpx.MockTransport(handler),
            ) as client:
                return await _save_meal(client, {
                    "date": "2026-07-01",
                    "meal_type": "LUNCH",
                    "menu_name": "현미밥",
                    "estimated_kcal": 100,
                    "estimated_protein_g": 10,
                    "estimated_fat_g": 5,
                    "estimated_sodium_mg": 300,
                }, 1)

        self.assertEqual(asyncio.run(run()), "9")
        self.assertEqual([call[1] for call in calls], ["/diets/ai-callback", "/meals"])


if __name__ == "__main__":
    unittest.main()
