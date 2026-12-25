"""
routes/community.py - Flask Blueprint for SMSI Community (Phase 2).

Serves public browsing, member registration/login, guest-safe reporting,
authenticated post creation with GridFS image upload, Good/Bad feedback with
mandatory explanations, comments/replies, and admin moderation workflows.
"""

from __future__ import annotations

import logging
import os
import secrets
from urllib.parse import urlsplit

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from pymongo.errors import PyMongoError

from db.community_schemas import (
    COMMUNITY_REPORT_REASONS,
    COMMUNITY_WASTE_CATEGORIES,
    UNSAFE_CONTROL_CHARS_RE,
)
from db.connection import get_database
from i18n.loader import get_translations
from services.auth_service import (
    USER_SESSION_KEY,
    AuthValidationError,
    AuthenticationFailedError,
    AuthorizationError,
    CsrfValidationError,
    InvalidResetTokenError,
    RateLimitExceededError,
    authenticate_community_user,
    clear_pending_oauth_identity,
    complete_oauth_registration,
    consume_google_oauth_nonce,
    get_current_community_user,
    get_oauth_provider_status,
    get_or_create_csrf_token,
    get_pending_oauth_identity,
    issue_google_oauth_nonce,
    link_oauth_identity_to_member,
    login_user_session,
    logout_user_session,
    refresh_session_auth_timestamp,
    register_community_user,
    request_password_reset,
    require_community_admin,
    require_community_member,
    reset_password_with_token,
    resolve_oauth_identity,
    store_pending_oauth_identity,
    validate_csrf_token,
    validate_password_reset_token,
    verify_google_id_token,
)
from services.email_service import (
    EmailDeliveryError,
    EmailNotConfiguredError,
    format_email_configuration_warning,
    get_email_configuration_diagnostics,
    get_email_configuration_status,
)
from services.community_service import (
    CommunityConflictError,
    CommunityError,
    CommunityNotFoundError,
    CommunityPermissionError,
    CommunityValidationError,
    add_community_comment,
    create_community_post,
    get_community_post_detail,
    list_admin_moderation_queue,
    list_approved_community_posts,
    list_member_recent_submissions,
    list_post_comments,
    list_post_vote_reasons,
    moderate_community_comment,
    moderate_community_post,
    read_community_image,
    resolve_community_report,
    submit_content_report,
    submit_post_vote,
    validate_external_links,
)

community_bp = Blueprint("community", __name__, url_prefix="/community")
logger = logging.getLogger(__name__)


def _resolved_lang() -> str:
    """Resolve active UI language code cleanly for Community pages and transactional emails."""
    supported = current_app.config["SUPPORTED_LANGUAGES"]
    default_lang = current_app.config["DEFAULT_LANGUAGE"]
    q_lang = request.args.get("lang", "").strip().lower()
    s_lang = str(session.get("lang", "")).strip().lower()
    return q_lang if q_lang in supported else (s_lang if s_lang in supported else default_lang)


def _community_i18n_strings() -> dict:
    """Resolve current request's i18n dictionary cleanly without duplicating app logic."""
    supported = current_app.config["SUPPORTED_LANGUAGES"]
    default_lang = current_app.config["DEFAULT_LANGUAGE"]
    return get_translations(
        requested_lang=_resolved_lang(),
        supported_languages=supported,
        default_lang=default_lang,
    )["strings"]


def _get_client_ip() -> str:
    return (request.remote_addr or "").strip() or "unknown"


def _safe_next_url(raw_next: str | None, fallback: str) -> str:
    cleaned = (raw_next or "").strip()
    if (
        not cleaned.startswith("/")
        or cleaned.startswith("//")
        or "\\" in cleaned
        or UNSAFE_CONTROL_CHARS_RE.search(cleaned)
    ):
        return fallback
    parsed = urlsplit(cleaned)
    if parsed.scheme or parsed.netloc:
        return fallback
    return cleaned


def _verify_csrf_or_403() -> None:
    token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    try:
        validate_csrf_token(session, token)
    except CsrfValidationError:
        abort(403)


def _render_error_page(title: str, message: str, status_code: int):
    return (
        render_template(
            "404.html",
            error_title=title,
            error_message=message,
        ),
        status_code,
    )


def _group_comments_with_replies(flat_comments: list[dict]) -> list[dict]:
    """Attach 1-level replies under parent comments for clean template rendering."""
    roots: list[dict] = []
    by_id: dict[str, dict] = {}
    for item in flat_comments:
        enriched = dict(item)
        enriched["replies"] = []
        by_id[enriched["id"]] = enriched
        if not enriched.get("parent_comment_id"):
            roots.append(enriched)

    for item in flat_comments:
        parent_id = item.get("parent_comment_id")
        if parent_id and parent_id in by_id:
            by_id[parent_id]["replies"].append(by_id[item["id"]])
    return roots


@community_bp.context_processor
def inject_community_context():
    """
    Inject authenticated member/admin identity, CSRF token, and category lists
    exclusively on Community routes (no DB query runs on homepage/education routes).
    """
    viewer = None
    try:
        viewer = get_current_community_user(get_database(), session)
    except (PyMongoError, ValueError):
        viewer = None

    return {
        "community_user": viewer,
        "community_csrf_token": get_or_create_csrf_token(session),
        "community_categories": COMMUNITY_WASTE_CATEGORIES,
        "community_report_reasons": COMMUNITY_REPORT_REASONS,
        "community_ads": [],
    }


_GA4_SAFE_ALLOWED_EVENTS = frozenset(
    {"sign_up", "login", "post_create", "comment_create", "post_like"}
)
_GA4_SAFE_PARAM_KEYS = frozenset(
    {
        "method",
        "has_country",
        "page_language",
        "waste_category",
        "has_image",
        "has_external_link",
        "moderation_status",
        "is_reply",
        "vote_type",
    }
)


