class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

class SalaryCalculator:
    def calculate_salary(self, employee):
        return employee.salary

class EmployeeRepository:
    def save_to_database(self, employee):
        print("Saving employee data to the database...")


class ReportGenerator:
    def generate_report(self, employee):
        print("Generating employee report...")


employee = Employee("Afnan", 30000)

calculator = SalaryCalculator()
repository = EmployeeRepository()
report = ReportGenerator()

print("Employee Name:", employee.name)
print("Employee Salary:",
calculator.calculate_salary(employee))

repository.save_to_database(employee)
report.generate_report(employee)

