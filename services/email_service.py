"""
services/email_service.py - Provider-agnostic transactional email delivery for SMSI.

Security & reliability guarantees:
- Credentials and SMTP settings stay strictly server-side (never exposed in
  templates, logs, exceptions, or JSON responses).
- Prevents SMTP header injection by rejecting CR/LF/NUL characters in header fields.
- Uses bounded network timeouts and TLS certificate validation (STARTTLS or SSL).
- Fails closed with EmailNotConfiguredError when SMTP settings are incomplete,
  and wraps transport failures into EmailDeliveryError without leaking secrets.
"""

from __future__ import annotations

import html
import logging
import re
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr, formatdate
from typing import Any, Callable

from config import Config
from db.community_schemas import EMAIL_REGEX, UNSAFE_CONTROL_CHARS_RE

_PLACEHOLDER_SECRET_PREFIXES = (
    "replace-with",
    "your-",
    "<your",
    "changeme",
    "paste-",
)

_PLACEHOLDER_HOSTS = frozenset(
    {
        "example.org",
        "example.com",
        "example.net",
        "smtp.example.org",
        "smtp.example.com",
        "mail.example.org",
    }
)


logger = logging.getLogger(__name__)

_SMTP_EXCEPTION_DIAGNOSTICS: tuple[tuple[type[BaseException], str], ...] = (
    (smtplib.SMTPAuthenticationError, "smtp_authentication"),
    (smtplib.SMTPSenderRefused, "smtp_sender_rejected"),
    (smtplib.SMTPRecipientsRefused, "smtp_recipient_rejected"),
    (smtplib.SMTPDataError, "smtp_data_rejected"),
    (smtplib.SMTPNotSupportedError, "smtp_starttls_unsupported"),
    (smtplib.SMTPException, "smtp_other"),
    (ssl.SSLError, "tls_ssl_error"),
    (TimeoutError, "network_timeout"),
    (OSError, "network_os_error"),
)


class EmailServiceError(Exception):
    """Base exception for SMSI email delivery."""


class EmailNotConfiguredError(EmailServiceError):
    """Raised when server-side email configuration is missing or incomplete."""


class EmailDeliveryError(EmailServiceError):
    """Raised when an external email transport fails or rejects a message."""


def _cfg_get(config: Any, key: str, default: Any = None) -> Any:
    if config is not None:
        if isinstance(config, dict) and key in config:
            return config[key]
        if hasattr(config, key):
            return getattr(config, key)
    return getattr(Config, key, default)


def _cfg_bool(config: Any, key: str, default: bool = False) -> bool:
    raw = _cfg_get(config, key, default)
    if isinstance(raw, bool):
        return raw
    if isinstance(raw, str):
        return raw.strip().lower() in ("1", "true", "yes", "on")
    return bool(raw)


def _cfg_int(config: Any, key: str, default: int) -> int:
    try:
        return int(_cfg_get(config, key, default))
    except (TypeError, ValueError):
        return default


def _cfg_float(config: Any, key: str, default: float) -> float:
    try:
        return float(_cfg_get(config, key, default))
    except (TypeError, ValueError):
        return default


def _is_placeholder(value: str, *, check_domain: bool = False) -> bool:
    cleaned = str(value or "").strip()
    if not cleaned:
        return True
    lowered = cleaned.lower()
    if any(lowered.startswith(prefix) for prefix in _PLACEHOLDER_SECRET_PREFIXES):
        return True
    if cleaned.startswith("<") and cleaned.endswith(">"):
        return True
    if check_domain:
        domain = lowered.rsplit("@", 1)[-1] if "@" in lowered else lowered
        if domain in _PLACEHOLDER_HOSTS or domain.endswith(
            (".example.org", ".example.com", ".example.net", ".example")
        ):
            return True
    return False


def _has_header_controls(value: str) -> bool:
    if any(ch in value for ch in ("\r", "\n", "\x00", "\u2028", "\u2029")):
        return True
    return bool(UNSAFE_CONTROL_CHARS_RE.search(value))


def _sanitize_header_value(value: str, label: str) -> str:
    text = str(value or "").strip()
    if not text or _has_header_controls(text):
        raise EmailDeliveryError(f"Invalid {label} header value.")
    return text


def _classify_smtp_exception(exc: BaseException) -> tuple[str, str, int | None]:
    """Return non-secret (category, exception_class, safe_smtp_code) for diagnostics."""
    category = "smtp_unknown"
    for exc_type, exc_category in _SMTP_EXCEPTION_DIAGNOSTICS:
        if isinstance(exc, exc_type):
            category = exc_category
            break
    raw_code = getattr(exc, "smtp_code", None)
    smtp_code = (
        raw_code
        if isinstance(raw_code, int) and not isinstance(raw_code, bool)
        else None
    )
    return category, type(exc).__name__, smtp_code


