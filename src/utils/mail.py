import logging
from typing import Optional
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

logger = logging.getLogger(__name__)

conf = ConnectionConfig(
MAIL_USERNAME='mukherjee.akash95@gmail.com',
MAIL_PASSWORD='njan aqej xsjn zdwf',
MAIL_FROM='mukherjee.akash95@gmail.com',
MAIL_PORT=587,
MAIL_SERVER='smtp.gmail.com',
MAIL_FROM_NAME='Splizy',
MAIL_STARTTLS=True,
MAIL_SSL_TLS=False,
USE_CREDENTIALS=True,
VALIDATE_CERTS=True
)


async def _send_html_email(email: str, subject: str, html: str, label: str) -> dict:
    """Send an HTML email using the configured FastMail instance."""
    message = MessageSchema(
        subject=subject,
        recipients=[email],
        body=html,
        subtype=MessageType.html,
    )

    try:
        fm = FastMail(conf)
        await fm.send_message(message)
        logger.info("%s sent to %s", label, email)
        return {"message": "Mail has been sent successfully"}
    except Exception as exc:
        logger.warning("Failed to send %s to %s: %s", label, email, exc)
        return {"message": f"Failed to send mail: {exc}"}


async def send_welcome_email(
    email: str,
    full_name: Optional[str] = None,
    username: Optional[str] = None,
) -> dict:
    """Send a welcome email to a newly registered Splitzy user."""
    display_name = full_name or username or "there"
    html = f"""
    <p>Hi <strong>{display_name}</strong>,</p>
    <p>Thanks for registering with <strong>Splitzy</strong>! Your account is ready to use.</p>
    <p>You can now create shared expense rooms, split bills, and track your spending effortlessly.</p>
    <p>Warm regards,<br><strong>The Splitzy Team</strong></p>
    """
    return await _send_html_email(email, "Welcome to Splitzy! 🎉", html, "welcome email")


async def send_otp_email(
    email: str,
    otp: str,
    full_name: Optional[str] = None,
) -> dict:
    """Send a 6-digit password reset OTP to the user's email."""
    display_name = full_name or "there"
    html = f"""
    <p>Hi <strong>{display_name}</strong>,</p>
    <p>We received a request to reset your Splitzy password. Use the 6-digit OTP below:</p>
    <h2 style="letter-spacing: 6px; color: #4f46e5;">{otp}</h2>
    <p>This code is valid for 10 minutes. If you did not request this, you can safely ignore this email.</p>
    <p>Warm regards,<br><strong>The Splitzy Team</strong></p>
    """
    return await _send_html_email(
        email,
        f"Your Splitzy Verification Code: {otp}",
        html,
        "OTP email",
    )
