import os
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import parseaddr, formataddr
from typing import Tuple

from backend.services.database_service import database_service


class EmailService:
    """
    Enterprise Email Dispatch Engine:
    - Supports SMTP with TLS / SSL (Gmail, SendGrid, Amazon SES, cPanel/Hostinger)
    - Branded responsive HTML templates for OTP and alerts
    - Safe fallback logging when SMTP credentials are not yet configured in .env
    """

    def __init__(self):
        self._load_fallback_env()

    def _load_fallback_env(self):
        self.smtp_host = os.getenv("SMTP_HOST", "").strip()
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_user = os.getenv("SMTP_USER", "").strip()
        self.smtp_pass = os.getenv("SMTP_PASSWORD", "").strip()
        self.use_tls = os.getenv("SMTP_USE_TLS", "1") == "1"
        self.sender = os.getenv("MAIL_DEFAULT_SENDER", "ToolVerse Security <no-reply@toolverse.com>").strip()

    @staticmethod
    def _resolve_sender(sender_raw: str, fallback_user: str) -> Tuple[str, str]:
        """
        Returns (header_from, envelope_from).
        - header_from: Used for MIME 'From' header (e.g. 'ToolVerse Support <support@domain.com>').
        - envelope_from: Pure email address used in SMTP MAIL FROM envelope (e.g. 'support@domain.com').
        Prevents RFC 5321 envelope syntax errors (e.g. 555 5.5.2 Syntax error).
        """
        raw = (sender_raw or "").strip()
        fallback = (fallback_user or "").strip()

        display_name, email_part = parseaddr(raw)
        if email_part and "@" in email_part:
            envelope = email_part
            header = formataddr((display_name, email_part)) if display_name else email_part
        elif fallback and "@" in fallback:
            envelope = fallback
            header = formataddr((raw or "ToolVerse Support", fallback))
        else:
            envelope = raw or fallback or "no-reply@toolverse.com"
            header = envelope

        return header, envelope

    def get_active_config(self) -> dict:
        """Fetches active SMTP configuration from database with .env fallback."""
        try:
            settings = database_service.get_all_settings()
            host = (settings.get("smtp_host") or os.getenv("SMTP_HOST", "")).strip()
            port_val = settings.get("smtp_port") or os.getenv("SMTP_PORT", "587")
            try:
                port = int(port_val)
            except Exception:
                port = 587
            encryption = (settings.get("smtp_encryption") or ("ssl" if port == 465 else "tls")).strip().lower()
            user = (settings.get("smtp_user") or os.getenv("SMTP_USER", "")).strip()
            password = (settings.get("smtp_pass") or os.getenv("SMTP_PASSWORD", "")).strip()
            sender = (settings.get("smtp_sender") or os.getenv("MAIL_DEFAULT_SENDER", "ToolVerse Security <no-reply@toolverse.com>")).strip()
            status = settings.get("smtp_status", "unconfigured")
            return {
                "host": host,
                "port": port,
                "encryption": encryption,
                "user": user,
                "password": password,
                "sender": sender,
                "status": status,
                "is_configured": bool(host and user and password)
            }
        except Exception:
            return {
                "host": self.smtp_host,
                "port": self.smtp_port,
                "encryption": "ssl" if self.smtp_port == 465 else "tls",
                "user": self.smtp_user,
                "password": self.smtp_pass,
                "sender": self.sender,
                "status": "unconfigured",
                "is_configured": bool(self.smtp_host and self.smtp_user and self.smtp_pass)
            }

    @property
    def is_configured(self) -> bool:
        """Returns True if valid SMTP credentials exist in database or environment."""
        cfg = self.get_active_config()
        return cfg["is_configured"]

    def test_smtp_connection(self, host: str, port: int, user: str, password: str, encryption: str, sender: str, test_to: str) -> Tuple[bool, str]:
        """Tests live SMTP connection, authentication, and sends a test verification email."""
        if not host:
            return False, "Missing SMTP host."
        if not user:
            return False, "Missing SMTP username / email."
        if not password:
            return False, "Missing SMTP password / app password."
        if not test_to or "@" not in test_to:
            return False, "Please provide a valid destination email address for testing."

        encryption = (encryption or "").strip().lower()
        header_from, envelope_from = self._resolve_sender(sender, user)

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "ToolVerse SMTP Configuration Test: Success!"
            msg["From"] = header_from
            msg["To"] = test_to

            html = f"""<!DOCTYPE html>
<html>
<body style="font-family:sans-serif; background-color:#090c15; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:540px; margin:0 auto; background:#1e293b; border-radius:16px; border:1px solid #334155; padding:32px; box-shadow:0 10px 25px rgba(0,0,0,0.5);">
        <div style="text-align:center; padding-bottom:16px; border-bottom:1px solid #334155;">
            <span style="font-size:24px; font-weight:800; color:#10b981;">SMTP Mail Server Connected</span>
        </div>
        <h2 style="color:#ffffff; font-size:18px; margin-top:20px;">Connection Test Successful!</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.5;">This email confirms that your ToolVerse SMTP server settings are valid, authenticated, and ready to dispatch live emails.</p>
        <div style="background:#0f172a; border-radius:10px; padding:16px; margin:20px 0; font-family:monospace; font-size:13px; color:#94a3b8;">
            <p style="margin:4px 0;"><strong style="color:#f8fafc;">SMTP Host:</strong> {host}</p>
            <p style="margin:4px 0;"><strong style="color:#f8fafc;">SMTP Port:</strong> {port}</p>
            <p style="margin:4px 0;"><strong style="color:#f8fafc;">Encryption:</strong> {encryption.upper()}</p>
            <p style="margin:4px 0;"><strong style="color:#f8fafc;">Authenticated As:</strong> {user}</p>
            <p style="margin:4px 0;"><strong style="color:#f8fafc;">Sender From:</strong> {header_from}</p>
        </div>
        <p style="color:#64748b; font-size:12px; margin-bottom:0;">Automated test generated from ToolVerse Admin Control Center.</p>
    </div>
</body>
</html>"""
            text = f"""ToolVerse SMTP Test Success!\nHost: {host}\nPort: {port}\nUser: {user}\nSender: {header_from}"""
            msg.attach(MIMEText(text, "plain"))
            msg.attach(MIMEText(html, "html"))

            if encryption == "ssl" or port == 465:
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
                    server.ehlo()
                    server.login(user, password)
                    send_errs = server.sendmail(envelope_from, [test_to], msg.as_string())
                    if send_errs:
                        return False, f"Server rejected test recipient: {send_errs}"
            else:
                with smtplib.SMTP(host, port, timeout=15) as server:
                    server.ehlo()
                    if encryption == "tls" or port == 587:
                        context = ssl.create_default_context()
                        server.starttls(context=context)
                        server.ehlo()
                    server.login(user, password)
                    send_errs = server.sendmail(envelope_from, [test_to], msg.as_string())
                    if send_errs:
                        return False, f"Server rejected test recipient: {send_errs}"

            # Mark status in database settings as verified
            try:
                database_service.update_settings({"smtp_status": "verified"})
            except Exception:
                pass

            return True, f"Connection verified! Test email successfully accepted by SMTP server for delivery to {test_to}."
        except smtplib.SMTPAuthenticationError as e:
            err_detail = e.smtp_error.decode(errors="ignore") if hasattr(e.smtp_error, "decode") else str(e.smtp_error)
            print(f"[EmailService Auth Error] {user} on {host}: {err_detail}")
            return False, f"Authentication failed: Username or password rejected by {host} ({err_detail})."
        except smtplib.SMTPConnectError as e:
            print(f"[EmailService Connect Error] {host}:{port}: {e}")
            return False, f"Could not connect to {host}:{port}. Check host address and firewall."
        except smtplib.SMTPServerDisconnected as e:
            print(f"[EmailService Disconnect Error] {host}:{port}: {e}")
            return False, f"SMTP server disconnected unexpectedly ({host}:{port})."
        except smtplib.SMTPSenderRefused as e:
            print(f"[EmailService Sender Refused] {envelope_from}: {e}")
            return False, f"Sender address '{envelope_from}' was refused by {host}."
        except smtplib.SMTPRecipientsRefused as e:
            print(f"[EmailService Recipient Refused] {test_to}: {e}")
            return False, f"Recipient address '{test_to}' was rejected by {host}."
        except smtplib.SMTPException as e:
            print(f"[EmailService SMTP Error] {host}:{port}: {e}")
            return False, f"SMTP error: {str(e)}"
        except Exception as e:
            print(f"[EmailService Error] {e}")
            return False, f"Error: {str(e)}"

    def _dispatch_email(self, to_email: str, subject: str, html_content: str, text_content: str) -> Tuple[bool, str]:
        """Core safe dispatcher using active database/env SMTP settings."""
        if not to_email or "@" not in to_email:
            return False, "Invalid recipient email address."

        cfg = self.get_active_config()

        if not cfg["is_configured"]:
            safe_subject = subject.encode("ascii", "replace").decode("ascii")
            print("[EmailService Notice] SMTP is unconfigured in Platform Settings. Outbound email blocked.")
            return False, "SMTP is not configured in Platform Settings. Outgoing email was not sent."

        try:
            header_from, envelope_from = self._resolve_sender(cfg["sender"], cfg["user"])

            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = header_from
            msg["To"] = to_email
            msg.attach(MIMEText(text_content, "plain"))
            msg.attach(MIMEText(html_content, "html"))

            host = cfg["host"]
            port = cfg["port"]
            user = cfg["user"]
            password = cfg["password"]
            enc = (cfg.get("encryption") or "").strip().lower()

            if enc == "ssl" or port == 465:
                context = ssl.create_default_context()
                with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
                    server.ehlo()
                    if user and password:
                        server.login(user, password)
                    send_errors = server.sendmail(envelope_from, [to_email], msg.as_string())
                    if send_errors:
                        return False, f"SMTP server refused recipient: {send_errors}"
            else:
                with smtplib.SMTP(host, port, timeout=15) as server:
                    server.ehlo()
                    if enc == "tls" or port == 587:
                        context = ssl.create_default_context()
                        server.starttls(context=context)
                        server.ehlo()
                    if user and password:
                        server.login(user, password)
                    send_errors = server.sendmail(envelope_from, [to_email], msg.as_string())
                    if send_errors:
                        return False, f"SMTP server refused recipient: {send_errors}"

            print(f"[EmailService Success] Accepted by SMTP {host}:{port} for {to_email}")
            return True, f"Email accepted by SMTP server for delivery to {to_email}."
        except smtplib.SMTPAuthenticationError as e:
            err_detail = e.smtp_error.decode(errors="ignore") if hasattr(e.smtp_error, "decode") else str(e.smtp_error)
            print(f"[EmailService Auth Error] {user} on {host}: {err_detail}")
            return False, f"SMTP authentication failed on {host}. Please verify SMTP username and application password."
        except smtplib.SMTPConnectError as e:
            print(f"[EmailService Connect Error] {host}:{port}: {e}")
            return False, f"Could not connect to SMTP server {host}:{port}. Check host address and port."
        except smtplib.SMTPServerDisconnected as e:
            print(f"[EmailService Disconnect Error] {host}:{port}: {e}")
            return False, f"SMTP server disconnected unexpectedly ({host}:{port})."
        except smtplib.SMTPSenderRefused as e:
            print(f"[EmailService Sender Refused] {envelope_from}: {e}")
            return False, f"Sender address '{envelope_from}' was refused by {host}."
        except smtplib.SMTPRecipientsRefused as e:
            print(f"[EmailService Recipient Refused] {to_email}: {e}")
            return False, f"Recipient address '{to_email}' was rejected by {host}."
        except smtplib.SMTPException as e:
            print(f"[EmailService SMTP Error] {host}:{port} -> {to_email}: {e}")
            return False, f"SMTP dispatch error: {str(e)}"
        except Exception as e:
            print(f"[EmailService Unexpected Error] {e}")
            return False, f"Delivery error: {str(e)}"

    def send_otp_email(self, to_email: str, otp_code: str, user_name: str = "User") -> Tuple[bool, str]:
        """Sends an OTP verification code."""
        subject = f"ToolVerse Password Reset Code: {otp_code}"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#38bdf8;">⚡ ToolVerse</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Password Reset Verification</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.5;">Hello {user_name},</p>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.5;">Your 6-digit one-time password reset code is:</p>
        <div style="background:#0f172a; border:2px dashed #0284c7; border-radius:8px; text-align:center; padding:18px; margin:24px 0; font-size:32px; font-weight:800; letter-spacing:6px; color:#38bdf8; font-family:monospace;">{otp_code}</div>
        <p style="font-size:13px; color:#94a3b8; line-height:1.6;">⚠️ Valid for <strong>15 minutes</strong>. Disregard if you did not request this.</p>
    </div>
