import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import config
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """
    Servicio reutilizable para envío de correos electrónicos.
    Soporta SMTP de Gmail con TLS.
    """

    def __init__(
        self,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
        sender_email: str = None,
        sender_password: str = None,
    ):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email or config.SYSTEM_OWNER_EMAIL
        self.sender_password = sender_password or config.EMAIL_PASS_APP_PASSWORD

        if not self.sender_email or not self.sender_password:
            raise ValueError(
                "Email credentials not configured. "
                "Set SYSTEM_OWNER_EMAIL and EMAIL_PASS_APP_PASSWORD in environment."
            )

    def send_email(
        self,
        recipient_email: str,
        subject: str,
        body_text: str,
        body_html: str = None,
    ) -> bool:
        """
        Envía un correo electrónico.

        Args:
            recipient_email: Email del destinatario
            subject: Asunto del correo
            body_text: Cuerpo del mensaje en texto plano
            body_html: Cuerpo del mensaje en HTML (opcional)

        Returns:
            True si se envió correctamente, False en caso de error
        """
        try:
            # Crear mensaje multipart
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient_email

            # Agregar versión de texto
            part_text = MIMEText(body_text, "plain")
            message.attach(part_text)

            # Agregar versión HTML si se proporciona
            if body_html:
                part_html = MIMEText(body_html, "html")
                message.attach(part_html)

            # Conectar a servidor SMTP y enviar
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, recipient_email, message.as_string())

            logger.info(f"Email sent successfully to {recipient_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
            return False


def get_email_service() -> EmailService:
    """
    Factory para obtener instancia del servicio de email.
    """
    return EmailService()


def send_verification_code(recipient_email: str, verification_code: str, user_name: str = None) -> bool:
    """
    Envía un correo con código de verificación para registro.

    Args:
        recipient_email: Email del destinatario
        verification_code: Código de verificación a enviar
        user_name: Nombre del usuario (opcional)

    Returns:
        True si se envió correctamente
    """
    email_service = get_email_service()

    subject = "Código de verificación de registro"

    body_text = f"""Hola{f' {user_name}' if user_name else ''},

Tu código de verificación para crear tu cuenta es:

{verification_code}

Este código estará disponible por un tiempo limitado. Si no solicitaste este registro, puedes ignorar este mensaje.

Saludos."""

    body_html = f"""<html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
            <h2 style="color: #333;">Código de verificación</h2>
            <p>Hola{f' <strong>{user_name}</strong>' if user_name else ''},</p>
            <p>Tu código de verificación para crear tu cuenta es:</p>
            <div style="background-color: #f0f0f0; padding: 15px; text-align: center; border-radius: 5px; margin: 20px 0;">
                <code style="font-size: 24px; font-weight: bold; letter-spacing: 2px; color: #FFA500;">{verification_code}</code>
            </div>
            <p><strong>Importante:</strong> Este código estará disponible por un tiempo limitado. Si no solicitaste este registro, puedes ignorar este mensaje.</p>
            <p style="color: #666; font-size: 12px; margin-top: 30px;">Este es un mensaje automático, por favor no responder a este correo.</p>
        </div>
    </body>
</html>"""

    return email_service.send_email(recipient_email, subject, body_text, body_html)
