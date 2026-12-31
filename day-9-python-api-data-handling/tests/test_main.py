import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests
from fastapi.testclient import TestClient

from src.main import app
from src import activity
from src import client as client_module
from src import service as service_module
from src.storage import save_data
from src.transform import filter_users, summarize_users, transform_users


class TestUserTransformation(unittest.TestCase):

    def setUp(self):
        self.users = [{"id": i} for i in range(1, 11)]

    def test_user_count(self):
        result = transform_users(self.users)
        self.assertEqual(len(result), 10)

    def test_first_user_name(self):
        result = transform_users(self.users)
        self.assertEqual(result[0]["name"], "Afnan")

    def test_last_user_name(self):
        result = transform_users(self.users)
        self.assertEqual(result[-1]["name"], "Arun")

    def test_user_email(self):
        result = transform_users(self.users)
        self.assertEqual(result[0]["email"], "afnan@example.com")

    def test_user_city(self):
        result = transform_users(self.users)
        self.assertEqual(result[0]["city"], "Bengaluru")


class TestFilterAndSummary(unittest.TestCase):

    def setUp(self):
        self.users = transform_users([{"id": i} for i in range(1, 11)])

    def test_filter_by_city_is_case_insensitive(self):
        result = filter_users(self.users, city="bengaluru")
        self.assertEqual([u["name"] for u in result], ["Afnan", "Kumar"])

    def test_filter_by_search(self):
        result = filter_users(self.users, search="RAH")
        self.assertEqual([u["name"] for u in result], ["Rahul"])

    def test_filter_limit(self):
        self.assertEqual(len(filter_users(self.users, limit=3)), 3)

    def test_filter_no_match(self):
        self.assertEqual(filter_users(self.users, city="Atlantis"), [])

    def test_summary(self):
        summary = summarize_users(self.users)
        self.assertEqual(summary["total"], 10)
        self.assertEqual(summary["by_city"]["Bengaluru"], 2)


class TestSaveData(unittest.TestCase):

    def setUp(self):
        self.users = transform_users([{"id": i} for i in range(1, 4)])

    def test_saves_selected_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            created = save_data(self.users, Path(tmp), formats=("json", "csv"))
            self.assertEqual({p.name for p in created}, {"users.json", "users.csv"})
            self.assertTrue(all(p.exists() for p in created))

    def test_rejects_unknown_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                save_data(self.users, Path(tmp), formats=("pdf",))


VIEWER = {"X-API-Key": "viewer-key"}
ANALYST = {"X-API-Key": "analyst-key"}
ADMIN = {"X-API-Key": "admin-key"}


class ApiTestCase(unittest.TestCase):
    """Runs requests through the real app with the upstream API mocked."""

    def setUp(self):
        raw = [{"id": i} for i in range(1, 11)]
        patcher = patch.object(service_module, "fetch_users", return_value=raw)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.client = TestClient(app)