def _evaluate_email_configuration(config: Any = None) -> dict[str, Any]:
    """Compute non-secret SMTP readiness flags and transport mode once."""
    provider = str(_cfg_get(config, "EMAIL_PROVIDER", "smtp") or "smtp").strip().lower()
    host = str(_cfg_get(config, "SMTP_HOST", "") or "").strip()
    from_email = str(_cfg_get(config, "SMTP_FROM_EMAIL", "") or "").strip()
    username = str(_cfg_get(config, "SMTP_USERNAME", "") or "").strip()
    password = str(_cfg_get(config, "SMTP_PASSWORD", "") or "")
    port = max(1, min(65535, _cfg_int(config, "SMTP_PORT", 587)))
    use_ssl = _cfg_bool(config, "SMTP_USE_SSL", False)
    use_tls = _cfg_bool(config, "SMTP_USE_TLS", True)

    host_valid = (
        not _is_placeholder(host, check_domain=True)
        and not _has_header_controls(host)
        and " " not in host
    )
    from_valid = (
        bool(from_email)
        and not _is_placeholder(from_email, check_domain=True)
        and not _has_header_controls(from_email)
        and bool(re.fullmatch(EMAIL_REGEX, from_email))
    )

    auth_consistent = True
    if username or password:
        # If either credential is supplied, require both non-empty non-placeholder values.
        auth_consistent = (
            bool(username)
            and not _is_placeholder(username, check_domain=True)
            and not _has_header_controls(username)
            and bool(password)
            and not _is_placeholder(password)
        )

    configured = (
        provider == "smtp"
        and host_valid
        and from_valid
        and auth_consistent
    )
    tls_mode = "ssl" if use_ssl else ("starttls" if use_tls else "plain")
    return {
        "configured": bool(configured),
        "provider": provider or "smtp",
        "provider_smtp": provider == "smtp",
        "host_valid": bool(host_valid),
        "from_email_configured": bool(from_valid),
        "auth_consistent": bool(auth_consistent),
        "username_set": bool(username),
        "password_set": bool(password),
        "port": port,
        "tls_mode": tls_mode,
    }


def get_email_configuration_diagnostics(config: Any = None) -> dict[str, Any]:
    """Return non-secret boolean SMTP configuration diagnostics for safe logging."""
    diag = _evaluate_email_configuration(config)
    return {
        "configured": diag["configured"],
        "provider_smtp": diag["provider_smtp"],
        "host_valid": diag["host_valid"],
        "from_valid": diag["from_email_configured"],
        "auth_consistent": diag["auth_consistent"],
        "username_set": diag["username_set"],
        "password_set": diag["password_set"],
        "port": diag["port"],
        "tls_mode": diag["tls_mode"],
    }


def get_email_configuration_status(config: Any = None) -> dict[str, Any]:
    """
    Return non-secret transactional email configuration readiness.

    Returns dict with keys: configured, provider, from_email_configured, tls_mode.
    """
    diag = _evaluate_email_configuration(config)
    return {
        "configured": diag["configured"],
        "provider": diag["provider"],
        "from_email_configured": diag["from_email_configured"],
        "tls_mode": diag["tls_mode"],
    }


def _build_email_message(
    *,
    from_email: str,
    from_name: str,
    to_email: str,
    subject: str,
    text_body: str,
    html_body: str | None = None,
) -> EmailMessage:
    try:
        safe_from_email = _sanitize_header_value(from_email, "sender email")
        if not re.fullmatch(EMAIL_REGEX, safe_from_email):
            raise EmailDeliveryError("Configured sender email address is invalid.")

        safe_to_email = _sanitize_header_value(to_email, "recipient email")
        if not re.fullmatch(EMAIL_REGEX, safe_to_email):
            raise EmailDeliveryError("Recipient email address is invalid.")

        safe_from_name = str(from_name or "SMSI Community").strip() or "SMSI Community"
        if _has_header_controls(safe_from_name):
            raise EmailDeliveryError("Invalid sender display name.")

        safe_subject = _sanitize_header_value(subject, "subject")
    except EmailDeliveryError as exc:
        logger.warning(
            "Transactional email blocked by message validation "
            "(category=email_validation, exc=%s, code=none).",
            type(exc).__name__,
        )
        raise

    msg = EmailMessage()
    msg["Subject"] = safe_subject
    msg["From"] = formataddr((safe_from_name, safe_from_email))
    msg["To"] = safe_to_email
    msg["Date"] = formatdate(usegmt=True)
    msg["X-Auto-Response-Suppress"] = "OOF, AutoReply"
    msg.set_content(text_body, subtype="plain", charset="utf-8")
    if html_body:
        msg.add_alternative(html_body, subtype="html", charset="utf-8")
    return msg


