import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import json
import unittest
from unittest.mock import patch, MagicMock
from app import app, fetch_google_results, results_to_csv

MOCK_RESPONSE = {
    "organic_results": [
        {"title": "Python – oficiální web", "link": "https://www.python.org",
         "displayed_link": "www.python.org", "snippet": "Python je programovací jazyk."},
        {"title": "Python na Wikipedii", "link": "https://cs.wikipedia.org/wiki/Python",
         "displayed_link": "cs.wikipedia.org › wiki › Python", "snippet": "Vysokoúrovňový jazyk."},
        {"title": "Výuka Pythonu", "link": "https://naucse.python.cz",
         "displayed_link": "naucse.python.cz", "snippet": "Nauč se Python zdarma."},
    ]
}

def make_mock(data=None):
    m = MagicMock()
    m.json.return_value = data or MOCK_RESPONSE
    m.raise_for_status.return_value = None
    return m


class TestFetchGoogleResults(unittest.TestCase):

    @patch("app.requests.get")
    def test_returns_list(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertIsInstance(fetch_google_results("python"), list)

    @patch("app.requests.get")
    def test_correct_count(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(len(fetch_google_results("python")), 3)

    @patch("app.requests.get")
    def test_required_keys(self, mock_get):
        mock_get.return_value = make_mock()
        required = {"position", "title", "url", "displayed_url", "snippet"}
        for r in fetch_google_results("python"):
            self.assertTrue(required.issubset(r.keys()))

    @patch("app.requests.get")
    def test_positions_sequential(self, mock_get):
        mock_get.return_value = make_mock()
        positions = [r["position"] for r in fetch_google_results("python")]
        self.assertEqual(positions, list(range(1, len(positions) + 1)))

    @patch("app.requests.get")
    def test_position_starts_at_one(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(fetch_google_results("python")[0]["position"], 1)

    @patch("app.requests.get")
    def test_title_correct(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(fetch_google_results("python")[0]["title"], "Python – oficiální web")

    @patch("app.requests.get")
    def test_url_correct(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(fetch_google_results("python")[0]["url"], "https://www.python.org")

    @patch("app.requests.get")
    def test_snippet_is_string(self, mock_get):
        mock_get.return_value = make_mock()
        for r in fetch_google_results("python"):
            self.assertIsInstance(r["snippet"], str)

    @patch("app.requests.get")
    def test_empty_organic_results(self, mock_get):
        mock_get.return_value = make_mock({"organic_results": []})
        self.assertEqual(fetch_google_results("xyz"), [])

    @patch("app.requests.get")
    def test_missing_organic_key(self, mock_get):
        m2 = MagicMock(); m2.json.return_value = {}; m2.raise_for_status.return_value = None; mock_get.return_value = m2
        self.assertEqual(fetch_google_results("test"), [])


class TestResultsToCsv(unittest.TestCase):

    def test_empty_input(self):
        self.assertEqual(results_to_csv([]), "")

    @patch("app.requests.get")
    def test_csv_has_header(self, mock_get):
        mock_get.return_value = make_mock()
        results = fetch_google_results("python")
        first_line = results_to_csv(results).split("\n")[0]
        self.assertIn("position", first_line)
        self.assertIn("title", first_line)
        self.assertIn("url", first_line)

    @patch("app.requests.get")
    def test_csv_row_count(self, mock_get):
        mock_get.return_value = make_mock()
        results = fetch_google_results("python")
        lines = [l for l in results_to_csv(results).strip().split("\n") if l]
        self.assertEqual(len(lines), 4)  # header + 3 rows

    @patch("app.requests.get")
    def test_csv_contains_url(self, mock_get):
        mock_get.return_value = make_mock()
        results = fetch_google_results("python")
        self.assertIn("https://www.python.org", results_to_csv(results))


class TestSearchEndpoint(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_missing_query_returns_400(self):
        self.assertEqual(self.client.get("/api/search").status_code, 400)

    def test_empty_query_returns_400(self):
        self.assertEqual(self.client.get("/api/search?q=").status_code, 400)

    @patch("app.requests.get")
    def test_valid_query_returns_200(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(self.client.get("/api/search?q=python").status_code, 200)

    @patch("app.requests.get")
    def test_response_has_results_key(self, mock_get):
        mock_get.return_value = make_mock()
        data = json.loads(self.client.get("/api/search?q=python").data)
        self.assertIn("results", data)

    @patch("app.requests.get")
    def test_response_query_matches(self, mock_get):
        mock_get.return_value = make_mock()
        data = json.loads(self.client.get("/api/search?q=python").data)
        self.assertEqual(data["query"], "python")

    @patch("app.requests.get")
    def test_count_matches_results_length(self, mock_get):
        mock_get.return_value = make_mock()
        data = json.loads(self.client.get("/api/search?q=python").data)
        self.assertEqual(data["count"], len(data["results"]))

    @patch("app.requests.get")
    def test_results_is_list(self, mock_get):
        mock_get.return_value = make_mock()
        data = json.loads(self.client.get("/api/search?q=python").data)
        self.assertIsInstance(data["results"], list)

    @patch("app.requests.get")
    def test_each_result_has_position(self, mock_get):
        mock_get.return_value = make_mock()
        data = json.loads(self.client.get("/api/search?q=python").data)
        for r in data["results"]:
            self.assertIn("position", r)


class TestExportEndpoint(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_missing_query_returns_400(self):
        self.assertEqual(self.client.get("/api/export").status_code, 400)

    @patch("app.requests.get")
    def test_json_export_200(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(self.client.get("/api/export?q=python&format=json").status_code, 200)

    @patch("app.requests.get")
    def test_json_content_type(self, mock_get):
        mock_get.return_value = make_mock()
        res = self.client.get("/api/export?q=python&format=json")
        self.assertIn("application/json", res.content_type)

    @patch("app.requests.get")
    def test_csv_export_200(self, mock_get):
        mock_get.return_value = make_mock()
        self.assertEqual(self.client.get("/api/export?q=python&format=csv").status_code, 200)

    @patch("app.requests.get")
    def test_csv_content_type(self, mock_get):
        mock_get.return_value = make_mock()
        res = self.client.get("/api/export?q=python&format=csv")
        self.assertIn("text/csv", res.content_type)

    @patch("app.requests.get")
    def test_json_export_valid_json(self, mock_get):
        mock_get.return_value = make_mock()
        res = self.client.get("/api/export?q=python&format=json")
        data = json.loads(res.data)
        self.assertIn("results", data)


class TestIndexRoute(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_index_returns_200(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_index_contains_html(self):
        res = self.client.get("/")
        self.assertIn(b"html", res.data.lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
