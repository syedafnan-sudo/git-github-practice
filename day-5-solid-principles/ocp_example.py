class CashPayment:
    def pay(self):
        print("Payment made using cash.")

class UPIPayment:
    def pay(self):
        print("Payment made using UPI.")

class CardPayment:
    def pay(self):
        print("Payment made using Credit Card.")

class WalletPayment:
    def pay(self):
        print("Payment made using Wallet.")

def process_payment(payment):
    payment.pay()


process_payment(CashPayment())
process_payment(UPIPayment())
process_payment(CardPayment())
process_payment(WalletPayment())






                                

        