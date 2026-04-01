from django.core.mail.backends.console import EmailBackend

class UTF8ConsoleEmailBackend(EmailBackend):
    def write_message(self, message):
        print(f"\n[DEBUG] Processing email to: {message.to}")
        self.stream.write("\n" + "="*80 + "\n")
        self.stream.write("📩 NEW EMAIL FROM PIZZAHUB\n")
        self.stream.write(f"To: {', '.join(message.to)}\n")
        self.stream.write(f"Subject: {message.subject}\n")
        self.stream.write("-" * 80 + "\n")
        self.stream.write(message.body)
        self.stream.write("\n" + "="*80 + "\n")
        self.stream.flush()