def send_email(
    *,
    to_email: str,
    subject: str,
    text_body: str,
    html_body: str | None = None,
    config: Any = None,
    smtp_factory: Callable[..., Any] | None = None,
) -> None:
    """
    Send a transactional email using server-side SMTP configuration.

    Raises:
    - EmailNotConfiguredError when SMTP configuration is absent or invalid.
    - EmailDeliveryError when headers are unsafe or SMTP transport fails.
    """
    diag = get_email_configuration_diagnostics(config)
    if not diag["configured"]:
        logger.warning(
            "SMTP configuration unavailable "
            "(category=email_not_configured, provider_smtp=%s, host_valid=%s, "
            "from_valid=%s, auth_consistent=%s, username_set=%s, password_set=%s, "
            "port=%s, tls_mode=%s).",
            diag["provider_smtp"],
            diag["host_valid"],
            diag["from_valid"],
            diag["auth_consistent"],
            diag["username_set"],
            diag["password_set"],
            diag["port"],
            diag["tls_mode"],
        )
        raise EmailNotConfiguredError(
            "Transactional email service is not configured on the server."
        )

    host = str(_cfg_get(config, "SMTP_HOST", "") or "").strip()
    port = diag["port"]
    username = str(_cfg_get(config, "SMTP_USERNAME", "") or "").strip()
    password = str(_cfg_get(config, "SMTP_PASSWORD", "") or "")
    from_email = str(_cfg_get(config, "SMTP_FROM_EMAIL", "") or "").strip()
    from_name = str(_cfg_get(config, "SMTP_FROM_NAME", "SMSI Community") or "SMSI Community").strip()
    use_ssl = _cfg_bool(config, "SMTP_USE_SSL", False)
    use_tls = _cfg_bool(config, "SMTP_USE_TLS", True)
    timeout = max(2.0, min(20.0, _cfg_float(config, "SMTP_TIMEOUT_SECONDS", 10.0)))

    msg = _build_email_message(
        from_email=from_email,
        from_name=from_name,
        to_email=to_email,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
    )

    tls_context = ssl.create_default_context()
    try:
        if smtp_factory is not None:
            client = smtp_factory(host, port, timeout=timeout)
        elif use_ssl:
            client = smtplib.SMTP_SSL(host, port, timeout=timeout, context=tls_context)
        else:
            client = smtplib.SMTP(host, port, timeout=timeout)

        with client as smtp:
            smtp.ehlo()
            if not use_ssl and use_tls and hasattr(smtp, "starttls"):
                smtp.starttls(context=tls_context)
                smtp.ehlo()
            if username and password:
                smtp.login(username, password)
            smtp.send_message(msg)
    except (smtplib.SMTPException, OSError, TimeoutError) as exc:
        category, exc_class, smtp_code = _classify_smtp_exception(exc)
        logger.warning(
            "SMTP email delivery failed (category=%s, exc=%s, code=%s).",
            category,
            exc_class,
            smtp_code if smtp_code is not None else "none",
        )
        raise EmailDeliveryError(
            "Unable to deliver transactional email right now."
        ) from exc


