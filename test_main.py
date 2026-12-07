
import unittest
import main


class TestAirdropHunter(unittest.TestCase):

    def test_empty_evidence_score(self):
        project = {"evidence": {}}
        score, status = main.verify_project(project)
        self.assertEqual(score, 0)

    def test_unverified_evidence(self):
        project = {"evidence": {}}
        counts = main.get_evidence_counts(project)
        self.assertEqual(counts["verified"], 0)
        self.assertEqual(counts["unverified"], 4)

    def test_repository_classification(self):
        matches, bots, status = main.classify_repository(
            "sample-airdrop",
            "Blockchain testnet rewards",
            []
        )
        self.assertTrue(matches)
        self.assertEqual(bots, [])

    def test_automation_detection(self):
        matches, bots, status = main.classify_repository(
            "sample-project",
            "Automated farming bot for points",
            []
        )
        self.assertTrue(bots)
        self.assertIn("Automation", status)

    def test_website_validation(self):
        project = {"website_url": "https://example.com"}
        result = main.check_website(project)
        self.assertIn("ownership not verified", result)

    def test_dashboard_empty(self):
        result = main.build_dashboard([])
        self.assertEqual(result["project_count"], 0)


class TestHealthEndpoint(unittest.TestCase):

    def test_health_returns_ok(self):
        import app as flask_app

        client = flask_app.app.test_client()
        response = client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()