def _queue_ga4_event(event_name: str, params: dict | None = None) -> None:
    """Append one privacy-safe server-confirmed GA4 event to session flash queue."""
    if event_name not in _GA4_SAFE_ALLOWED_EVENTS:
        return
    clean_params: dict[str, object] = {}
    for k, v in (params or {}).items():
        if k not in _GA4_SAFE_PARAM_KEYS or v is None:
            continue
        if isinstance(v, (bool, int)):
            clean_params[k] = v
        elif isinstance(v, str):
            clean_params[k] = v[:64]
    queued = list(session.get("_ga4_events") or [])
    queued.append(
        {
            "event_id": secrets.token_hex(8),
            "name": event_name,
            "params": clean_params,
        }
    )
    session["_ga4_events"] = queued[-10:]


@community_bp.route("", methods=["GET"])
def feed():
    """Render public SMSI Community hub with approved posts, filters, and future ad rail."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    category = request.args.get("category", "").strip().lower()
    keyword = request.args.get("q", "").strip()
    sort = request.args.get("sort", "newest").strip().lower()
    if sort not in ("newest", "top", "discussed"):
        sort = "newest"
    try:
        page = max(1, int(request.args.get("page", "1") or "1"))
    except ValueError:
        page = 1

    feed_data = {"posts": [], "total": 0, "page": page, "page_size": 12}
    member_submissions = []
    viewer = None
    db_error = None
    filter_error = None

    try:
        db = get_database()
        feed_data = list_approved_community_posts(
            db,
            category=category,
            keyword=keyword,
            sort=sort,
            page=page,
            page_size=12,
        )
        if session.get(USER_SESSION_KEY):
            viewer = get_current_community_user(db, session)
            if viewer is not None:
                member_submissions = list_member_recent_submissions(
                    db, author_user=viewer, limit=5
                )
    except CommunityValidationError as exc:
        filter_error = str(exc)
        category = ""
        try:
            feed_data = list_approved_community_posts(
                get_database(), category="", keyword=keyword, sort=sort, page=1, page_size=12
            )
        except (PyMongoError, ValueError):
            db_error = c_i18n["errors"]["db_unavailable"]
    except (PyMongoError, ValueError):
        db_error = c_i18n["errors"]["db_unavailable"]

    ga4_page_event = {
        "event_id": secrets.token_hex(8),
        "name": "community_view",
        "params": {
            "feed_filter_category": category or "all",
            "feed_sort": sort,
            "has_search_query": bool(keyword),
            "posts_shown": len(feed_data.get("posts") or []),
            "page_number": int(feed_data.get("page") or page),
            "viewer_status": "member" if viewer else "guest",
            "page_language": _resolved_lang(),
        },
    }

    return render_template(
        "community.html",
        feed_data=feed_data,
        member_submissions=member_submissions,
        filters={"category": category, "q": keyword, "sort": sort},
        db_error=db_error,
        filter_error=filter_error,
        ga4_page_event=ga4_page_event,
    )


def _build_auth_template_context(
    next_url: str,
    *,
    auth_stage: str = "standard",
    reset_request_sent: bool = False,
    reset_token: str = "",
    reset_token_invalid: bool = False,
    email_configured: bool | None = None,
) -> dict:
    """Build shared non-secret OAuth status, nonce, and pending state for community_auth.html."""
    oauth_status = get_oauth_provider_status(current_app.config)
    google_nonce = (
        issue_google_oauth_nonce(session) if oauth_status["google_enabled"] else ""
    )
    pending_oauth = get_pending_oauth_identity(session)
    if email_configured is None:
        email_configured = get_email_configuration_status(current_app.config)["configured"]
    return {
        "oauth_status": oauth_status,
        "google_nonce": google_nonce,
        "pending_oauth": pending_oauth,
        "auth_stage": auth_stage,
        "next_url": next_url,
        "reset_request_sent": bool(reset_request_sent),
        "reset_token": reset_token,
        "reset_token_invalid": bool(reset_token_invalid),
        "email_configured": bool(email_configured),
    }


def _should_use_https_external_urls() -> bool:
    public_base = str(current_app.config.get("PUBLIC_BASE_URL", "") or "").strip().lower()
    if public_base.startswith("https://"):
        return True
    if str(current_app.config.get("PREFERRED_URL_SCHEME", "")).lower() == "https":
        return True
    if bool(current_app.config.get("SESSION_COOKIE_SECURE", False)):
        return True
    if os.environ.get("RENDER", "").strip().lower() == "true":
        return True
    forwarded_proto = (
        request.headers.get("X-Forwarded-Proto", "").split(",")[0].strip().lower()
    )
    if forwarded_proto == "https":
        return True
    return bool(request.is_secure)


class _UnsafeResetOriginError(AuthValidationError):
    """Raised when the request host or PUBLIC_BASE_URL cannot safely generate reset links."""


def _is_loopback_host(raw_host: str) -> bool:
    """Return True strictly for safe local loopback hosts with an optional port."""
    cleaned = (raw_host or "").strip().lower()
    if (
        not cleaned
        or any(ch in cleaned for ch in ("/", "\\", "@", " ", "?", "#"))
        or UNSAFE_CONTROL_CHARS_RE.search(cleaned)
    ):
        return False
    if cleaned.startswith("["):
        if "]" not in cleaned:
            return False
        bracketed, remainder = cleaned.split("]", 1)
        if bracketed != "[::1]":
            return False
        if not remainder:
            return True
        return remainder.startswith(":") and remainder[1:].isdigit()
    if ":" in cleaned:
        host_part, port_part = cleaned.split(":", 1)
        if not port_part.isdigit():
            return False
    else:
        host_part = cleaned
    return host_part in ("localhost", "127.0.0.1")


def _resolve_trusted_external_origin() -> str:
    """
    Resolve a verified base origin for email reset links without trusting forged Host headers.
    Prefers validated PUBLIC_BASE_URL; falls back strictly to loopback hosts locally.
    """
    configured_base = str(current_app.config.get("PUBLIC_BASE_URL", "") or "").strip().rstrip("/")
    require_https = _should_use_https_external_urls()

    if configured_base:
        if (
            "\\" in configured_base
            or " " in configured_base
            or UNSAFE_CONTROL_CHARS_RE.search(configured_base)
        ):
            raise _UnsafeResetOriginError("Configured PUBLIC_BASE_URL contains unsafe characters.")
        parsed = urlsplit(configured_base)
        scheme = parsed.scheme.lower()
        if (
            scheme not in ("http", "https")
            or not parsed.netloc
            or parsed.username
            or parsed.password
            or parsed.path
            or parsed.query
            or parsed.fragment
        ):
            raise _UnsafeResetOriginError("PUBLIC_BASE_URL must be an origin without path or credentials.")
        if require_https and scheme == "http" and not _is_loopback_host(parsed.netloc):
            scheme = "https"
        return f"{scheme}://{parsed.netloc}"

    on_render = (
        bool(current_app.config.get("RENDER", False))
        or os.environ.get("RENDER", "").strip().lower() == "true"
    )
    if on_render or not _is_loopback_host(request.host or ""):
        raise _UnsafeResetOriginError("Untrusted request host for password reset link generation.")

    scheme = "https" if require_https else (request.scheme or "http")
    return f"{scheme}://{request.host}"


def _build_external_community_url(endpoint: str, *, origin: str | None = None, **values) -> str:
    """Build external URL for transactional emails from a verified origin only."""
    trusted_origin = origin or _resolve_trusted_external_origin()
    relative = url_for(endpoint, _external=False, **values)
    return f"{trusted_origin}{relative}"


def _attach_sensitive_reset_headers(resp_or_tuple):
    resp = make_response(resp_or_tuple)
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
    resp.headers["Pragma"] = "no-cache"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


def _oauth_rate_limit_check(db, tag: str) -> None:
    """Apply privacy-safe HMAC rate limiting to OAuth verification endpoints."""
    from services.auth_service import check_and_increment_rate_limit

    max_attempts = int(current_app.config.get("COMMUNITY_LOGIN_MAX_ATTEMPTS", 5) or 5) * 3
    window_seconds = int(current_app.config.get("COMMUNITY_LOGIN_WINDOW_SECONDS", 900) or 900)
    check_and_increment_rate_limit(
        db,
        action="community_oauth",
        raw_identifier=f"{tag}:{_get_client_ip()}",
        max_attempts=max_attempts,
        window_seconds=window_seconds,
        secret_key=current_app.config.get("SECRET_KEY"),
    )


@community_bp.route("/auth/register", methods=["GET", "POST"])
def register():
    """Register a standard Community member (private email, public username)."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.values.get("next"), fallback=url_for("community.feed")
    )

    if request.method == "GET":
        return render_template(
            "community_auth.html",
            active_tab="register",
            form_error=None,
            form_values={},
            **_build_auth_template_context(next_url),
        )

    _verify_csrf_or_403()
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")
    country_code = request.form.get("country_code", "").strip() or None

    try:
        db = get_database()
        user = register_community_user(
            db,
            username=username,
            email=email,
            password=password,
            country_code=country_code,
        )
        login_user_session(session, user)
        _queue_ga4_event(
            "sign_up",
            {
                "method": "email",
                "has_country": bool(country_code),
                "page_language": _resolved_lang(),
            },
        )
        flash(c_i18n["flash"]["registered"].format(username=user["username"]), "success")
        return redirect(next_url, code=302)
    except AuthValidationError as exc:
        return (
            render_template(
                "community_auth.html",
                active_tab="register",
                form_error=str(exc),
                form_values={
                    "username": username,
                    "email": email,
                    "country_code": country_code or "",
                },
                **_build_auth_template_context(next_url),
            ),
            400,
        )
    except (PyMongoError, ValueError):
        return (
            render_template(
                "community_auth.html",
                active_tab="register",
                form_error=c_i18n["errors"]["db_unavailable"],
                form_values={"username": username, "email": email},
                **_build_auth_template_context(next_url),
            ),
            503,
        )