def build_password_reset_email_content(
    *,
    reset_url: str,
    expires_minutes: int = 15,
    lang: str = "en",
) -> tuple[str, str, str]:
    """Build bilingual (en/hi) subject, text, and HTML bodies for a password reset link."""
    safe_url = str(reset_url or "").strip()
    if _has_header_controls(safe_url):
        logger.warning(
            "Password reset email blocked by URL validation "
            "(category=email_validation, exc=EmailDeliveryError, code=none)."
        )
        raise EmailDeliveryError("Unsafe characters in reset URL.")
    escaped_url = html.escape(safe_url, quote=True)
    minutes = max(1, int(expires_minutes))

    if str(lang or "").strip().lower() == "hi":
        subject = "SMSI समुदाय — अपना पासवर्ड रीसेट करें"
        text_body = (
            "नमस्ते,\n\n"
            "SMSI समुदाय खाते का पासवर्ड रीसेट करने का अनुरोध प्राप्त हुआ है।\n"
            f"यह एक-बारगी लिंक अगले {minutes} मिनट तक मान्य है:\n\n"
            f"{safe_url}\n\n"
            "यदि आपने यह अनुरोध नहीं किया है, तो कृपया इस ईमेल को अनदेखा करें—आपका पासवर्ड नहीं बदला गया है।\n\n"
            "— SMSI — ग्लोबल वेस्ट रिसर्च फाउंडेशन\n"
        )
        html_body = (
            '<!DOCTYPE html><html lang="hi"><body style="font-family:Arial,sans-serif;color:#143d27;line-height:1.6;">'
            '<div style="max-width:560px;margin:0 auto;padding:24px;border:1px solid #d5e5da;border-radius:10px;background:#ffffff;">'
            '<h2 style="margin-top:0;color:#14532d;">SMSI समुदाय पासवर्ड रीसेट</h2>'
            "<p>आपके SMSI समुदाय खाते का पासवर्ड रीसेट करने का अनुरोध प्राप्त हुआ है।</p>"
            f'<p>नया पासवर्ड सेट करने के लिए नीचे दिए गए सुरक्षित बटन का उपयोग करें (लिंक <strong>{minutes} मिनट</strong> में समाप्त हो जाएगा और केवल एक बार उपयोग किया जा सकता है):</p>'
            f'<p style="margin:24px 0;"><a href="{escaped_url}" style="display:inline-block;padding:12px 22px;background:#166534;color:#ffffff;text-decoration:none;border-radius:6px;font-weight:bold;">पासवर्ड रीसेट करें</a></p>'
            f'<p style="font-size:13px;color:#475569;word-break:break-all;">यदि बटन काम न करे, तो यह लिंक खोलें:<br>{escaped_url}</p>'
            '<p style="font-size:13px;color:#475569;">यदि आपने यह अनुरोध नहीं किया है, तो आप इस ईमेल को सुरक्षित रूप से अनदेखा कर सकते हैं। आपका वर्तमान पासवर्ड अपरिवर्तित रहेगा।</p>'
            "</div></body></html>"
        )
        return subject, text_body, html_body

    subject = "SMSI Community — Reset your password"
    text_body = (
        "Hello,\n\n"
        "A request was received to reset the password for your SMSI Community account.\n"
        f"Use the single-use link below within {minutes} minutes to choose a new password:\n\n"
        f"{safe_url}\n\n"
        "If you did not request a password reset, you can safely ignore this email—your password has not changed.\n\n"
        "— SMSI — Global Waste Research Foundation\n"
    )
    html_body = (
        '<!DOCTYPE html><html lang="en"><body style="font-family:Arial,sans-serif;color:#143d27;line-height:1.6;">'
        '<div style="max-width:560px;margin:0 auto;padding:24px;border:1px solid #d5e5da;border-radius:10px;background:#ffffff;">'
        '<h2 style="margin-top:0;color:#14532d;">SMSI Community Password Reset</h2>'
        "<p>A request was received to reset the password for your SMSI Community account.</p>"
        f'<p>Use the button below to choose a new password. This link can only be used once and expires in <strong>{minutes} minutes</strong>:</p>'
        f'<p style="margin:24px 0;"><a href="{escaped_url}" style="display:inline-block;padding:12px 22px;background:#166534;color:#ffffff;text-decoration:none;border-radius:6px;font-weight:bold;">Reset Password</a></p>'
        f'<p style="font-size:13px;color:#475569;word-break:break-all;">If the button does not work, copy and open this link:<br>{escaped_url}</p>'
        '<p style="font-size:13px;color:#475569;">If you did not request this reset, you can safely ignore this email. Your existing password has not changed.</p>'
        "</div></body></html>"
    )
    return subject, text_body, html_body