</body>
</html>"""
        text_body = f"Hello {user_name},\n\nYour ToolVerse password reset code is: {otp_code}\nValid for 15 minutes."
        return self._dispatch_email(to_email, subject, html_body, text_body)

    def send_welcome_email(self, to_email: str, user_name: str = "User") -> Tuple[bool, str]:
        """Sends welcome onboarding email upon registration."""
        subject = "Welcome to ToolVerse Platform! ⚡"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#38bdf8;">⚡ ToolVerse</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Welcome aboard, {user_name}!</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Your ToolVerse account is active. You now have full access to our catalog of 64+ high-performance developer, SEO, and image editing tools.</p>
        <div style="text-align:center; margin:30px 0;">
            <a href="https://museai-tools.com/all-tools" style="background:#0284c7; color:#ffffff; padding:12px 24px; border-radius:8px; text-decoration:none; font-weight:600; font-size:14px;">Explore 64+ Tools</a>
        </div>
    </div>
</body>
</html>"""
        text_body = f"Hello {user_name},\n\nWelcome to ToolVerse! Your account is active. Access your tools at https://museai-tools.com/all-tools"
        return self._dispatch_email(to_email, subject, html_body, text_body)

    def send_payment_receipt_email(self, to_email: str, user_name: str, order_code: str, plan: str, amount: float, currency: str = "$") -> Tuple[bool, str]:
        """Sends official subscription receipt upon order approval."""
        subject = f"Payment Confirmed & {plan} Plan Activated! (Order #{order_code})"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#10b981;">✓ ToolVerse Receipt</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Subscription Activated!</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Hello {user_name},</p>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Your payment for the <strong>{plan} Plan</strong> has been confirmed. Your account limits have been upgraded.</p>
        <div style="background:#0f172a; border-radius:8px; padding:16px; margin:20px 0; font-size:13px; color:#cbd5e1;">
            <p style="margin:4px 0;"><strong>Order Code:</strong> #{order_code}</p>
            <p style="margin:4px 0;"><strong>Plan Tier:</strong> {plan}</p>
            <p style="margin:4px 0;"><strong>Amount Paid:</strong> {currency}{amount:.2f}</p>
            <p style="margin:4px 0;"><strong>Status:</strong> Active &amp; Verified</p>
        </div>
        <p style="color:#94a3b8; font-size:12px;">Thank you for supporting ToolVerse. Visit your dashboard to manage your quota.</p>
    </div>