class TestPublicAndAuth(ApiTestCase):

    def test_public_endpoints_need_no_key(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_missing_key_is_401(self):
        self.assertEqual(self.client.get("/viewer/users").status_code, 401)

    def test_invalid_key_is_401(self):
        r = self.client.get("/viewer/users", headers={"X-API-Key": "nope"})
        self.assertEqual(r.status_code, 401)

    def test_whoami(self):
        r = self.client.get("/whoami", headers=ANALYST)
        self.assertEqual(r.json()["role"], "analyst")
        self.assertEqual(r.json()["can_access"], ["viewer", "analyst"])


class TestDashboard(ApiTestCase):

    PAGES = {
        "/dashboard": "Sign in",
        "/dashboard/viewer": "Viewer Dashboard",
        "/dashboard/analyst": "Analyst Dashboard",
        "/dashboard/admin": "Admin Dashboard",
    }

    def test_each_role_has_its_own_public_page_without_user_data(self):
        for path, title in self.PAGES.items():
            r = self.client.get(path)
            self.assertEqual(r.status_code, 200, path)
            self.assertIn("text/html", r.headers["content-type"])
            self.assertIn(title, r.text)
            self.assertNotIn("afnan@example.com", r.text)

    def test_shared_css_and_js_are_inlined(self):
        for path in self.PAGES:
            text = self.client.get(path).text
            self.assertNotIn("COMMON_CSS", text)
            self.assertNotIn("COMMON_JS", text)
            self.assertIn("--series-1", text)
            self.assertIn("async function api(", text)

    def test_pages_are_distinct(self):
        viewer = self.client.get("/dashboard/viewer").text
        analyst = self.client.get("/dashboard/analyst").text
        admin = self.client.get("/dashboard/admin").text
        self.assertNotIn("/admin/activity", viewer + analyst)
        self.assertIn("/admin/activity", admin)
        self.assertIn('guard("viewer")', viewer)
        self.assertIn('guard("analyst")', analyst)
        self.assertIn('guard("admin")', admin)

    def test_pages_are_hidden_from_api_docs(self):
        paths = self.client.get("/openapi.json").json()["paths"]
        self.assertFalse([p for p in paths if p.startswith("/dashboard")])

    def test_docs_page_is_tidy(self):
        docs = self.client.get("/docs").text
        self.assertIn("defaultModelsExpandDepth", docs)
        self.assertIn("persistAuthorization", docs)

    def test_dashboard_data_is_still_protected(self):
        self.assertEqual(self.client.get("/analyst/users").status_code, 401)
        self.assertEqual(self.client.get("/viewer/users").status_code, 401)


class TestRoleAccess(ApiTestCase):

    def test_viewer_blocked_from_analyst_and_admin(self):
        self.assertEqual(self.client.get("/analyst/users", headers=VIEWER).status_code, 403)
        self.assertEqual(self.client.get("/admin/users", headers=VIEWER).status_code, 403)

    def test_analyst_blocked_from_admin(self):
        self.assertEqual(self.client.get("/admin/users", headers=ANALYST).status_code, 403)

    def test_admin_can_access_every_interface(self):
        for path in ("/viewer/users", "/analyst/users", "/admin/users"):
            self.assertEqual(self.client.get(path, headers=ADMIN).status_code, 200)


class TestViewer(ApiTestCase):

    def test_compact_fields_only(self):
        users = self.client.get("/viewer/users?city=Pune", headers=VIEWER).json()
        self.assertEqual(users, [{"id": 5, "name": "Punith", "city": "Pune"}])

    def test_html_table(self):
        r = self.client.get("/viewer/users/html?limit=2", headers=VIEWER)
        self.assertIn("text/html", r.headers["content-type"])
        self.assertIn("<table>", r.text)
        self.assertIn("Afnan", r.text)
        self.assertNotIn("@example.com", r.text)


class TestAnalyst(ApiTestCase):

    def test_full_records_with_filter(self):
        body = self.client.get("/analyst/users?city=Pune", headers=ANALYST).json()
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["users"][0]["email"], "punith@example.com")

    def test_summary(self):
        body = self.client.get("/analyst/users/summary", headers=ANALYST).json()
        self.assertEqual(body["total"], 10)
        self.assertEqual(body["by_city"]["Bengaluru"], 2)

    def test_user_found_and_not_found(self):
        self.assertEqual(self.client.get("/analyst/users/2", headers=ANALYST).json()["name"], "Vijay")
        self.assertEqual(self.client.get("/analyst/users/999", headers=ANALYST).status_code, 404)

    def test_export_csv_and_blocked_json(self):
        r = self.client.get("/analyst/export/csv?city=Pune", headers=ANALYST)
        self.assertEqual(r.status_code, 200)
        self.assertIn("Punith", r.text)
        self.assertEqual(self.client.get("/analyst/export/json", headers=ANALYST).status_code, 400)