def build_oauth_guidance_email_content(
    *,
    login_url: str,
    lang: str = "en",
) -> tuple[str, str, str]:
    """Build bilingual guidance email when an OAuth-only account has no password set."""
    safe_url = str(login_url or "").strip()
    if _has_header_controls(safe_url):
        logger.warning(
            "OAuth guidance email blocked by URL validation "
            "(category=email_validation, exc=EmailDeliveryError, code=none)."
        )
        raise EmailDeliveryError("Unsafe characters in login URL.")
    escaped_url = html.escape(safe_url, quote=True)

    if str(lang or "").strip().lower() == "hi":
        subject = "SMSI समुदाय — आपके खाते के साइन-इन की जानकारी"
        text_body = (
            "नमस्ते,\n\n"
            "इस ईमेल पते के लिए पासवर्ड रीसेट का अनुरोध प्राप्त हुआ। आपका SMSI समुदाय खाता Google साइन-इन से जुड़ा है और इसमें अलग से ईमेल पासवर्ड सेट नहीं है।\n"
            f'कृपया लॉग इन पृष्ठ पर जाकर "Continue with Google" विकल्प से साइन इन करें:\n\n{safe_url}\n\n'
            "यदि आपने यह अनुरोध नहीं किया है, तो आप इस ईमेल को सुरक्षित रूप से अनदेखा कर सकते हैं।\n\n"
            "— SMSI — ग्लोबल वेस्ट रिसर्च फाउंडेशन\n"
        )
        html_body = (
            '<!DOCTYPE html><html lang="hi"><body style="font-family:Arial,sans-serif;color:#143d27;line-height:1.6;">'
            '<div style="max-width:560px;margin:0 auto;padding:24px;border:1px solid #d5e5da;border-radius:10px;background:#ffffff;">'
            '<h2 style="margin-top:0;color:#14532d;">SMSI समुदाय साइन-इन सहायता</h2>'
            "<p>इस ईमेल पते के लिए पासवर्ड रीसेट का अनुरोध प्राप्त हुआ, लेकिन यह खाता Google साइन-इन का उपयोग करता है और इसमें अलग SMSI पासवर्ड सेट नहीं है।</p>"
            '<p>कृपया लॉग इन पृष्ठ पर <strong>Google के साथ जारी रखें (Continue with Google)</strong> विकल्प का उपयोग करें:</p>'
            f'<p style="margin:24px 0;"><a href="{escaped_url}" style="display:inline-block;padding:12px 22px;background:#166534;color:#ffffff;text-decoration:none;border-radius:6px;font-weight:bold;">लॉग इन पृष्ठ पर जाएँ</a></p>'
            '<p style="font-size:13px;color:#475569;">यदि आपने यह अनुरोध नहीं किया है, तो कृपया इस ईमेल को अनदेखा करें।</p>'
            "</div></body></html>"
        )
        return subject, text_body, html_body

    subject = "SMSI Community — Sign-in guidance for your account"
    text_body = (
        "Hello,\n\n"
        "A password reset was requested for this email address. Your SMSI Community account uses Google Sign-In and does not have a separate SMSI password.\n"
        f'Return to the login screen and click "Continue with Google":\n\n{safe_url}\n\n'
        "If you did not request this, you can safely ignore this email.\n\n"
        "— SMSI — Global Waste Research Foundation\n"
    )
    html_body = (
        '<!DOCTYPE html><html lang="en"><body style="font-family:Arial,sans-serif;color:#143d27;line-height:1.6;">'
        '<div style="max-width:560px;margin:0 auto;padding:24px;border:1px solid #d5e5da;border-radius:10px;background:#ffffff;">'
        '<h2 style="margin-top:0;color:#14532d;">SMSI Community Sign-In Guidance</h2>'
        "<p>A password reset was requested for this email address. Your SMSI Community account signs in with Google and does not have a separate password.</p>"
        '<p>Please visit the login page and choose <strong>Continue with Google</strong>:</p>'
        f'<p style="margin:24px 0;"><a href="{escaped_url}" style="display:inline-block;padding:12px 22px;background:#166534;color:#ffffff;text-decoration:none;border-radius:6px;font-weight:bold;">Go to Community Login</a></p>'
        '<p style="font-size:13px;color:#475569;">If you did not make this request, you can safely ignore this email.</p>'
        "</div></body></html>"
    )
    return subject, text_body, html_body


def send_password_reset_email(
    *,
    to_email: str,
    reset_url: str,
    expires_minutes: int = 15,
    lang: str = "en",
    config: Any = None,
    smtp_factory: Callable[..., Any] | None = None,
) -> None:
    """Send localized password reset email containing a single-use reset URL."""
    subject, text_body, html_body = build_password_reset_email_content(
        reset_url=reset_url,
        expires_minutes=expires_minutes,
        lang=lang,
    )
    send_email(
        to_email=to_email,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
        config=config,
        smtp_factory=smtp_factory,
    )


def send_oauth_only_guidance_email(
    *,
    to_email: str,
    login_url: str,
    lang: str = "en",
    config: Any = None,
    smtp_factory: Callable[..., Any] | None = None,
) -> None:
    """Send localized guidance email directing Google OAuth-only users to Google sign-in."""
    subject, text_body, html_body = build_oauth_guidance_email_content(
        login_url=login_url,
        lang=lang,
    )
    send_email(
        to_email=to_email,
        subject=subject,
        text_body=text_body,
        html_body=html_body,
        config=config,
        smtp_factory=smtp_factory,
    )