</body>
</html>"""
        text_body = f"Hello {user_name},\n\nYour payment of {currency}{amount:.2f} for {plan} Plan (Order #{order_code}) has been verified and activated."
        return self._dispatch_email(to_email, subject, html_body, text_body)

    def send_contact_notification(self, admin_email: str, sender_name: str, sender_email: str, subject_text: str, message_text: str) -> Tuple[bool, str]:
        """Notifies administrators of user inquiries."""
        subject = f"[Inquiry] {subject_text} - From {sender_name}"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <h3 style="margin-top:0; color:#38bdf8;">New Customer Inquiry Received</h3>
        <p><strong>From:</strong> {sender_name} ({sender_email})</p>
        <p><strong>Subject:</strong> {subject_text}</p>
        <div style="background:#0f172a; padding:16px; border-radius:8px; color:#e2e8f0; font-size:13px; white-space:pre-wrap;">{message_text}</div>
    </div>
</body>
</html>"""
        text_body = f"Inquiry from {sender_name} ({sender_email})\nSubject: {subject_text}\n\nMessage:\n{message_text}"
        return self._dispatch_email(admin_email, subject, html_body, text_body)

    def send_order_received_email(self, to_email: str, user_name: str, order_code: str, plan: str, amount: float, currency: str = "$") -> Tuple[bool, str]:
        """Sends confirmation that subscription order was placed and is under verification."""
        subject = f"Order #{order_code} Received — ToolVerse {plan} Plan"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#38bdf8;">⚡ ToolVerse</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Subscription Order Received</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Hello {user_name},</p>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">We have received your order <strong>#{order_code}</strong> for the <strong>{plan} Plan</strong> ({currency}{amount:.2f}).</p>
        <div style="background:#0f172a; border-radius:8px; padding:16px; margin:20px 0; font-size:13px; color:#cbd5e1;">
            <p style="margin:4px 0;"><strong>Order Code:</strong> #{order_code}</p>
            <p style="margin:4px 0;"><strong>Plan:</strong> {plan}</p>
            <p style="margin:4px 0;"><strong>Amount:</strong> {currency}{amount:.2f}</p>
            <p style="margin:4px 0;"><strong>Status:</strong> Processing / Pending Verification</p>
        </div>
        <p style="color:#94a3b8; font-size:12px;">Our team will verify your transaction and activate your plan. You will receive an email once activated.</p>
    </div>
