import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from src.config_manager import (
    AppConfig,
    load_config,
    get_app_name,
    is_debug_enabled,
    get_environment,
    get_version,
)


class TestConfigManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.config_path = Path(self.temp_dir.name) / "config.json"

        self.valid_data = {
            "app_name": "Test Application",
            "version": "1.0",
            "environment": "testing",
            "debug": True
        }

        self.config_path.write_text(
            json.dumps(self.valid_data),
            encoding="utf-8"
        )

        self.config = AppConfig(**self.valid_data)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_01_load_valid_config(self):
        config = load_config(self.config_path)
        self.assertEqual(config.app_name, "Test Application")

    def test_02_load_version(self):
        config = load_config(self.config_path)
        self.assertEqual(config.version, "1.0")

    def test_03_load_environment(self):
        config = load_config(self.config_path)
        self.assertEqual(config.environment, "testing")

    def test_04_load_debug_value(self):
        config = load_config(self.config_path)
        self.assertTrue(config.debug)

    def test_05_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            load_config(Path(self.temp_dir.name) / "missing.json")

    def test_06_invalid_json(self):
        self.config_path.write_text("{invalid json", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            load_config(self.config_path)

    def test_07_invalid_config_data(self):
        data = self.valid_data.copy()
        data.pop("app_name")

        with self.assertRaises(ValidationError):
            AppConfig(**data)

    def test_08_get_app_name(self):
        self.assertEqual(get_app_name(self.config), "Test Application")

    def test_09_debug_enabled(self):
        self.assertTrue(is_debug_enabled(self.config))

    def test_10_debug_disabled(self):
        config = AppConfig(**{**self.valid_data, "debug": False})
        self.assertFalse(is_debug_enabled(config))

    def test_11_get_environment(self):
        self.assertEqual(get_environment(self.config), "testing")

    def test_12_get_version(self):
        self.assertEqual(get_version(self.config), "1.0")


if __name__ == "__main__":
    unittest.main()
