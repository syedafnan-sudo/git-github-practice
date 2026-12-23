class NotificationService:
    def send(self):
        pass


class EmailService(NotificationService):
    def send(self):
        print("Sending email notification.")

class SMSService(NotificationService):
    def send(self):
        print("Sending SMS notification.")

class Notification:
    def __init__(self, service: NotificationService):
        self.service = service

    def send_notification(self):
        self.service.send()

email = Notification(EmailService())
sms = Notification(SMSService())

email.send_notification()
sms.send_notification()