class TestAdmin(ApiTestCase):

    def test_json_export(self):
        r = self.client.get("/admin/export/json", headers=ADMIN)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()), 10)

    def test_bad_format(self):
        self.assertEqual(self.client.get("/admin/export/pdf", headers=ADMIN).status_code, 400)

    def test_cache_refresh(self):
        r = self.client.post("/admin/cache/refresh", headers=ADMIN)
        self.assertEqual(r.json(), {"refreshed": True, "users_loaded": 10})

    def test_upstream_failure_returns_502(self):
        with patch.object(service_module, "fetch_users",
                          side_effect=requests.ConnectionError("down")):
            self.assertEqual(self.client.get("/admin/users", headers=ADMIN).status_code, 502)


class TestActivity(ApiTestCase):

    def setUp(self):
        super().setUp()
        activity.reset()

    def test_counts_requests_by_interface_and_denied(self):
        self.client.get("/health")
        self.client.get("/viewer/users", headers=VIEWER)
        self.client.get("/analyst/users", headers=VIEWER)      # 403 denied
        self.client.get("/admin/users")                        # 401 denied
        data = self.client.get("/admin/activity", headers=ADMIN).json()
        self.assertEqual(data["by_interface"],
                         {"Public": 1, "Viewer": 1, "Analyst": 1, "Admin": 1})
        self.assertEqual(data["total"], 4)
        self.assertEqual(data["denied"], 2)
        self.assertEqual(data["by_status"]["2xx"], 2)

    def test_activity_feed_not_counted_and_admin_only(self):
        self.assertEqual(self.client.get("/admin/activity", headers=ANALYST).status_code, 403)
        self.client.get("/admin/activity", headers=ADMIN)
        self.assertEqual(activity.snapshot()["by_interface"].get("Admin", 0), 0)


class TestFetchUsers(unittest.TestCase):

    def setUp(self):
        client_module._cache.update(data=None, fetched_at=0.0)
        self.addCleanup(client_module._cache.update, data=None, fetched_at=0.0)

    def test_fetch_uses_cache(self):
        fake = MagicMock()
        fake.json.return_value = [{"id": 1}]
        with patch.object(client_module._session, "get", return_value=fake) as get:
            client_module.fetch_users(use_cache=True)
            client_module.fetch_users(use_cache=True)
            self.assertEqual(get.call_count, 1)

    def test_serves_stale_cache_when_upstream_fails(self):
        client_module._cache.update(data=[{"id": 1}], fetched_at=-10_000.0)  # expired
        with patch.object(client_module._session, "get",
                          side_effect=requests.ConnectionError("down")):
            self.assertEqual(client_module.fetch_users(use_cache=True), [{"id": 1}])

    def test_raises_when_upstream_fails_and_nothing_cached(self):
        with patch.object(client_module._session, "get",
                          side_effect=requests.ConnectionError("down")):
            with self.assertRaises(requests.ConnectionError):
                client_module.fetch_users(use_cache=True)

    def test_uncached_call_always_raises_on_failure(self):
        client_module._cache.update(data=[{"id": 1}], fetched_at=-10_000.0)
        with patch.object(client_module._session, "get",
                          side_effect=requests.ConnectionError("down")):
            with self.assertRaises(requests.ConnectionError):
                client_module.fetch_users(use_cache=False)

    def test_concurrent_cold_requests_share_one_fetch(self):
        import threading
        import time as _time

        def slow_get(*args, **kwargs):
            _time.sleep(0.2)
            fake = MagicMock()
            fake.json.return_value = [{"id": 1}]
            return fake

        with patch.object(client_module._session, "get", side_effect=slow_get) as get:
            threads = [threading.Thread(target=client_module.fetch_users,
                                        kwargs={"use_cache": True}) for _ in range(5)]
            [t.start() for t in threads]
            [t.join() for t in threads]
            self.assertEqual(get.call_count, 1)


if __name__ == "__main__":
    unittest.main()