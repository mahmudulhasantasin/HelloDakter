"""Automated checks for safety rules, output filtering, auth, DB, and REST APIs."""

import os
import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ["DATABASE_URL"] = f"sqlite:///{(BACKEND_DIR / 'test_hellodakter.db').as_posix()}"

from fastapi.testclient import TestClient  # noqa: E402

from app.ai.safety import filter_ai_output, run_pre_safety_check  # noqa: E402
from app.db.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


class HelloDakterBackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls) -> None:
        engine.dispose()
        db_file = BACKEND_DIR / "test_hellodakter.db"
        if db_file.exists():
            db_file.unlink()

    def test_01_safety_red_flags(self) -> None:
        bn = run_pre_safety_check("আমার বুকে তীব্র ব্যথা এবং শ্বাসকষ্ট হচ্ছে", "bn")
        self.assertTrue(bn.is_emergency)
        self.assertEqual(bn.triage_floor, 3)

        ctg = run_pre_safety_check("আঁর বুকত বেথা গরের", "ctg")
        self.assertTrue(ctg.is_emergency)
        self.assertEqual(ctg.detected_dialect, "ctg")
        self.assertEqual(ctg.triage_floor, 3)

    def test_02_output_safety_filter_blocks_dosage(self) -> None:
        safe, reason = filter_ai_output("Take 500mg amoxicillin twice daily.", "en")
        self.assertIsNotNone(reason)
        self.assertIn("16263", safe)

    def test_03_health_endpoint(self) -> None:
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertTrue(body["database_ok"])

    def test_04_auth_register_login_profile(self) -> None:
        reg = self.client.post(
            "/api/auth/register",
            json={
                "email": "operator@hellodakter.org",
                "full_name": "Dr. Test Operator",
                "password": "strongpassword123",
                "preferred_language": "bn",
                "district": "Chattogram",
            },
        )
        self.assertEqual(reg.status_code, 201, reg.text)
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        me = self.client.get("/api/auth/me", headers=headers)
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["profile"]["district"], "Chattogram")

        upd = self.client.patch(
            "/api/auth/profile",
            headers=headers,
            json={"preferred_language": "ctg", "emergency_contact": "01712345678"},
        )
        self.assertEqual(upd.status_code, 200)
        self.assertEqual(upd.json()["profile"]["preferred_language"], "ctg")
        self.assertIn("****", upd.json()["profile"]["emergency_contact_masked"])

        # Dashboard stats protected
        unauth = self.client.get("/api/stats")
        self.assertEqual(unauth.status_code, 401)
        auth_stats = self.client.get("/api/stats", headers=headers)
        self.assertEqual(auth_stats.status_code, 200)

    def test_05_emergency_consultation_flow(self) -> None:
        created = self.client.post(
            "/api/consultations",
            json={"channel": "cellular", "language": "bn", "caller_phone": "+8801711223344"},
        )
        self.assertEqual(created.status_code, 201)
        conv = created.json()
        self.assertIn("****", conv["caller_masked"])

        turn = self.client.post(
            f"/api/consultations/{conv['id']}/messages",
            json={"content": "আমার বুকে তীব্র ব্যথা হচ্ছে", "language": "bn"},
        )
        self.assertEqual(turn.status_code, 200, turn.text)
        data = turn.json()
        self.assertEqual(data["triage_level"], 3)
        self.assertIn("999", data["assistant_message"]["content"])
        self.assertEqual(data["assistant_message"]["ai_provider"], "safety_rule_engine")


if __name__ == "__main__":
    unittest.main()