@community_bp.route("/auth/login", methods=["GET", "POST"])
def login():
    """Authenticate an existing active Community member or administrator."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.values.get("next"), fallback=url_for("community.feed")
    )

    if request.method == "GET":
        return render_template(
            "community_auth.html",
            active_tab="login",
            form_error=None,
            form_values={},
            **_build_auth_template_context(next_url),
        )

    _verify_csrf_or_403()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    try:
        user = authenticate_community_user(
            get_database(),
            email=email,
            password=password,
            client_ip=_get_client_ip(),
            app_config=current_app.config,
        )
        pending = get_pending_oauth_identity(session, expected_outcome="link_requires_auth")
        should_offer_link = bool(
            pending and user.get("role") != "admin"
        )
        login_user_session(session, user, preserve_pending_oauth=should_offer_link)
        if should_offer_link:
            return redirect(url_for("community.confirm_oauth_link", next=next_url), code=302)

        if user.get("role") != "admin":
            _queue_ga4_event(
                "login",
                {"method": "email", "page_language": _resolved_lang()},
            )
        flash(c_i18n["flash"]["logged_in"].format(username=user["username"]), "success")
        return redirect(next_url, code=302)
    except RateLimitExceededError as exc:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=str(exc),
                form_values={"email": email},
                **_build_auth_template_context(next_url),
            ),
            429,
        )
    except AuthenticationFailedError as exc:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=str(exc),
                form_values={"email": email},
                **_build_auth_template_context(next_url),
            ),
            401,
        )
    except (PyMongoError, ValueError):
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["errors"]["db_unavailable"],
                form_values={"email": email},
                **_build_auth_template_context(next_url),
            ),
            503,
        )


def _handle_verified_oauth_result(verified: dict, next_url: str, c_i18n: dict):
    """Route verified Google identity safely through onboarding, login, or explicit linking."""
    provider = verified["provider"]
    sub = verified["sub"]
    email_lower = verified["email_lower"]
    mode = verified.get("mode", "login")
    db = get_database()

    if mode == "link":
        current_user = get_current_community_user(db, session)
        if current_user is None:
            flash(c_i18n["auth"]["oauth_link_login_required"], "warning")
            return redirect(url_for("community.login", next=next_url), code=302)
        if current_user.get("role") == "admin":
            flash(c_i18n["auth"]["oauth_admin_blocked"], "error")
            return redirect(url_for("community.login", next=next_url), code=302)
        store_pending_oauth_identity(
            session,
            provider=provider,
            sub=sub,
            email_lower=email_lower,
            outcome="link_requires_confirm",
            next_url=next_url,
        )
        return redirect(url_for("community.confirm_oauth_link", next=next_url), code=302)

    outcome = resolve_oauth_identity(
        db,
        provider=provider,
        sub=sub,
        email_lower=email_lower,
    )
    if outcome["outcome"] == "authenticated":
        user = outcome["user"]
        login_user_session(session, user)
        if user.get("role") != "admin":
            _queue_ga4_event(
                "login",
                {"method": "google", "page_language": _resolved_lang()},
            )
        flash(c_i18n["flash"]["logged_in"].format(username=user["username"]), "success")
        return redirect(next_url, code=302)

    if outcome["outcome"] == "link_requires_auth":
        store_pending_oauth_identity(
            session,
            provider=provider,
            sub=sub,
            email_lower=email_lower,
            outcome="link_requires_auth",
            next_url=next_url,
        )
        flash(c_i18n["auth"]["oauth_link_requires_password"], "warning")
        return redirect(url_for("community.login", next=next_url), code=302)

    store_pending_oauth_identity(
        session,
        provider=provider,
        sub=sub,
        email_lower=email_lower,
        outcome="needs_username",
        next_url=next_url,
    )
    return redirect(url_for("community.complete_oauth_profile", next=next_url), code=302)


@community_bp.route("/auth/google", methods=["POST"])
def google_auth():
    """Verify Google Identity Services ID token on backend and establish or guide user session."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.form.get("next"), fallback=url_for("community.feed")
    )
    mode = (request.form.get("mode") or "login").strip().lower()
    if mode not in ("login", "link"):
        mode = "login"
    credential = request.form.get("credential", "")

    try:
        db = get_database()
        _oauth_rate_limit_check(db, "google")
        expected_nonce = consume_google_oauth_nonce(session)
        verified = verify_google_id_token(
            credential,
            expected_nonce=expected_nonce,
            app_config=current_app.config,
        )
        verified["mode"] = mode
        return _handle_verified_oauth_result(verified, next_url, c_i18n)
    except RateLimitExceededError as exc:
        flash(str(exc), "error")
        return redirect(url_for("community.login", next=next_url), code=302)
    except (AuthValidationError, AuthenticationFailedError, AuthorizationError) as exc:
        flash(str(exc), "error")
        return redirect(url_for("community.login", next=next_url), code=302)
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")
        return redirect(url_for("community.login", next=next_url), code=302)