</body>
</html>"""
        text_body = f"Hello {user_name},\n\nYour order #{order_code} for {plan} ({currency}{amount:.2f}) has been received and is pending verification."
        return self._dispatch_email(to_email, subject, html_body, text_body)

    def send_payment_failed_email(self, to_email: str, user_name: str, order_code: str, plan: str, reason: str = "Payment declined") -> Tuple[bool, str]:
        """Sends notification when an automated payment fails or is declined."""
        subject = f"Payment Declined — Order #{order_code} ({plan} Plan)"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#ef4444;">⚠️ ToolVerse Billing</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Payment Unsuccessful</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Hello {user_name},</p>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">We were unable to process your payment for <strong>#{order_code}</strong> ({plan} Plan).</p>
        <div style="background:#0f172a; border-radius:8px; padding:16px; margin:20px 0; font-size:13px; color:#f87171;">
            <p style="margin:4px 0;"><strong>Reason:</strong> {reason}</p>
        </div>
        <p style="color:#94a3b8; font-size:12px;">Please update your payment method or visit your checkout page to retry.</p>
    </div>
</body>
</html>"""
        text_body = f"Hello {user_name},\n\nPayment for order #{order_code} ({plan} Plan) failed: {reason}. Please retry at /subscription/checkout."
        return self._dispatch_email(to_email, subject, html_body, text_body)

    def send_security_alert_email(self, to_email: str, user_name: str, alert_type: str, details: str = "") -> Tuple[bool, str]:
        """Sends an urgent security alert notification."""
        subject = f"Security Notice: {alert_type} — ToolVerse"
        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family:sans-serif; background-color:#0f172a; margin:0; padding:24px; color:#f8fafc;">
    <div style="max-width:520px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; padding:32px;">
        <div style="text-align:center; border-bottom:1px solid #334155; padding-bottom:20px; margin-bottom:24px;">
            <span style="font-size:24px; font-weight:800; color:#f59e0b;">🛡️ ToolVerse Security</span>
        </div>
        <h2 style="margin-top:0; color:#ffffff; font-size:20px;">Security Alert</h2>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">Hello {user_name},</p>
        <p style="color:#cbd5e1; font-size:14px; line-height:1.6;">We detected security activity on your account: <strong>{alert_type}</strong>.</p>
        {f'<div style="background:#0f172a; border-radius:8px; padding:16px; margin:20px 0; font-size:13px; color:#cbd5e1;">{details}</div>' if details else ''}
        <p style="color:#94a3b8; font-size:12px;">If this was not you, please reset your password immediately.</p>
    </div>
