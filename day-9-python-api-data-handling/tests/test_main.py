import unittest
from src.main import transform_users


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


if __name__ == "__main__":
    unittest.main()