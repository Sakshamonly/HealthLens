import asyncio
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

from fastapi import HTTPException
from starlette.requests import Request

from app.services.auth import require_user


class AuthTests(unittest.TestCase):
    def make_request(self, client):
        app = SimpleNamespace(
            state=SimpleNamespace(auth_http_client=client, auth_mode="supabase")
        )
        return Request({"type": "http", "headers": [], "app": app})

    def test_resolves_a_valid_supabase_user(self):
        client = SimpleNamespace(
            get=AsyncMock(
                return_value=SimpleNamespace(
                    status_code=200,
                    json=lambda: {"id": "5b2bb5b6-d3c8-4fb9-80f3-22b5ef89ed91"},
                )
            )
        )
        request = self.make_request(client)

        with unittest.mock.patch.dict(
            "os.environ",
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_PUBLISHABLE_KEY": "public-test-key",
            },
        ):
            user_id = asyncio.run(
                require_user(request, "Bearer synthetic-test-token")
            )

        self.assertEqual(user_id, "5b2bb5b6-d3c8-4fb9-80f3-22b5ef89ed91")
        client.get.assert_awaited_once()

    def test_rejects_an_invalid_session(self):
        client = SimpleNamespace(
            get=AsyncMock(return_value=SimpleNamespace(status_code=401))
        )
        request = self.make_request(client)

        with unittest.mock.patch.dict(
            "os.environ",
            {
                "SUPABASE_URL": "https://example.supabase.co",
                "SUPABASE_PUBLISHABLE_KEY": "public-test-key",
            },
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(require_user(request, "Bearer expired-token"))

        self.assertEqual(raised.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