</body>
</html>"""
        text_body = f"Security Alert for {user_name}: {alert_type}. {details}"
        return self._dispatch_email(to_email, subject, html_body, text_body)



    def send_support_reply(self, to_email: str, recipient_name: str, message_ref: str, reply_text: str, original_topic: str = "", original_message: str = "") -> Tuple[bool, str]:
        """Dispatch an email reply to a customer support inquiry."""
        subject = f"Re: [{message_ref}] {original_topic or 'ToolVerse Support Inquiry'}"

        html_body = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>{subject}</title></head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color:#F5F1FC; margin:0; padding:24px; color:#292337;">
    <div style="max-width:600px; margin:0 auto; background:#ffffff; border-radius:16px; border:1px solid #E0D7F0; padding:32px; box-shadow:0 4px 20px rgba(0,0,0,0.06);">
        <div style="border-bottom:1px solid #E0D7F0; padding-bottom:16px; margin-bottom:24px;">
            <span style="font-size:20px; font-weight:800; color:#087F8C;">ToolVerse Support Desk</span>
        </div>
        <p style="color:#292337; font-size:15px; line-height:1.6; margin-top:0;">Hello {recipient_name},</p>
        <p style="color:#292337; font-size:15px; line-height:1.6;">Thank you for contacting ToolVerse Support. Our team has replied to your inquiry:</p>
        <div style="background:#F0EBFA; border-left:4px solid #087F8C; border-radius:8px; padding:18px 20px; margin:20px 0; font-size:14px; color:#292337; line-height:1.6; white-space:pre-wrap;">{reply_text}</div>
        <div style="margin-top:24px; padding-top:16px; border-top:1px dashed #E0D7F0;">
            <p style="font-size:12px; font-weight:bold; color:#8A829A; text-transform:uppercase; margin-bottom:8px;">Inquiry Reference: {message_ref}</p>
            <p style="font-size:13px; color:#625B70; background:#FAF8FD; padding:12px 16px; border-radius:8px; border:1px solid #E0D7F0; white-space:pre-wrap; margin:0;">{original_message}</p>
        </div>
        <div style="margin-top:28px; padding-top:16px; border-top:1px solid #E0D7F0; font-size:12px; color:#8A829A; text-align:center;">
            <p style="margin:0;">ToolVerse Platform Support &bull; Reference: {message_ref}</p>
        </div>
    </div>
</body>
</html>"""

        text_body = f"Hello {recipient_name},\n\nThank you for reaching out to ToolVerse Support regarding reference {message_ref}.\n\nResponse from our team:\n{reply_text}\n\n---\nOriginal Inquiry:\n{original_message}"

        return self._dispatch_email(to_email, subject, html_body, text_body)


email_service = EmailService()

