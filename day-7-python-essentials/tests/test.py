import sys
import unittest
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.main import Employee, process_employees, employee_names


class TestPythonEssentials(unittest.TestCase):

    def test_annual_salary(self):
        employee = Employee("Afnan", 30000)
        self.assertEqual(employee.annual_salary(), 360000)

    def test_process_employees(self):
        data = {
            "employees": [
                {"name": "Afnan", "salary": 30000}
            ]
        }

        result = process_employees(data)
        self.assertEqual(result[0]["annual_salary"], 360000)

    def test_generator(self):
        employees = [
            {"name": "Afnan"},
            {"name": "Rahul"}
        ]

        result = list(employee_names(employees))
        self.assertEqual(result, ["Afnan", "Rahul"])


if __name__ == "__main__":
    unittest.main()