@community_bp.route("/auth/oauth/complete", methods=["GET", "POST"])
def complete_oauth_profile():
    """Complete privacy-safe username selection for newly verified OAuth users."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    pending = get_pending_oauth_identity(session, expected_outcome="needs_username")
    if pending is None:
        flash(c_i18n["auth"]["oauth_session_expired"], "warning")
        return redirect(url_for("community.login"), code=302)

    next_url = _safe_next_url(
        request.values.get("next") or pending.get("next_url"),
        fallback=url_for("community.feed"),
    )

    if request.method == "GET":
        return render_template(
            "community_auth.html",
            active_tab="register",
            form_error=None,
            form_values={},
            **_build_auth_template_context(next_url, auth_stage="oauth_username"),
        )

    _verify_csrf_or_403()
    username = request.form.get("username", "").strip()
    country_code = request.form.get("country_code", "").strip() or None

    try:
        user = complete_oauth_registration(
            get_database(),
            provider=pending["provider"],
            sub=pending["sub"],
            email_lower=pending["email_lower"],
            username=username,
            country_code=country_code,
        )
        clear_pending_oauth_identity(session)
        login_user_session(session, user)
        _queue_ga4_event(
            "sign_up",
            {
                "method": "google",
                "has_country": bool(country_code),
                "page_language": _resolved_lang(),
            },
        )
        flash(c_i18n["flash"]["registered"].format(username=user["username"]), "success")
        return redirect(next_url, code=302)
    except AuthValidationError as exc:
        return (
            render_template(
                "community_auth.html",
                active_tab="register",
                form_error=str(exc),
                form_values={"username": username, "country_code": country_code or ""},
                **_build_auth_template_context(next_url, auth_stage="oauth_username"),
            ),
            400,
        )
    except (PyMongoError, ValueError):
        return (
            render_template(
                "community_auth.html",
                active_tab="register",
                form_error=c_i18n["errors"]["db_unavailable"],
                form_values={"username": username, "country_code": country_code or ""},
                **_build_auth_template_context(next_url, auth_stage="oauth_username"),
            ),
            503,
        )


@community_bp.route("/auth/link/confirm", methods=["GET", "POST"])
def confirm_oauth_link():
    """Require explicit authenticated CSRF confirmation before linking an OAuth provider."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.values.get("next"), fallback=url_for("community.feed")
    )

    try:
        db = get_database()
        member = require_community_member(db, session)
    except AuthorizationError:
        flash(c_i18n["auth"]["oauth_link_login_required"], "warning")
        return redirect(url_for("community.login", next=next_url), code=302)
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")
        return redirect(url_for("community.login", next=next_url), code=302)

    if member.get("role") == "admin":
        clear_pending_oauth_identity(session)
        flash(c_i18n["auth"]["oauth_admin_blocked"], "error")
        return redirect(url_for("community.feed"), code=302)

    pending = get_pending_oauth_identity(session)
    if pending is None or pending.get("outcome") not in ("link_requires_auth", "link_requires_confirm"):
        flash(c_i18n["auth"]["oauth_session_expired"], "warning")
        return redirect(url_for("community.login", next=next_url), code=302)

    next_url = _safe_next_url(
        request.values.get("next") or pending.get("next_url"),
        fallback=url_for("community.feed"),
    )

    if request.method == "GET":
        return render_template(
            "community_auth.html",
            active_tab="login",
            form_error=None,
            form_values={},
            **_build_auth_template_context(next_url, auth_stage="link_confirm"),
        )

    _verify_csrf_or_403()
    try:
        updated = link_oauth_identity_to_member(
            db,
            authenticated_user_id=member["id"],
            provider=pending["provider"],
            sub=pending["sub"],
            provider_email_lower=pending["email_lower"],
        )
        refresh_session_auth_timestamp(session)
        clear_pending_oauth_identity(session)
        flash(
            c_i18n["auth"]["oauth_link_success"].format(username=updated["username"]),
            "success",
        )
        return redirect(next_url, code=302)
    except (AuthValidationError, AuthorizationError) as exc:
        clear_pending_oauth_identity(session)
        flash(str(exc), "error")
        return redirect(url_for("community.login", next=next_url), code=302)
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")
        return redirect(url_for("community.login", next=next_url), code=302)


