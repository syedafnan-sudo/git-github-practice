class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

class SalaryCalculator:
    def calculate_salary(self, employee):
        return employee.salary

class ReportGenerator:
    def generate(self, employee):
        print("Employee Report:")
        print("Name:", employee.name)
        print("Salary:", employee.salary)

class PaymentService:
    def generate(self, employee):
        print("Generating payment for", employee.name)
        print("Salary:", employee.salary)

class EmailNotification:
    def send(self, employee):
        print("Salary payment processed for", employee.name)

employee = Employee("Afnan", 30000)

calculator = SalaryCalculator()
report = ReportGenerator()
payment = PaymentService()
notification = EmailNotification()

print("Calculated Salary:",
calculator.calculate_salary(employee))

report.generate(employee)
payment.generate(employee)
notification.send(employee)




