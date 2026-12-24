import json
import logging
import asyncio
from pathlib import Path
from functools import wraps

# 1. Logging configuration
logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# 2. Decorator
def log_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        logging.info("Executing function: %s", func.__name__)
        return func(*args, **kwargs)
    return wrapper


# 3. OOP - Employee class
class Employee:
    def __init__(self, name: str, salary: int):
        self.name = name
        self.salary = salary

    def annual_salary(self) -> int:
        return self.salary * 12


# 4. Load JSON configuration
def load_config() -> dict:
    with open("config.json", "r", encoding="utf-8") as file:
        return json.load(file)


# 5. Process employee data
@log_execution
def process_employees(data: dict) -> list:
    employees = [
        Employee(item["name"], item["salary"])
        for item in data.get("employees", [])
    ]

    return [
        {
            "name": employee.name,
            "salary": employee.salary,
            "annual_salary": employee.annual_salary()
        }
        for employee in employees
    ]


# 6. Generator
def employee_names(employees: list):
    for employee in employees:
        yield employee["name"]


# 7. Async programming
async def async_task():
    await asyncio.sleep(1)
    print("Async task completed successfully!")


# 8. Main application
async def main():
    try:
        config = load_config()
        logging.info("Configuration loaded successfully.")

        input_path = Path(config["input_file"])

        with input_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        employees = process_employees(data)

        print("\nEMPLOYEE SALARY REPORT")
        print("----------------------")

        for employee in employees:
            print(employee)

        # List comprehension
        annual_salaries = [
            employee["annual_salary"] for employee in employees
        ]

        print("\nAnnual salaries:", annual_salaries)

        # Generator
        print("\nEmployee names using generator:")
        for name in employee_names(employees):
            print(name)

        # Async / await
        await async_task()

        logging.info("Application completed successfully.")

    except (FileNotFoundError, json.JSONDecodeError, KeyError) as error:
        print(f"Error: {error}")
        logging.error("Application failed: %s", error)


if __name__ == "__main__":
    asyncio.run(main())