@community_bp.route("/auth/link/cancel", methods=["POST"])
def cancel_oauth_link():
    """Discard any pending OAuth linking or onboarding flow cleanly."""
    _verify_csrf_or_403()
    clear_pending_oauth_identity(session)
    next_url = _safe_next_url(
        request.form.get("next"), fallback=url_for("community.login")
    )
    return redirect(next_url, code=302)


@community_bp.route("/auth/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Render and handle password reset requests without enumerating user accounts."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.values.get("next"), fallback=url_for("community.feed")
    )

    if request.method == "GET":
        return render_template(
            "community_auth.html",
            active_tab="login",
            form_error=None,
            form_values={},
            **_build_auth_template_context(next_url, auth_stage="forgot_password"),
        )

    _verify_csrf_or_403()
    email = request.form.get("email", "").strip()

    try:
        trusted_origin = _resolve_trusted_external_origin()
        request_password_reset(
            get_database(),
            email=email,
            reset_url_builder=lambda raw_tok: _build_external_community_url(
                "community.reset_password", origin=trusted_origin, token=raw_tok
            ),
            login_url=_build_external_community_url(
                "community.login", origin=trusted_origin, next=next_url
            ),
            lang=_resolved_lang(),
            client_ip=_get_client_ip(),
            config=current_app.config,
        )
        return render_template(
            "community_auth.html",
            active_tab="login",
            form_error=None,
            form_values={},
            **_build_auth_template_context(
                next_url,
                auth_stage="forgot_password",
                reset_request_sent=True,
            ),
        )
    except _UnsafeResetOriginError:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["auth"]["reset_unsafe_host"],
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            400,
        )
    except RateLimitExceededError as exc:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=str(exc),
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            429,
        )
    except AuthValidationError:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["auth"]["reset_invalid_email"],
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            400,
        )
    except EmailNotConfiguredError:
        diag = get_email_configuration_diagnostics(current_app.config)
        logger.warning(
            "%s",
            format_email_configuration_warning(
                diag, prefix="Password reset unavailable: email not configured"
            ),
        )
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["auth"]["reset_email_unconfigured"],
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            503,
        )
    except EmailDeliveryError:
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["auth"]["reset_email_failed"],
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            503,
        )
    except (PyMongoError, ValueError) as exc:
        raw_code = getattr(exc, "code", None)
        safe_code = (
            raw_code
            if isinstance(raw_code, int) and not isinstance(raw_code, bool)
            else "none"
        )
        logger.warning(
            "Password reset unavailable: database or configuration failure "
            "(category=db_or_config_error, exc=%s, code=%s).",
            type(exc).__name__,
            safe_code,
        )
        return (
            render_template(
                "community_auth.html",
                active_tab="login",
                form_error=c_i18n["errors"]["db_unavailable"],
                form_values={"email": email},
                **_build_auth_template_context(next_url, auth_stage="forgot_password"),
            ),
            503,
        )


