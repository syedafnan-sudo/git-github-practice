class Printer:
    def print_document(self):
        print("Simple printer is printing.")

class Scanner:
    def scan_document(self):
        print("Simple scanner is scanning document.")

class Fax:
    def fax_document(self):
        print("Fax machine is sending fax.")

class SimplePrinter(Printer):
    pass

class MultiFunctionPrinter(Printer, Scanner, Fax):
    pass

printer = SimplePrinter()
printer.print_document()

machine = MultiFunctionPrinter()
machine.print_document()
machine.scan_document()
machine.fax_document()
