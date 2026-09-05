import smtplib
from email.message import EmailMessage

from app.core.config import settings


class NotificationService:

    @staticmethod
    def send_email(
        recipient: str,
        subject: str,
        message: str,
    ) -> bool:

        if not settings.SMTP_HOST:
            print("SMTP is not configured.")
            return False

        if not settings.SMTP_FROM:
            print("SMTP_FROM is not configured.")
            return False

        try:
            email = EmailMessage()

            email["From"] = settings.SMTP_FROM
            email["To"] = recipient
            email["Subject"] = subject

            email.set_content(message)

            with smtplib.SMTP(
                settings.SMTP_HOST,
                settings.SMTP_PORT or 587,
            ) as server:

                server.starttls()

                if (
                    settings.SMTP_USERNAME
                    and settings.SMTP_PASSWORD
                ):
                    server.login(
                        settings.SMTP_USERNAME,
                        settings.SMTP_PASSWORD,
                    )

                server.send_message(email)

            print(
                f"Email sent successfully to {recipient}"
            )

            return True

        except Exception as error:
            print(
                f"Email notification failed: {error}"
            )

            return False

    @staticmethod
    def send_sms(
        phone_number: str,
        message: str,
    ) -> bool:

        if not settings.SMS_ENABLED:
            print(
                "SMS notifications are disabled."
            )
            return False

        if not settings.TWILIO_ACCOUNT_SID:
            print(
                "TWILIO_ACCOUNT_SID is not configured."
            )
            return False

        if not settings.TWILIO_AUTH_TOKEN:
            print(
                "TWILIO_AUTH_TOKEN is not configured."
            )
            return False

        if not settings.TWILIO_PHONE_NUMBER:
            print(
                "TWILIO_PHONE_NUMBER is not configured."
            )
            return False

        try:
            from twilio.rest import Client

            client = Client(
                settings.TWILIO_ACCOUNT_SID,
                settings.TWILIO_AUTH_TOKEN,
            )

            client.messages.create(
                body=message,
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone_number,
            )

            print(
                f"SMS sent successfully to {phone_number}"
            )

            return True

        except Exception as error:
            print(
                f"SMS notification failed: {error}"
            )

            return False

    @staticmethod
    def send_registration_notifications(
        full_name: str,
        email: str,
        phone_number: str,
    ) -> dict:

        email_message = (
            f"Hello {full_name},\n\n"
            "Your account has been successfully "
            "registered with the AI Credit Card "
            "Fraud Detection Platform.\n\n"
            f"Username: {email}\n"
            f"Registered phone: {phone_number}\n\n"
            "You can now log in to your account.\n\n"
            "Regards,\n"
            "AI Credit Card Fraud Detection Platform"
        )

        sms_message = (
            f"Hello {full_name}, your account has been "
            "successfully registered with the AI Credit "
            "Card Fraud Detection Platform. "
            "You can now log in securely."
        )

        email_sent = NotificationService.send_email(
            recipient=email,
            subject="Account Registration Successful",
            message=email_message,
        )

        sms_sent = NotificationService.send_sms(
            phone_number=phone_number,
            message=sms_message,
        )

        return {
            "email_sent": email_sent,
            "sms_sent": sms_sent,
        }