@community_bp.route("/auth/reset-password", methods=["GET", "POST"])
def reset_password():
    """Verify a single-use reset link and set a new password securely."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    next_url = _safe_next_url(
        request.values.get("next"), fallback=url_for("community.feed")
    )

    if request.method == "GET":
        raw_token = request.args.get("token", "").strip()
        try:
            validate_password_reset_token(
                get_database(),
                raw_token=raw_token,
                client_ip=_get_client_ip(),
                config=current_app.config,
                consume_rate_limit=True,
            )
            return _attach_sensitive_reset_headers(
                render_template(
                    "community_auth.html",
                    active_tab="login",
                    form_error=None,
                    form_values={},
                    suppress_analytics=True,
                    **_build_auth_template_context(
                        next_url,
                        auth_stage="reset_password",
                        reset_token=raw_token,
                        reset_token_invalid=False,
                    ),
                )
            )
        except RateLimitExceededError as exc:
            return _attach_sensitive_reset_headers(
                (
                    render_template(
                        "community_auth.html",
                        active_tab="login",
                        form_error=str(exc),
                        form_values={},
                        suppress_analytics=True,
                        **_build_auth_template_context(
                            next_url,
                            auth_stage="reset_password",
                            reset_token_invalid=True,
                        ),
                    ),
                    429,
                )
            )
        except InvalidResetTokenError:
            return _attach_sensitive_reset_headers(
                (
                    render_template(
                        "community_auth.html",
                        active_tab="login",
                        form_error=c_i18n["auth"]["reset_token_invalid_msg"],
                        form_values={},
                        suppress_analytics=True,
                        **_build_auth_template_context(
                            next_url,
                            auth_stage="reset_password",
                            reset_token_invalid=True,
                        ),
                    ),
                    400,
                )
            )
        except (PyMongoError, ValueError):
            return _attach_sensitive_reset_headers(
                (
                    render_template(
                        "community_auth.html",
                        active_tab="login",
                        form_error=c_i18n["errors"]["db_unavailable"],
                        form_values={},
                        suppress_analytics=True,
                        **_build_auth_template_context(
                            next_url,
                            auth_stage="reset_password",
                            reset_token_invalid=True,
                        ),
                    ),
                    503,
                )
            )

    _verify_csrf_or_403()
    raw_token = request.form.get("token", "").strip()
    new_password = request.form.get("new_password", "")
    confirm_password = request.form.get("confirm_password", "")

    try:
        reset_password_with_token(
            get_database(),
            raw_token=raw_token,
            new_password=new_password,
            confirm_password=confirm_password,
            client_ip=_get_client_ip(),
            config=current_app.config,
        )
        logout_user_session(session)
        flash(c_i18n["flash"]["password_reset_success"], "success")
        return _attach_sensitive_reset_headers(
            redirect(url_for("community.login", next=next_url), code=302)
        )
    except RateLimitExceededError as exc:
        return _attach_sensitive_reset_headers(
            (
                render_template(
                    "community_auth.html",
                    active_tab="login",
                    form_error=str(exc),
                    form_values={},
                    suppress_analytics=True,
                    **_build_auth_template_context(
                        next_url,
                        auth_stage="reset_password",
                        reset_token_invalid=True,
                    ),
                ),
                429,
            )
        )
    except InvalidResetTokenError:
        return _attach_sensitive_reset_headers(
            (
                render_template(
                    "community_auth.html",
                    active_tab="login",
                    form_error=c_i18n["auth"]["reset_token_invalid_msg"],
                    form_values={},
                    suppress_analytics=True,
                    **_build_auth_template_context(
                        next_url,
                        auth_stage="reset_password",
                        reset_token_invalid=True,
                    ),
                ),
                400,
            )
        )
    except AuthValidationError as exc:
        return _attach_sensitive_reset_headers(
            (
                render_template(
                    "community_auth.html",
                    active_tab="login",
                    form_error=str(exc),
                    form_values={},
                    suppress_analytics=True,
                    **_build_auth_template_context(
                        next_url,
                        auth_stage="reset_password",
                        reset_token=raw_token,
                        reset_token_invalid=False,
                    ),
                ),
                400,
            )
        )
    except (PyMongoError, ValueError):
        return _attach_sensitive_reset_headers(
            (
                render_template(
                    "community_auth.html",
                    active_tab="login",
                    form_error=c_i18n["errors"]["db_unavailable"],
                    form_values={},
                    suppress_analytics=True,
                    **_build_auth_template_context(
                        next_url,
                        auth_stage="reset_password",
                        reset_token=raw_token,
                        reset_token_invalid=False,
                    ),
                ),
                503,
            )
        )


@community_bp.route("/auth/logout", methods=["POST"])
def logout():
    """Log out active Community account cleanly while keeping language choice."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    logout_user_session(session)
    flash(t_strings["community"]["flash"]["logged_out"], "info")
    return redirect(url_for("community.feed"), code=302)


