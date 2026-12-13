import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class TestAirdropHunter(unittest.TestCase):
    def test_empty_evidence_score(self):
        score, status = main.verify_project({"evidence": {}})
        self.assertEqual(score, 0)
        self.assertIn("No manually verified", status)

    def test_unverified_evidence(self):
        counts = main.get_evidence_counts({"evidence": {}})
        self.assertEqual(counts["verified"], 0)
        self.assertEqual(counts["unverified"], 4)

    def test_verified_requires_source_and_timestamp(self):
        project = {"evidence": {
            "official_website": {"status": "Verified", "source_url": "https://example.com"}
        }}
        self.assertEqual(main.get_evidence_counts(project)["verified"], 0)

    def test_valid_verified_record(self):
        project = {"evidence": {
            "official_website": {
                "status": "Verified", "source_url": "https://example.com",
                "checked_at": "2026-12-08T00:00:00+00:00",
            }
        }}
        self.assertEqual(main.get_evidence_counts(project)["verified"], 1)

    def test_repository_classification(self):
        matches, bots, status = main.classify_repository(
            "sample-airdrop", "Blockchain testnet rewards", []
        )
        self.assertTrue(matches)
        self.assertEqual(bots, [])
        self.assertIn("Potential", status)

    def test_automation_detection(self):
        matches, bots, status = main.classify_repository(
            "sample-project", "Automated farming bot for points", []
        )
        self.assertTrue(bots)
        self.assertIn("Automation", status)

    def test_website_validation(self):
        result = main.check_website({"website_url": "https://example.com"})
        self.assertIn("ownership not verified", result)

    def test_website_rejects_http(self):
        self.assertEqual(
            main.check_website({"website_url": "http://example.com"}),
            "URL format invalid",
        )

    def test_dashboard_empty(self):
        result = main.build_dashboard([])
        self.assertEqual(result["project_count"], 0)
        self.assertEqual(result["verified_evidence"], 0)
        self.assertIn("Automation", result["category_counts"])

    def test_ranking_does_not_use_stars(self):
        low_stars_verified = {
            "name": "Verified", "stars": 1,
            "evidence": {"official_website": {
                "status": "Verified", "source_url": "https://example.com",
                "checked_at": "now",
            }},
        }
        high_stars_empty = {"name": "Popular", "stars": 999999, "evidence": {}}
        result = main.rank_projects([high_stars_empty, low_stars_verified])
        self.assertEqual(result[0]["name"], "Verified")

    def test_save_report(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "report.json"
            self.assertTrue(main.save_report([{"name": "Demo"}], str(target)))
            report = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(report["projects"][0]["name"], "Demo")


class TestFlaskApp(unittest.TestCase):
    def test_health_endpoint(self):
        import app as flask_app
        client = flask_app.app.test_client()
        response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    @patch("app.dashboard_data")
    def test_dashboard_route(self, dashboard_data):
        import app as flask_app
        dashboard_data.return_value = {
            "projects": [], "project_count": 0,
            "category_counts": {name: 0 for name in main.CATEGORIES},
            "verified_evidence": 0, "missing_evidence": 0,
            "unverified_evidence": 0, "projects_with_unverified": 0,
            "gno_project_count": None, "gno_network_status": "Not Connected",
            "gno_network": "Unavailable", "gno_status": "RPC Not Connected",
            "activity": [], "discovery_source": "Test",
        }
        client = flask_app.app.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/dapp").status_code, 200)


if __name__ == "__main__":
    unittest.main()
