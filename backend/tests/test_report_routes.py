from io import BytesIO
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from app.main import app


class ReportRouteTests(unittest.TestCase):
    def test_local_accounts_upload_and_only_read_their_own_reports(self):
        image_buffer = BytesIO()
        image = Image.new("RGB", (1500, 180), "white")
        font_path = Path(r"C:\Windows\Fonts\arial.ttf")
        font = ImageFont.truetype(str(font_path), 42) if font_path.exists() else ImageFont.load_default()
        ImageDraw.Draw(image).text(
            (30, 45),
            "Hemoglobin 13.2 g/dL reference range 12.0 - 16.0",
            fill="black",
            font=font,
        )
        image.save(image_buffer, format="PNG")
        image_bytes = image_buffer.getvalue()

        with tempfile.TemporaryDirectory() as temporary:
            database_path = Path(temporary) / "healthlens.sqlite3"
            with patch.dict(
                os.environ,
                {
                    "HEALTHLENS_DB_PATH": str(database_path),
                    "HEALTHLENS_AUTH_MODE": "local",
                },
            ):
                with TestClient(app) as client:
                    alice = client.post(
                        "/api/auth/signup",
                        json={
                            "fullName": "Alice Example",
                            "email": "Alice@example.com",
                            "password": "alice-password-123",
                        },
                    )
                    self.assertEqual(alice.status_code, 201, alice.text)
                    self.assertEqual(alice.json()["user"]["fullName"], "Alice Example")
                    self.assertTrue(client.get("/api/auth/me").json()["user"]["id"])

                    denied = client.post(
                        "/api/reports/upload",
                        files={"file": ("synthetic.png", image_bytes, "image/png")},
                        data={"consent": "false"},
                    )
                    self.assertEqual(denied.status_code, 400)
                    self.assertEqual(client.get("/api/reports").json(), [])

                    uploaded = client.post(
                        "/api/reports/upload",
                        files={"file": ("synthetic.png", image_bytes, "image/png")},
                        data={"consent": "true"},
                    )
                    self.assertEqual(uploaded.status_code, 201, uploaded.text)
                    report_id = uploaded.json()["reportId"]
                    self.assertEqual(len(client.get("/api/reports").json()), 1)
                    analyzed = client.post(f"/api/reports/{report_id}/analyze")
                    self.assertEqual(analyzed.status_code, 200, analyzed.text)
                    self.assertTrue(
                        any(parameter["name"] == "Hemoglobin"
                            for parameter in analyzed.json()["parameters"])
                    )

                    logout = client.post("/api/auth/logout")
                    self.assertEqual(logout.status_code, 204)
                    self.assertEqual(client.get("/api/auth/me").status_code, 401)
                    bob = client.post(
                        "/api/auth/signup",
                        json={
                            "fullName": "Bob Example",
                            "email": "bob@example.com",
                            "password": "bob-password-123",
                        },
                    )
                    self.assertEqual(bob.status_code, 201, bob.text)
                    self.assertEqual(client.get("/api/reports").json(), [])
                    self.assertEqual(client.get(f"/api/reports/{report_id}").status_code, 404)
                    self.assertEqual(client.delete(f"/api/reports/{report_id}").status_code, 404)

                    logout = client.post("/api/auth/logout")
                    self.assertEqual(logout.status_code, 204)
                    login = client.post(
                        "/api/auth/login",
                        json={"email": "alice@example.com", "password": "alice-password-123"},
                    )
                    self.assertEqual(login.status_code, 200, login.text)
                    self.assertEqual(len(client.get("/api/reports").json()), 1)
                    self.assertEqual(client.delete(f"/api/reports/{report_id}").status_code, 204)
                    self.assertEqual(client.get("/api/reports").json(), [])


if __name__ == "__main__":
    unittest.main()