@community_bp.route("/new", methods=["GET", "POST"])
def new_post():
    """Render and submit a new waste-management post (authenticated members only)."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    if request.method == "GET":
        try:
            require_community_member(db, session)
        except AuthorizationError:
            flash(c_i18n["flash"]["login_required_post"], "info")
            return redirect(url_for("community.login", next=url_for("community.new_post")), code=302)

        return render_template(
            "community_new.html",
            form_error=None,
            form_values={},
        )

    _verify_csrf_or_403()
    try:
        member = require_community_member(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["auth_required_title"],
            c_i18n["errors"]["auth_required_post"],
            401,
        )

    title = request.form.get("title", "")
    description = request.form.get("description", "")
    category = request.form.get("category", "").strip().lower()
    country_code = request.form.get("country_code", "").strip() or None
    image_alt = request.form.get("image_alt", "").strip()
    instagram_url = request.form.get("instagram_url", "").strip()
    youtube_url = request.form.get("youtube_url", "").strip()

    form_values = {
        "title": title,
        "description": description,
        "category": category,
        "country_code": country_code or "",
        "image_alt": image_alt,
        "instagram_url": instagram_url,
        "youtube_url": youtube_url,
    }

    try:
        external_links: list[str] = []
        if instagram_url:
            parsed_ig = validate_external_links([instagram_url])
            if not parsed_ig or parsed_ig[0]["platform"] != "instagram":
                raise CommunityValidationError(c_i18n["errors"]["instagram_url_mismatch"])
            external_links.append(instagram_url)
        if youtube_url:
            parsed_yt = validate_external_links([youtube_url])
            if not parsed_yt or parsed_yt[0]["platform"] != "youtube":
                raise CommunityValidationError(c_i18n["errors"]["youtube_url_mismatch"])
            external_links.append(youtube_url)

        uploaded_files = []
        image_file = request.files.get("image")
        if image_file and (image_file.filename or "").strip():
            max_raw = int(current_app.config.get("COMMUNITY_MAX_RAW_IMAGE_BYTES", 8 * 1024 * 1024))
            image_file.stream.seek(0)
            raw_bytes = image_file.stream.read(max_raw + 1)
            if len(raw_bytes) > max_raw:
                raise CommunityValidationError(c_i18n["errors"]["image_too_large"])
            uploaded_files.append(
                {
                    "bytes": raw_bytes,
                    "filename": image_file.filename,
                    "content_type": image_file.mimetype or "",
                    "alt_text": image_alt or title or "Community waste-management visual",
                }
            )

        created_post = create_community_post(
            db,
            author_user=member,
            title=title,
            description=description,
            category=category,
            country_code=country_code,
            uploaded_files=uploaded_files,
            external_links=external_links,
            app_config=current_app.config,
        )
        _queue_ga4_event(
            "post_create",
            {
                "waste_category": created_post.get("category") or category,
                "has_image": bool(created_post.get("images")),
                "has_external_link": bool(created_post.get("external_links")),
                "moderation_status": created_post.get("moderation_status", "pending_review"),
                "page_language": _resolved_lang(),
            },
        )
        flash(c_i18n["flash"]["post_pending_review"], "success")
        return redirect(
            url_for("community.post_detail", post_id=created_post["id"], submitted="1"),
            code=302,
        )
    except CommunityConflictError as exc:
        return (
            render_template(
                "community_new.html",
                form_error=str(exc),
                form_values=form_values,
            ),
            409,
        )
    except (CommunityValidationError, CommunityPermissionError) as exc:
        return (
            render_template(
                "community_new.html",
                form_error=str(exc),
                form_values=form_values,
            ),
            400,
        )
    except (PyMongoError, ValueError):
        return (
            render_template(
                "community_new.html",
                form_error=c_i18n["errors"]["db_unavailable"],
                form_values=form_values,
            ),
            503,
        )


@community_bp.route("/posts/<string:post_id>", methods=["GET"])
def post_detail(post_id: str):
    """Display one approved post (or author/admin pending preview) with discussion & feedback."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]
    submitted_flag = request.args.get("submitted", "") == "1"

    try:
        db = get_database()
        viewer = get_current_community_user(db, session)
        post = get_community_post_detail(db, post_id, viewer_user=viewer)
        comments = []
        vote_data = {"good_count": post["good_count"], "bad_count": post["bad_count"], "reasons": []}
        if post["moderation_status"] == "approved":
            comments = _group_comments_with_replies(list_post_comments(db, post_id))
            vote_data = list_post_vote_reasons(db, post_id)
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["post_not_found_message"],
            404,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    return render_template(
        "community_post.html",
        post=post,
        comments=comments,
        vote_data=vote_data,
        submitted_flag=submitted_flag,
    )


@community_bp.route("/posts/<string:post_id>/vote", methods=["POST"])
def vote_post(post_id: str):
    """Submit or update a logged-in member's Good/Bad vote with mandatory reason."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        member = require_community_member(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["auth_required_title"],
            c_i18n["errors"]["auth_required_vote"],
            401,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    vote_choice = request.form.get("vote", "").strip().lower()
    reason = request.form.get("reason", "")

    try:
        vote_result = submit_post_vote(
            db,
            post_id=post_id,
            voter_user=member,
            vote=vote_choice,
            reason=reason,
        )
        if vote_result.get("vote") == "good":
            post_cat = ""
            try:
                post_meta = get_community_post_detail(db, post_id, viewer_user=member)
                post_cat = str(post_meta.get("category") or "")
            except (CommunityError, PyMongoError, ValueError):
                post_cat = ""
            _queue_ga4_event(
                "post_like",
                {
                    "vote_type": "good",
                    "waste_category": post_cat,
                    "page_language": _resolved_lang(),
                },
            )
        flash(c_i18n["flash"]["vote_saved"], "success")
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["post_not_found_message"],
            404,
        )
    except (CommunityValidationError, CommunityPermissionError) as exc:
        flash(str(exc), "error")
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")

    return redirect(url_for("community.post_detail", post_id=post_id) + "#feedback", code=302)


@community_bp.route("/posts/<string:post_id>/comments", methods=["POST"])
def comment_post(post_id: str):
    """Publish a validated member comment or 1-level reply on an approved post."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        member = require_community_member(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["auth_required_title"],
            c_i18n["errors"]["auth_required_comment"],
            401,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    body = request.form.get("body", "")
    parent_comment_id = request.form.get("parent_comment_id", "").strip() or None

    try:
        add_community_comment(
            db,
            post_id=post_id,
            author_user=member,
            body=body,
            parent_comment_id=parent_comment_id,
        )
        post_cat = ""
        try:
            post_meta = get_community_post_detail(db, post_id, viewer_user=member)
            post_cat = str(post_meta.get("category") or "")
        except (CommunityError, PyMongoError, ValueError):
            post_cat = ""
        _queue_ga4_event(
            "comment_create",
            {
                "is_reply": bool(parent_comment_id),
                "waste_category": post_cat,
                "page_language": _resolved_lang(),
            },
        )
        flash(c_i18n["flash"]["comment_posted"], "success")
    except CommunityConflictError as exc:
        flash(str(exc), "warning")
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["post_not_found_message"],
            404,
        )
    except (CommunityValidationError, CommunityPermissionError) as exc:
        flash(str(exc), "error")
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")

    return redirect(url_for("community.post_detail", post_id=post_id) + "#comments", code=302)


