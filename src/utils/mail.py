import logging
from typing import List, Optional
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from src.core.config import settings

logger = logging.getLogger(__name__)


def get_mail_config() -> ConnectionConfig:
    """Configures FastMail connection parameters from application settings."""
    return ConnectionConfig(
        MAIL_USERNAME=settings.MAIL_USERNAME or "noreply@splitzy.com",
        MAIL_PASSWORD=settings.MAIL_PASSWORD or "placeholder",
        MAIL_FROM=settings.MAIL_FROM or "noreply@splitzy.com",
        MAIL_PORT=settings.MAIL_PORT,
        MAIL_SERVER=settings.MAIL_SERVER,
        MAIL_STARTTLS=settings.MAIL_STARTTLS,
        MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
        USE_CREDENTIALS=bool(settings.MAIL_USERNAME and settings.MAIL_PASSWORD),
        VALIDATE_CERTS=True,
        MAIL_FROM_NAME=settings.MAIL_FROM_NAME or "The Splitzy Team",
        SUPPRESS_SEND=settings.SUPPRESS_SEND or (1 if not (settings.MAIL_USERNAME and settings.MAIL_PASSWORD) else 0),
    )


async def send_welcome_email(
    email: str,
    full_name: Optional[str] = None,
    username: Optional[str] = None,
) -> bool:
    """
    Sends a branded welcome email to newly registered users via FastMail.
    Guaranteed not to raise an unhandled exception so registration always succeeds.
    """
    display_name = full_name or username or "Friend"
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Welcome to Splitzy</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      background-color: #f8fafc;
      color: #1e293b;
      margin: 0;
      padding: 24px;
    }}
    .email-wrapper {{
      max-width: 600px;
      margin: 0 auto;
      background-color: #ffffff;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01);
      border: 1px solid #e2e8f0;
    }}
    .header {{
      background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #d946ef 100%);
      padding: 36px 28px;
      text-align: center;
      color: #ffffff;
    }}
    .header h1 {{
      margin: 0;
      font-size: 28px;
      font-weight: 800;
      letter-spacing: -0.5px;
    }}
    .header p {{
      margin: 8px 0 0 0;
      font-size: 15px;
      opacity: 0.92;
    }}
    .content {{
      padding: 32px 28px;
      font-size: 15px;
      line-height: 1.65;
      color: #334155;
    }}
    .greeting {{
      font-size: 18px;
      font-weight: 600;
      color: #0f172a;
      margin-bottom: 12px;
    }}
    .feature-card {{
      background-color: #f8fafc;
      border-left: 4px solid #6366f1;
      border-radius: 8px;
      padding: 16px 20px;
      margin: 20px 0;
    }}
    .feature-item {{
      margin: 10px 0;
      display: flex;
      align-items: flex-start;
    }}
    .feature-icon {{
      font-size: 18px;
      margin-right: 12px;
      line-height: 1.4;
    }}
    .footer {{
      background-color: #f1f5f9;
      padding: 24px;
      text-align: center;
      font-size: 13px;
      color: #64748b;
      border-top: 1px solid #e2e8f0;
    }}
    .signature {{
      margin-top: 28px;
      border-top: 1px solid #f1f5f9;
      padding-top: 16px;
    }}
  </style>
</head>
<body>
  <div class="email-wrapper">
    <div class="header">
      <h1>Welcome to Splitzy! 🎉</h1>
      <p>Smart Expense-Splitting & Financial Intelligence</p>
    </div>
    <div class="content">
      <div class="greeting">Hi {display_name},</div>
      <p>
        Thank you for joining <strong>Splitzy</strong>! Your account has been successfully created.
      </p>
      
      <p>
        With Splitzy, managing personal finances and sharing expenses with roommates, friends, or travel groups has never been easier:
      </p>

      <div class="feature-card">
        <div class="feature-item">
          <span class="feature-icon">👥</span>
          <div><strong>Shared Expense Rooms:</strong> Split group bills seamlessly (Equal, Exact, Percentage, Shares) and track who owes whom.</div>
        </div>
        <div class="feature-item">
          <span class="feature-icon">📄</span>
          <div><strong>Smart Statement Intelligence:</strong> Upload bank statements (PDF or Images) to automatically extract transactions, categories, and top merchants.</div>
        </div>
        <div class="feature-item">
          <span class="feature-icon">📊</span>
          <div><strong>Cash Flow & Spending Trends:</strong> Get instant visualization of monthly outflows, peak spending days, and budget limits.</div>
        </div>
      </div>

      <p>
        We're excited to have you with us on the journey toward effortless financial clarity.
      </p>

      <div class="signature">
        Warm regards,<br>
        <strong>The Splitzy Team</strong>
      </div>
    </div>
    <div class="footer">
      © Splitzy Platform • Built with privacy, simplicity, and speed in mind.
    </div>
  </div>
