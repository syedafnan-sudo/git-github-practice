import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests
from fastapi import HTTPException

from src import api as api_module
from src import client as client_module
from src.api import export_users, get_user, get_users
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


class TestEndpoints(unittest.TestCase):

    def setUp(self):
        raw = [{"id": i} for i in range(1, 11)]
        patcher = patch.object(api_module, "fetch_users", return_value=raw)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_get_users_with_filter(self):
        result = get_users(city="Pune", search=None, limit=None)
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["users"][0]["name"], "Punith")

    def test_get_user_found(self):
        self.assertEqual(get_user(2)["name"], "Vijay")

    def test_get_user_not_found(self):
        with self.assertRaises(HTTPException) as ctx:
            get_user(999)
        self.assertEqual(ctx.exception.status_code, 404)

    def test_upstream_failure_returns_502(self):
        with patch.object(api_module, "fetch_users",
                          side_effect=requests.ConnectionError("down")):
            with self.assertRaises(HTTPException) as ctx:
                get_users(city=None, search=None, limit=None)
        self.assertEqual(ctx.exception.status_code, 502)


class TestExport(unittest.TestCase):

    def setUp(self):
        raw = [{"id": i} for i in range(1, 11)]
        patcher = patch.object(api_module, "fetch_users", return_value=raw)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_export_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "users.csv"
            with patch.object(api_module, "save_data", return_value=[target]) as save:
                target.write_text("id\n", encoding="utf-8")
                response = export_users("csv", city="Pune")
            self.assertEqual(response.filename, "users.csv")
            self.assertEqual(save.call_args.args[0][0]["name"], "Punith")

    def test_export_rejects_bad_format(self):
        with self.assertRaises(HTTPException) as ctx:
            export_users("pdf", city=None)
        self.assertEqual(ctx.exception.status_code, 400)


class TestFetchUsers(unittest.TestCase):

    def test_fetch_uses_cache(self):
        fake = MagicMock()
        fake.json.return_value = [{"id": 1}]
        with patch.object(client_module._session, "get", return_value=fake) as get:
            client_module._cache.update(data=None, fetched_at=0.0)
            client_module.fetch_users(use_cache=True)
            client_module.fetch_users(use_cache=True)
            self.assertEqual(get.call_count, 1)


if __name__ == "__main__":
    unittest.main()