@community_bp.route("/report", methods=["POST"])
def submit_report():
    """Submit a member or privacy-safe rate-limited guest report for admin review."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    target_type = request.form.get("target_type", "").strip().lower()
    target_id = request.form.get("target_id", "").strip()
    reason_category = request.form.get("reason_category", "").strip().lower()
    details = request.form.get("details", "").strip()
    fallback_post_id = request.form.get("post_id", "").strip()
    redirect_target = (
        url_for("community.post_detail", post_id=fallback_post_id)
        if fallback_post_id
        else url_for("community.feed")
    )

    try:
        db = get_database()
        viewer = get_current_community_user(db, session)
        submit_content_report(
            db,
            target_type=target_type,
            target_id=target_id,
            reason_category=reason_category,
            details=details,
            viewer_user=viewer,
            client_ip=_get_client_ip(),
            app_config=current_app.config,
        )
        flash(c_i18n["flash"]["report_submitted"], "success")
        return redirect(redirect_target, code=302)
    except RateLimitExceededError as exc:
        return _render_error_page(
            c_i18n["errors"]["rate_limited_title"],
            str(exc),
            429,
        )
    except CommunityConflictError as exc:
        flash(str(exc), "warning")
        return redirect(redirect_target, code=302)
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["report_target_not_found"],
            404,
        )
    except CommunityValidationError as exc:
        flash(str(exc), "error")
        return redirect(redirect_target, code=302)
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )


@community_bp.route("/media/<string:file_id>", methods=["GET"])
def serve_media(file_id: str):
    """Serve sanitized GridFS images strictly when authorized (approved post or author/admin)."""
    try:
        db = get_database()
        viewer = get_current_community_user(db, session)
        img_bytes, content_type, _metadata = read_community_image(
            db, file_id, viewer_user=viewer
        )
    except CommunityPermissionError:
        abort(403)
    except CommunityNotFoundError:
        abort(404)
    except (PyMongoError, ValueError):
        abort(503)

    response = Response(img_bytes, mimetype=content_type)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Content-Disposition"] = "inline"
    response.headers["Cache-Control"] = "private, max-age=60"
    return response


@community_bp.route("/admin", methods=["GET"])
def admin_dashboard():
    """Admin-only moderation queue for pending posts and reported content."""
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        admin_user = require_community_admin(db, session)
        queue = list_admin_moderation_queue(db, admin_user=admin_user)
    except (AuthorizationError, CommunityPermissionError):
        return _render_error_page(
            c_i18n["errors"]["admin_forbidden_title"],
            c_i18n["errors"]["admin_forbidden_message"],
            403,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    return render_template("community_admin.html", queue=queue, suppress_analytics=True)


@community_bp.route("/admin/posts/<string:post_id>/moderate", methods=["POST"])
def admin_moderate_post(post_id: str):
    """Approve, reject, or remove a Community post (admin only + CSRF protected)."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        admin_user = require_community_admin(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["admin_forbidden_title"],
            c_i18n["errors"]["admin_forbidden_message"],
            403,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    decision = request.form.get("decision", "").strip().lower()
    note = request.form.get("moderation_note", "").strip()

    try:
        moderate_community_post(
            db,
            post_id=post_id,
            admin_user=admin_user,
            decision=decision,
            note=note,
        )
        flash(c_i18n["flash"]["moderation_saved"], "success")
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["post_not_found_message"],
            404,
        )
    except CommunityValidationError as exc:
        flash(str(exc), "error")
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")

    return redirect(url_for("community.admin_dashboard"), code=302)


@community_bp.route("/admin/comments/<string:comment_id>/moderate", methods=["POST"])
def admin_moderate_comment(comment_id: str):
    """Approve or remove a Community comment/reply (admin only + CSRF protected)."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        admin_user = require_community_admin(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["admin_forbidden_title"],
            c_i18n["errors"]["admin_forbidden_message"],
            403,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    decision = request.form.get("decision", "").strip().lower()
    note = request.form.get("moderation_note", "").strip()

    try:
        moderate_community_comment(
            db,
            comment_id=comment_id,
            admin_user=admin_user,
            decision=decision,
            note=note,
        )
        flash(c_i18n["flash"]["moderation_saved"], "success")
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["report_target_not_found"],
            404,
        )
    except CommunityValidationError as exc:
        flash(str(exc), "error")
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")

    return redirect(url_for("community.admin_dashboard"), code=302)


@community_bp.route("/admin/reports/<string:report_id>/resolve", methods=["POST"])
def admin_resolve_report(report_id: str):
    """Resolve an open post/comment report (admin only + CSRF protected)."""
    _verify_csrf_or_403()
    t_strings = _community_i18n_strings()
    c_i18n = t_strings["community"]

    try:
        db = get_database()
        admin_user = require_community_admin(db, session)
    except AuthorizationError:
        return _render_error_page(
            c_i18n["errors"]["admin_forbidden_title"],
            c_i18n["errors"]["admin_forbidden_message"],
            403,
        )
    except (PyMongoError, ValueError):
        return _render_error_page(
            t_strings["pages"]["errors"]["db_unavailable_title"],
            c_i18n["errors"]["db_unavailable"],
            503,
        )

    action = request.form.get("action", "").strip().lower()
    note = request.form.get("resolution_note", "").strip()

    try:
        resolve_community_report(
            db,
            report_id=report_id,
            admin_user=admin_user,
            action=action,
            note=note,
        )
        flash(c_i18n["flash"]["report_resolved"], "success")
    except CommunityNotFoundError:
        return _render_error_page(
            c_i18n["errors"]["post_not_found_title"],
            c_i18n["errors"]["report_target_not_found"],
            404,
        )
    except CommunityValidationError as exc:
        flash(str(exc), "error")
    except (PyMongoError, ValueError):
        flash(c_i18n["errors"]["db_unavailable"], "error")

    return redirect(url_for("community.admin_dashboard"), code=302)