</body>
</html>
"""

    try:
        conf = get_mail_config()
        message = MessageSchema(
            subject="Welcome to Splitzy! 🎉",
            recipients=[email],
            body=html_content,
            subtype=MessageType.html,
        )

        fm = FastMail(conf)
        await fm.send_message(message)
        logger.info(f"Welcome email successfully sent to {email}")
        return True
    except Exception as e:
        # Log error without interrupting the registration flow
        logger.warning(f"Could not send welcome email to {email}: {str(e)}")
        return False


async def send_otp_email(
    email: str,
    otp: str,
    full_name: Optional[str] = None,
) -> bool:
    """
    Sends a 6-digit password reset OTP email to the user via FastMail.
    Guaranteed not to raise an unhandled exception.
    """
    display_name = full_name or "there"

    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Password Reset OTP</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      background-color: #f8fafc;
      color: #1e293b;
      margin: 0;
      padding: 24px;
    }}
    .email-wrapper {{
      max-width: 560px;
      margin: 0 auto;
      background-color: #ffffff;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
      border: 1px solid #e2e8f0;
    }}
    .header {{
      background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
      padding: 32px 24px;
      text-align: center;
      color: #ffffff;
    }}
    .header h1 {{
      margin: 0;
      font-size: 24px;
      font-weight: 700;
    }}
    .content {{
      padding: 32px 28px;
      font-size: 15px;
      line-height: 1.6;
      color: #334155;
    }}
    .otp-box {{
      font-size: 36px;
      font-weight: 800;
      letter-spacing: 8px;
      color: #4f46e5;
      background-color: #f1f5f9;
      border: 2px dashed #c7d2fe;
      padding: 20px 24px;
      border-radius: 12px;
      text-align: center;
      margin: 28px 0;
      font-family: 'Courier New', Courier, monospace;
    }}
    .expiry-note {{
      font-size: 13px;
      color: #64748b;
      background-color: #fef3c7;
      border-left: 4px solid #f59e0b;
      padding: 10px 14px;
      border-radius: 6px;
      margin: 20px 0;
    }}
    .footer {{
      background-color: #f8fafc;
      padding: 20px;
      text-align: center;
      font-size: 12px;
      color: #94a3b8;
      border-top: 1px solid #e2e8f0;
    }}
  </style>
</head>
<body>
  <div class="email-wrapper">
    <div class="header">
      <h1>Splitzy Password Reset</h1>
    </div>
    <div class="content">
      <p>Hi <strong>{display_name}</strong>,</p>
      <p>We received a request to reset the password for your Splitzy account. Use the following 6-digit verification code to complete the process:</p>
      
      <div class="otp-box">{otp}</div>
      
      <div class="expiry-note">
        ⏰ <strong>Note:</strong> This verification code is valid for <strong>10 minutes</strong>. Do not share this code with anyone.
      </div>

      <p>If you did not request a password reset, you can safely ignore this email. Your current password will remain unchanged.</p>

      <p style="margin-top: 28px;">
        Warm regards,<br>
        <strong>The Splitzy Team</strong>
      </p>
    </div>
    <div class="footer">
      © Splitzy • Secure Expense-Splitting & Financial Intelligence
    </div>
  </div>
</body>
</html>
"""

    try:
        conf = get_mail_config()
        message = MessageSchema(
            subject=f"Your Splitzy Verification Code: {otp}",
            recipients=[email],
            body=html_content,
            subtype=MessageType.html,
        )

        fm = FastMail(conf)
        await fm.send_message(message)
        logger.info(f"Password reset OTP sent to {email}")
        return True
    except Exception as e:
        logger.warning(f"Could not send OTP email to {email}: {str(e)}")
        return False
