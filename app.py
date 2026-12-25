"""
app.py - Main Flask application entry point for SMSI (Phase 2 - Step 3.5).

Serves:
- Home page (/) with links to visual modules and global catalog
- Visual & Expanded Educational System (/education, /education/<slug>)
- Global Resource Directory (/resources, /api/resources)
- Informational & Legal pages (/solutions, /about, /contact, /contribute, /guidelines, /legal)
- Health, i18n, catalog, and education JSON APIs
"""

import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path
from html import escape as xml_escape
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from flask import Flask, Response, abort, g, jsonify, redirect, render_template, request, session, url_for
from pymongo.errors import PyMongoError
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from data.global_catalog import (
    DISCOVERY_FILTERS,
    EDUCATION_LEVELS,
    GLOBAL_COUNTRIES,
    WASTE_PILLARS,
)
from db.additional_modules_data import ADDITIONAL_MODULE_ORDER
from db.community_schemas import COMMUNITY_POSTS_COLLECTION
from db.connection import get_database, test_database_connection
from db.seed_data import SAMPLE_GLOBAL_MODULES
from db.visual_modules_data import VISUAL_MODULE_ORDER
from i18n.loader import get_translations
from services.auth_service import (
    USER_SESSION_KEY,
    get_current_community_user,
    get_or_create_csrf_token,
)
from services.education_service import (
    get_country_guides_for_category,
    get_visual_module_by_slug,
    list_additional_modules,
    list_all_published_global_modules,
    list_visual_modules,
)
from services.resource_service import search_global_resources
from services.country_service import (
    compare_countries,
    get_country_detail,
    list_continent_options,
    list_countries,
)
from services.survey_service import (
    GoogleSheetsUnavailableError,
    OPINION_MAX_LENGTH,
    SURVEY_V2_SUPPORTED_LANGUAGES,
    SurveyDuplicateError,
    SurveyValidationError,
    get_survey_v2_bundle,
    load_survey_v2_catalog,
    submit_anonymous_survey,
)
from routes.community import community_bp
from services.waste_to_business_service import (
    get_wtb_facets,
    get_wtb_opportunity_by_id,
    list_wtb_categories,
    search_wtb_opportunities,
)


STATIC_INFO_ENDPOINTS = frozenset(
    {
        "solutions_page",
        "about_page",
        "contact_page",
        "contribute_page",
        "guidelines_page",
        "legal_page",
        "api_catalog",
    }
)


def get_utc_iso_now() -> str:
    """Return current UTC time formatted as ISO-8601 string ending in 'Z'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_internal_redirect_target(next_url: str, fallback: str) -> str:
    """
    Validate an internal redirect path and strip any stale 'lang' query parameter.

    Rejects external schemes/hosts and protocol-relative '//' URLs to stop open redirects.
    """
    raw = (next_url or "").strip()
    if not raw.startswith("/") or raw.startswith("//"):
        return fallback

    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc:
        return fallback

    clean_query = urlencode(
        [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k != "lang"]
    )
    return urlunsplit(("", "", parsed.path or "/", clean_query, ""))


def _normalize_static_relpath(path_or_filename: str) -> str:
    """Convert a '/static/...' path or relative filename into a normalized POSIX path."""
    cleaned = (path_or_filename or "").strip().replace("\\", "/")
    if cleaned.startswith("/static/"):
        return cleaned[len("/static/") :]
    if cleaned.startswith("static/"):
        return cleaned[len("static/") :]
    return cleaned.lstrip("/")


def _normalize_ga4_id(raw_id: Any) -> str:
    """Return configured GA4 Measurement ID safely (fallback to existing site tag)."""
    cleaned = str(raw_id or "").strip()
    if cleaned and all(ch.isalnum() or ch in "-_" for ch in cleaned):
        return cleaned
    return "G-R0Y240JLXX"


def _resolve_seo_base_url(app_config) -> str:
    """Resolve safe public origin for canonical links, robots.txt, and sitemap.xml."""
    configured = str(app_config.get("PUBLIC_BASE_URL", "") or "").strip().rstrip("/")
    if configured:
        parsed = urlsplit(configured)
        if parsed.scheme.lower() in ("http", "https") and parsed.netloc and not parsed.username and not parsed.password:
            return f"{parsed.scheme.lower()}://{parsed.netloc}"

    host_url = (request.host_url or "").strip().rstrip("/")
    parsed = urlsplit(host_url)
    scheme = parsed.scheme.lower()
    if scheme in ("http", "https") and parsed.netloc and not any(c in parsed.netloc for c in (" ", "\\", "@", "<", ">")):
        if bool(app_config.get("RENDER", False)) or str(
            request.headers.get("X-Forwarded-Proto", "")
        ).split(",")[0].strip().lower() == "https":
            scheme = "https"
        return f"{scheme}://{parsed.netloc}"
    return ""


def _get_static_asset_version(
    static_folder: str | None,
    rel_path: str,
    version_cache: dict[str, tuple[int, int, str]],
) -> str:
    """
    Compute and memoize a short SHA-256 content hash for a static file.

    Stores one entry per relative path keyed against (st_mtime_ns, st_size) so
    production avoids repeated disk reads while local file edits invalidate cleanly.
    """
    if not static_folder or not rel_path:
        return ""

    static_root = Path(static_folder).resolve()
    target_path = (static_root / rel_path).resolve()
    if not target_path.is_relative_to(static_root) or not target_path.is_file():
        return ""

    stat_info = target_path.stat()
    cached = version_cache.get(rel_path)
    if cached is not None and cached[0] == stat_info.st_mtime_ns and cached[1] == stat_info.st_size:
        return cached[2]

    digest = hashlib.sha256(target_path.read_bytes()).hexdigest()[:10]
    version_cache[rel_path] = (stat_info.st_mtime_ns, stat_info.st_size, digest)
    return digest


def create_app(config_class=Config) -> Flask:
    """Application Factory building the configured Flask instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.ensure_ascii = False

    # When running on Render (RENDER=true), require an explicit production SECRET_KEY
    # rather than allowing the local development fallback string.
    if os.environ.get("RENDER", "").lower() == "true":
        configured_secret = os.environ.get("SECRET_KEY", "").strip()
        if not configured_secret or configured_secret == Config.DEV_FALLBACK_SECRET:
            raise RuntimeError(
                "SECRET_KEY environment variable must be set to a strong value on Render."
            )

    # Trust one reverse-proxy hop (Render load balancer) so HTTPS scheme and
    # client IP headers (X-Forwarded-Proto, X-Forwarded-For) resolve accurately.
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    asset_version_cache: dict[str, tuple[int, int, str]] = {}

    def static_asset_url(path_or_filename: str) -> str:
        """
        Return a cache-busted /static/... URL with '?v=<content-hash>'.

        External http(s) URLs are returned unchanged so verified remote media works later.
        """
        raw = (path_or_filename or "").strip()
        if raw.startswith(("http://", "https://")):
            return raw

        rel_path = _normalize_static_relpath(raw)
        if not rel_path:
            return ""

        version = _get_static_asset_version(
            app.static_folder, rel_path, asset_version_cache
        )
        if version:
            return url_for("static", filename=rel_path, v=version)
        return url_for("static", filename=rel_path)

    app.jinja_env.globals["static_asset_url"] = static_asset_url

    @app.after_request
    def apply_cache_headers(response):
        """
        Apply safe HTTP Cache-Control headers per route type:
        - Never cache error responses (>= 400) or live /api/health diagnostics.
        - Mark matching '?v=<hash>' static assets as long-lived immutable.
        - Cache static informational pages & /api/catalog briefly (5 minutes).
        - Prevent browser/CDN caching on dynamic database-backed routes.
        """
        if response.status_code >= 400 or request.endpoint == "api_health":
            response.headers["Cache-Control"] = "no-store"
            return response

        if request.endpoint == "static":
            rel_path = _normalize_static_relpath(
                (request.view_args or {}).get("filename", "")
            )
            expected_v = _get_static_asset_version(
                app.static_folder, rel_path, asset_version_cache
            )
            requested_v = request.args.get("v", "").strip()

            if expected_v and requested_v == expected_v:
                immutable_age = app.config["STATIC_IMMUTABLE_MAX_AGE"]
                response.headers["Cache-Control"] = (
                    f"public, max-age={immutable_age}, immutable"
                )
            elif requested_v:
                response.headers["Cache-Control"] = "public, max-age=60"
            else:
                default_age = app.config["SEND_FILE_MAX_AGE_DEFAULT"]
                response.headers["Cache-Control"] = f"public, max-age={default_age}"
            return response

        if (
            request.endpoint in STATIC_INFO_ENDPOINTS
            and response.status_code == 200
            and "Set-Cookie" not in response.headers
        ):
            info_age = app.config["INFO_PAGE_CACHE_MAX_AGE"]
            # If a user has a persisted session language (without explicit ?lang= in URL),
            # mark cache 'private' so shared CDNs never serve one user's language to another.
            if "lang" in session and "lang" not in request.args:
                response.headers["Cache-Control"] = f"private, max-age={info_age}"
            else:
                response.headers["Cache-Control"] = f"public, max-age={info_age}"
            return response

        response.headers["Cache-Control"] = "no-store"
        return response

    def _get_request_i18n() -> dict:
        """
        Resolve and memoize the active translation bundle once per HTTP request.

        Priority:
        1. Explicit valid ?lang=<code> query parameter (shareable URLs/previews)
        2. Persisted valid session["lang"] selected by the visitor
        3. Default language ('en')
        """
        cached_bundle = getattr(g, "_smsi_i18n", None)
        if cached_bundle is not None:
            return cached_bundle

        supported = app.config["SUPPORTED_LANGUAGES"]
        default_lang = app.config["DEFAULT_LANGUAGE"]

        query_lang = request.args.get("lang", "").strip().lower()
        session_lang = str(session.get("lang", "")).strip().lower()

        if query_lang in supported:
            chosen_lang = query_lang
        elif session_lang in supported:
            chosen_lang = session_lang
        else:
            chosen_lang = default_lang

        bundle = get_translations(
            requested_lang=chosen_lang,
            supported_languages=supported,
            default_lang=default_lang,
        )
        g._smsi_i18n = bundle
        return bundle

    # --------------------------------------------------------------------------
    # TEMPLATE CONTEXT PROCESSOR
    # --------------------------------------------------------------------------
    @app.context_processor
    def inject_global_context():
        i18n_bundle = _get_request_i18n()
        survey_catalog = load_survey_v2_catalog()
        survey_v2_bundle = get_survey_v2_bundle(i18n_bundle["served_language"])

        toolbar_user = None
        toolbar_csrf_token = ""
        if request.blueprint != "community" and session.get(USER_SESSION_KEY):
            try:
                toolbar_user = get_current_community_user(get_database(), session)
            except (PyMongoError, ValueError):
                toolbar_user = None
            if toolbar_user is not None:
                toolbar_csrf_token = get_or_create_csrf_token(session)

        req_path = request.path or "/"
        is_sensitive_path = (
            req_path.startswith("/community/admin")
            or req_path.startswith("/community/auth/reset-password")
            or req_path.startswith("/api/")
            or request.endpoint == "static"
        )
        ga4_queued_events = []
        if not is_sensitive_path and "_ga4_events" in session:
            raw_events = session.pop("_ga4_events", None)
            if isinstance(raw_events, list):
                ga4_queued_events = [
                    ev for ev in raw_events if isinstance(ev, dict) and ev.get("name")
                ][:10]

        seo_origin = _resolve_seo_base_url(app.config)
        clean_path = req_path if req_path.startswith("/") else f"/{req_path}"
        canonical_url = (
            f"{seo_origin}{clean_path}" if seo_origin and not is_sensitive_path else ""
        )

        return {
            "app_name": app.config["APP_NAME"],
            "app_vision": app.config["VISION"],
            "app_mission": app.config["MISSION"],
            "supported_languages": app.config["SUPPORTED_LANGUAGES"],
            "current_lang": i18n_bundle["meta"],
            "is_translation_fallback": i18n_bundle["is_fallback"],
            "t": i18n_bundle["strings"],
            "js_i18n": i18n_bundle["strings"].get("js", {}),
            "survey_v2": survey_v2_bundle,
            "survey_v2_languages": survey_catalog.get("languages", []),
            "survey_opinion_max_len": OPINION_MAX_LENGTH,
            "server_utc_now": get_utc_iso_now(),
            "toolbar_user": toolbar_user,
            "toolbar_csrf_token": toolbar_csrf_token,
            "ga4_measurement_id": _normalize_ga4_id(app.config.get("GA4_MEASUREMENT_ID")),
            "ga4_queued_events": ga4_queued_events,
            "canonical_url": canonical_url,
        }

    # --------------------------------------------------------------------------
    # LANGUAGE PERSISTENCE ROUTE
    # --------------------------------------------------------------------------
    @app.route("/set-language", methods=["POST"])
    def set_language():
        """Persist validated user language preference in Flask's signed session cookie."""
        supported = app.config["SUPPORTED_LANGUAGES"]
        default_lang = app.config["DEFAULT_LANGUAGE"]
        requested = request.form.get("lang", "").strip().lower()
        session["lang"] = requested if requested in supported else default_lang

        target = _safe_internal_redirect_target(
            request.form.get("next", ""),
            fallback=url_for("home"),
        )
        return redirect(target, code=302)

    # --------------------------------------------------------------------------
    # PAGE ROUTES
    # --------------------------------------------------------------------------
    @app.route("/")
    def home():
        """Render global SMSI home page with featured Visual Learning Modules."""
        i18n_bundle = _get_request_i18n()
        lang = i18n_bundle["served_language"]
        t_strings = i18n_bundle["strings"]
        visual_modules = []
        additional_modules = []
        modules_db_error = None
        db_connected = False
        try:
            # summary_only=True fetches lightweight projected card summaries via shared cache
            visual_modules = list_visual_modules(language="en", summary_only=True)
            additional_modules = list_additional_modules(language="en", summary_only=True)
            db_connected = True
        except (PyMongoError, ValueError):
            modules_db_error = t_strings["errors"]["home_modules_db"]

        all_country_cards = list_countries(lang=lang)
        continent_options = list_continent_options(lang=lang)
        country_comparison = compare_countries("IN", "DE", lang=lang)

        return render_template(
            "index.html",
            education_levels=EDUCATION_LEVELS,
            waste_pillars=WASTE_PILLARS,
            global_countries=GLOBAL_COUNTRIES,
            country_cards=all_country_cards,
            continent_options=continent_options,
            country_filters={"q": "", "continent": "", "featured": True},
            country_comparison=country_comparison,
            discovery_filters=DISCOVERY_FILTERS,
            visual_modules=visual_modules,
            additional_modules=additional_modules,
            modules_db_error=modules_db_error,
            db_connected=db_connected,
            app_phase=app.config["APP_PHASE"],
        )

    @app.route("/education")
    def education_hub():
        """
        Render the Visual & Expanded Educational Learning Hub displaying:
        - 4 Core Visual Learning Modules
        - 6 Specialized Waste Stream Modules
        - Any additional foundational global modules (e.g., waste-reduction-fundamentals)
        """
        t_strings = _get_request_i18n()["strings"]
        visual_modules = []
        additional_modules = []
        other_modules = []
        db_error = None

        try:
            # Draw from the single cached/projected card query instead of 3 unprojected scans
            visual_modules = list_visual_modules(language="en", summary_only=True)
            additional_modules = list_additional_modules(language="en", summary_only=True)
            known_slugs = {item["slug"] for item in visual_modules + additional_modules}
            all_modules = list_all_published_global_modules(language="en", summary_only=True)
            other_modules = [
                item for item in all_modules if item["slug"] not in known_slugs
            ]
        except (PyMongoError, ValueError):
            db_error = t_strings["errors"]["education_hub_db"]

        return render_template(
            "education_hub.html",
            visual_modules=visual_modules,
            additional_modules=additional_modules,
            other_modules=other_modules,
            db_error=db_error,
        )

    @app.route("/education/<string:slug>")
    def education_module_detail(slug: str):
        """Render the expanded 21-section detail page for an educational module."""
        t_strings = _get_request_i18n()["strings"]
        try:
            module = get_visual_module_by_slug(slug=slug, language="en")
            all_mods = list_all_published_global_modules(language="en", summary_only=True)
            related_modules = [item for item in all_mods if item["slug"] != slug][:4]
        except (PyMongoError, ValueError):
            err_i18n = t_strings["pages"]["errors"]
            return (
                render_template(
                    "404.html",
                    error_title=err_i18n["db_unavailable_title"],
                    error_message=err_i18n["db_unavailable_message"],
                ),
                503,
            )

        if module is None:
            abort(404)

        # Fetch separated Level 2 country guides independently so a Level 2 lookup
        # error never blocks Level 1 scientific module content.
        country_guides = []
        try:
            country_guides = get_country_guides_for_category(
                category=module.get("category"),
                language="en",
            )
        except (PyMongoError, ValueError):
            country_guides = []

        return render_template(
            "education_module.html",
            module=module,
            related_modules=related_modules,
            country_guides=country_guides,
        )

    @app.route("/resources")
    def global_resources():
        """
        Render the Global Resource Directory (/resources) backed by MongoDB
        'global_resources', supporting search and filters for organization type,
        waste category, country, and official vs educational guidance.
        """
        t_strings = _get_request_i18n()["strings"]
        keyword = request.args.get("q", "").strip()
        resource_type = request.args.get("type", "").strip()
        category = request.args.get("category", "").strip()
        country = request.args.get("country", "").strip()
        guidance_kind = request.args.get("guidance", "").strip()

        resources = []
        facets = {
            "resource_types": [],
            "categories": [],
            "countries": [],
            "guidance_kinds": [],
        }
        db_error = None

        try:
            resources, facets = search_global_resources(
                keyword=keyword,
                resource_type=resource_type,
                category=category,
                country=country,
                guidance_kind=guidance_kind,
                i18n_strings=t_strings,
            )
        except (PyMongoError, ValueError):
            db_error = t_strings["errors"]["resources_db"]

        return render_template(
            "resources.html",
            resources=resources,
            facets=facets,
            filters={
                "q": keyword,
                "type": resource_type,
                "category": category,
                "country": country,
                "guidance": guidance_kind,
            },
            db_error=db_error,
        )

    @app.route("/solutions")
    def solutions_page():
        """Render the Waste Solutions overview linking to core modules & principles."""
        return render_template("solutions.html")

    @app.route("/waste-to-business")
    def waste_to_business():
        """Render SMSI's Waste to Business educational and opportunity knowledge hub."""
        lang = _get_request_i18n()["served_language"]
        keyword = request.args.get("q", "").strip()
        category = request.args.get("category", "").strip()
        difficulty = request.args.get("difficulty", "").strip()
        investment = request.args.get("investment", "").strip()

        categories = list_wtb_categories(lang=lang)
        facets = get_wtb_facets(lang=lang)
        opportunities = search_wtb_opportunities(
            keyword=keyword,
            category=category,
            difficulty=difficulty,
            investment=investment,
            lang=lang,
        )

        return render_template(
            "waste_to_business.html",
            categories=categories,
            facets=facets,
            opportunities=opportunities,
            filters={
                "q": keyword,
                "category": category,
                "difficulty": difficulty,
                "investment": investment,
            },
        )

    @app.route("/waste-to-business/<string:opportunity_id>")
    def waste_to_business_detail(opportunity_id: str):
        """Render the structured 16-section Waste to Business detail guide."""
        lang = _get_request_i18n()["served_language"]
        opp = get_wtb_opportunity_by_id(opportunity_id, lang=lang)
        if opp is None:
            abort(404)
        return render_template("waste_to_business_detail.html", opp=opp)

    @app.route("/countries")
    def countries_directory():
        """Render the compact Global Waste Management directory and Compare Countries view."""
        lang = _get_request_i18n()["served_language"]
        q = request.args.get("q", "").strip()
        continent = request.args.get("continent", "").strip().lower()
        featured_raw = request.args.get("featured", "").strip().lower()
        featured_only = featured_raw in ("1", "true", "yes", "on")
        code_a = request.args.get("a", "IN").strip()
        code_b = request.args.get("b", "DE").strip()

        all_country_cards = list_countries(lang=lang)
        filtered_cards = list_countries(
            lang=lang,
            q=q,
            continent=continent,
            featured_only=featured_only,
        )
        continent_options = list_continent_options(lang=lang)
        country_comparison = compare_countries(code_a, code_b, lang=lang)

        return render_template(
            "countries.html",
            country_cards=filtered_cards,
            all_country_cards=all_country_cards,
            continent_options=continent_options,
            country_filters={
                "q": q,
                "continent": continent,
                "featured": featured_only,
            },
            country_comparison=country_comparison,
        )

    @app.route("/countries/<string:identifier>")
    def country_detail(identifier: str):
        """Render a compact 6-section Country Waste Management detail page."""
        lang = _get_request_i18n()["served_language"]
        country = get_country_detail(identifier, lang=lang)
        if country is None:
            abort(404)

        all_country_cards = list_countries(lang=lang)
        peer_code = "DE" if country["code"] != "DE" else "IN"
        return render_template(
            "country_detail.html",
            country=country,
            all_country_cards=all_country_cards,
            peer_code=peer_code,
        )

    @app.route("/robots.txt", methods=["GET"])
    def robots_txt():
        """Serve search crawler directives protecting private auth, admin, and API routes."""
        seo_origin = _resolve_seo_base_url(app.config)
        lines = [
            "User-agent: *",
            "Allow: /",
            "Disallow: /community/admin",
            "Disallow: /community/auth/",
            "Disallow: /api/",
            "Disallow: /set-language",
        ]
        if seo_origin:
            lines.append(f"Sitemap: {seo_origin}/sitemap.xml")
        resp = Response("\n".join(lines) + "\n", mimetype="text/plain; charset=utf-8")
        resp.headers["Cache-Control"] = "public, max-age=3600"
        return resp

    @app.route("/sitemap.xml", methods=["GET"])
    def sitemap_xml():
        """Serve clean XML sitemap of public knowledge, resource, country, WTB, and Community URLs."""
        seo_origin = _resolve_seo_base_url(app.config) or "https://smsi.onrender.com"
        urls: list[tuple[str, str]] = [
            (url_for("home"), "weekly"),
            (url_for("education_hub"), "weekly"),
            (url_for("waste_to_business"), "weekly"),
            (url_for("global_resources"), "weekly"),
            (url_for("countries_directory"), "weekly"),
            (url_for("community.feed"), "daily"),
            (url_for("solutions_page"), "monthly"),
            (url_for("about_page"), "monthly"),
            (url_for("contact_page"), "monthly"),
            (url_for("contribute_page"), "monthly"),
            (url_for("guidelines_page"), "monthly"),
            (url_for("legal_page"), "monthly"),
        ]
        seen_paths: set[str] = {p for p, _ in urls}

        for mod_slug in list(VISUAL_MODULE_ORDER) + list(ADDITIONAL_MODULE_ORDER) + [
            m["slug"] for m in SAMPLE_GLOBAL_MODULES
        ]:
            p = url_for("education_module_detail", slug=mod_slug)
            if p not in seen_paths:
                seen_paths.add(p)
                urls.append((p, "monthly"))

        for opp in search_wtb_opportunities(lang="en"):
            p = url_for("waste_to_business_detail", opportunity_id=opp["id"])
            if p not in seen_paths:
                seen_paths.add(p)
                urls.append((p, "monthly"))

        for country in list_countries(lang="en"):
            p = url_for("country_detail", identifier=country["slug"])
            if p not in seen_paths:
                seen_paths.add(p)
                urls.append((p, "monthly"))

        try:
            db = get_database()
            approved_posts = list(
                db[COMMUNITY_POSTS_COLLECTION]
                .find({"moderation_status": "approved"}, {"_id": 1})
                .sort([("created_at", -1)])
                .limit(50)
            )
            for doc in approved_posts:
                p = url_for("community.post_detail", post_id=str(doc["_id"]))
                if p not in seen_paths:
                    seen_paths.add(p)
                    urls.append((p, "weekly"))
        except (PyMongoError, ValueError):
            pass

        xml_items = [
            f"  <url><loc>{xml_escape(seo_origin + path)}</loc><changefreq>{freq}</changefreq></url>"
            for path, freq in urls
        ]
        xml_body = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(xml_items)
            + "\n</urlset>\n"
        )
        resp = Response(xml_body, mimetype="application/xml; charset=utf-8")
        resp.headers["Cache-Control"] = "public, max-age=1800"
        return resp

    @app.route("/about")
    def about_page():
        """Render SMSI's Mission, Vision, and About Us page."""
        return render_template("about.html")

    @app.route("/contact")
    def contact_page():
        """Render transparent contact status page without invented addresses or emails."""
        return render_template("contact.html")

    @app.route("/contribute")
    def contribute_page():
        """Render how community contributions and multilingual reviews work on SMSI."""
        return render_template("contribute.html")

    @app.route("/guidelines")
    def guidelines_page():
        """Render Community Guidelines (privacy-first locations, citations, moderation)."""
        return render_template("guidelines.html")

    @app.route("/legal")
    def legal_page():
        """Render Privacy Policy, Terms, Content Disclaimer, Accessibility, and Attribution."""
        return render_template("legal.html")

    @app.errorhandler(403)
    def access_forbidden(_error):
        """Render a friendly localized 403 page for invalid CSRF or forbidden access."""
        c_err = _get_request_i18n()["strings"]["community"]["errors"]
        return (
            render_template(
                "404.html",
                error_title=c_err["forbidden_title"],
                error_message=c_err["forbidden_message"],
            ),
            403,
        )

    @app.errorhandler(404)
    def page_not_found(_error):
        """Render a friendly localized 404 page."""
        err_i18n = _get_request_i18n()["strings"]["pages"]["errors"]
        return (
            render_template(
                "404.html",
                error_title=err_i18n["not_found_title"],
                error_message=err_i18n["not_found_message"],
            ),
            404,
        )

    @app.errorhandler(413)
    def payload_too_large(_error):
        """Render a clear localized 413 error when uploaded files exceed request caps."""
        c_err = _get_request_i18n()["strings"]["community"]["errors"]
        return (
            render_template(
                "404.html",
                error_title=c_err["payload_too_large_title"],
                error_message=c_err["image_too_large"],
            ),
            413,
        )

    app.register_blueprint(community_bp)

    # --------------------------------------------------------------------------
    # JSON API ROUTES
    # --------------------------------------------------------------------------
    @app.route("/api/health", methods=["GET"])
    def api_health():
        """Health-check returning UTC timestamp, languages, and live DB status."""
        languages = app.config["SUPPORTED_LANGUAGES"]
        live_langs = [code for code, info in languages.items() if info["status"] == "live"]
        planned_langs = [code for code, info in languages.items() if info["status"] == "planned"]
        db_status = test_database_connection()

        return jsonify(
            {
                "status": "ok",
                "service": app.config["APP_NAME"],
                "phase": app.config["APP_PHASE"],
                "timezone_standard": app.config["TIMEZONE_STANDARD"],
                "utc_timestamp": get_utc_iso_now(),
                "languages": {
                    "live": live_langs,
                    "planned": planned_langs,
                },
                "countries_in_starter_catalog": len(GLOBAL_COUNTRIES),
                "database_connected": db_status["connected"],
                "database_name": db_status["database"],
                "database_ping_ms": db_status["latency_ms"],
                "database_note": db_status["message"],
            }
        ), 200

    @app.route("/api/i18n/<string:lang_code>", methods=["GET"])
    def api_translations(lang_code: str):
        """Return translation bundle and review status."""
        if lang_code.lower() not in app.config["SUPPORTED_LANGUAGES"]:
            return (
                jsonify(
                    {
                        "error": "Unsupported language code",
                        "requested_language": lang_code,
                        "supported_codes": list(app.config["SUPPORTED_LANGUAGES"].keys()),
                    }
                ),
                404,
            )

        bundle = get_translations(
            requested_lang=lang_code,
            supported_languages=app.config["SUPPORTED_LANGUAGES"],
            default_lang=app.config["DEFAULT_LANGUAGE"],
        )
        return jsonify(bundle), 200

    @app.route("/api/catalog", methods=["GET"])
    def api_catalog():
        """Return SMSI's global reference catalog as structured JSON."""
        return (
            jsonify(
                {
                    "education_levels": EDUCATION_LEVELS,
                    "waste_pillars": WASTE_PILLARS,
                    "countries": GLOBAL_COUNTRIES,
                    "discovery_filters": DISCOVERY_FILTERS,
                }
            ),
            200,
        )

    @app.route("/api/education/modules", methods=["GET"])
    def api_list_education_modules():
        """
        Return educational modules as JSON.
        Defaults to the 4 core visual modules; pass ?scope=all for all 11 modules
        or ?scope=specialized for the 6 additional topic modules.
        """
        category = request.args.get("category")
        scope = request.args.get("scope", "core").strip().lower()
        try:
            if scope == "all":
                modules = list_all_published_global_modules(language="en", category=category)
            elif scope == "specialized":
                modules = list_additional_modules(language="en", category=category)
            else:
                modules = list_visual_modules(language="en", category=category)
        except (PyMongoError, ValueError):
            return jsonify({"error": "Failed to query educational modules from database."}), 503

        return jsonify({"count": len(modules), "scope": scope, "modules": modules}), 200

    @app.route("/api/education/modules/<string:slug>", methods=["GET"])
    def api_get_education_module(slug: str):
        """Return one published educational module by slug as JSON."""
        try:
            module = get_visual_module_by_slug(slug=slug, language="en")
        except (PyMongoError, ValueError):
            return jsonify({"error": "Failed to query educational module from database."}), 503

        if module is None:
            return jsonify({"error": "Educational module not found", "slug": slug}), 404

        return jsonify({"module": module}), 200

    @app.route("/api/resources", methods=["GET"])
    def api_list_resources():
        """Return filtered official resources from MongoDB 'global_resources'."""
        t_strings = _get_request_i18n()["strings"]
        keyword = request.args.get("q", "").strip()
        resource_type = request.args.get("type", "").strip()
        category = request.args.get("category", "").strip()
        country = request.args.get("country", "").strip()
        guidance_kind = request.args.get("guidance", "").strip()

        try:
            resources, facets = search_global_resources(
                keyword=keyword,
                resource_type=resource_type,
                category=category,
                country=country,
                guidance_kind=guidance_kind,
                i18n_strings=t_strings,
            )
        except (PyMongoError, ValueError):
            return jsonify({"error": "Failed to query global resources from database."}), 503

        return (
            jsonify({"count": len(resources), "resources": resources, "facets": facets}),
            200,
        )

    @app.route("/api/waste-to-business", methods=["GET"])
    def api_waste_to_business():
        """Return localized Waste to Business categories and filtered opportunities as JSON."""
        lang = _get_request_i18n()["served_language"]
        keyword = request.args.get("q", "").strip()
        category = request.args.get("category", "").strip()
        difficulty = request.args.get("difficulty", "").strip()
        investment = request.args.get("investment", "").strip()

        categories = list_wtb_categories(lang=lang)
        facets = get_wtb_facets(lang=lang)
        opportunities = search_wtb_opportunities(
            keyword=keyword,
            category=category,
            difficulty=difficulty,
            investment=investment,
            lang=lang,
        )
        return (
            jsonify(
                {
                    "count": len(opportunities),
                    "language": lang,
                    "categories": categories,
                    "opportunities": opportunities,
                    "facets": facets,
                }
            ),
            200,
        )

    @app.route("/api/waste-to-business/<string:opportunity_id>", methods=["GET"])
    def api_waste_to_business_detail(opportunity_id: str):
        """Return a single Waste to Business opportunity detail object as JSON."""
        lang = _get_request_i18n()["served_language"]
        opp = get_wtb_opportunity_by_id(opportunity_id, lang=lang)
        if opp is None:
            return (
                jsonify(
                    {
                        "error": "Waste to Business opportunity not found",
                        "opportunity_id": opportunity_id,
                    }
                ),
                404,
            )
        return jsonify({"language": lang, "opportunity": opp}), 200

    @app.route("/api/countries", methods=["GET"])
    def api_list_countries():
        """Return filtered global country waste-management cards as JSON."""
        lang = _get_request_i18n()["served_language"]
        q = request.args.get("q", "").strip()
        continent = request.args.get("continent", "").strip().lower()
        featured_raw = request.args.get("featured", "").strip().lower()
        featured_only = featured_raw in ("1", "true", "yes", "on")

        countries = list_countries(
            lang=lang,
            q=q,
            continent=continent,
            featured_only=featured_only,
        )
        return (
            jsonify(
                {
                    "count": len(countries),
                    "language": lang,
                    "continents": list_continent_options(lang=lang),
                    "countries": countries,
                }
            ),
            200,
        )

    @app.route("/api/countries/compare", methods=["GET"])
    def api_compare_countries():
        """Return a 5-dimension comparison between two selected countries."""
        lang = _get_request_i18n()["served_language"]
        code_a = request.args.get("a", "IN").strip()
        code_b = request.args.get("b", "DE").strip()
        comparison = compare_countries(code_a, code_b, lang=lang)
        return jsonify({"language": lang, **comparison}), 200

    @app.route("/api/countries/<string:identifier>", methods=["GET"])
    def api_get_country_detail(identifier: str):
        """Return a single compact 6-section country profile as JSON."""
        lang = _get_request_i18n()["served_language"]
        country = get_country_detail(identifier, lang=lang)
        if country is None:
            return (
                jsonify(
                    {
                        "error": "Country profile not found",
                        "identifier": identifier,
                    }
                ),
                404,
            )
        return jsonify({"language": lang, "country": country}), 200

    @app.route("/api/survey/responses", methods=["POST"])
    def api_submit_survey_response():
        """
        Validate and forward one anonymous 5-step waste awareness survey
        response to server-side Google Sheets storage.

        Returns HTTP 503 if Google Sheets credentials are not yet configured,
        never falling back to fake success or MongoDB storage.
        """
        t_strings = _get_request_i18n()["strings"]
        payload = request.get_json(silent=True)
        requested_lang = (
            str(payload.get("language", "")).strip().lower()
            if isinstance(payload, dict)
            else ""
        )
        survey_bundle = (
            get_survey_v2_bundle(requested_lang)
            if requested_lang in SURVEY_V2_SUPPORTED_LANGUAGES
            else None
        )

        try:
            result = submit_anonymous_survey(
                payload=payload,
                supported_languages=app.config["SUPPORTED_LANGUAGES"],
                app_config=app.config,
            )
            return jsonify(result), 201
        except SurveyValidationError as exc:
            return (
                jsonify(
                    {
                        "status": "invalid",
                        "storage": "google_sheets",
                        "retryable": False,
                        "error": str(exc),
                    }
                ),
                400,
            )
        except SurveyDuplicateError:
            dup_msg = (
                survey_bundle.get("duplicate_notice")
                if survey_bundle
                else t_strings["errors"]["survey_duplicate_submission"]
            )
            return (
                jsonify(
                    {
                        "status": "duplicate",
                        "duplicate": True,
                        "storage": "google_sheets",
                        "anonymous": True,
                        "retryable": False,
                        "error": dup_msg,
                    }
                ),
                409,
            )
        except GoogleSheetsUnavailableError as exc:
            if survey_bundle:
                err_msg = (
                    survey_bundle.get("temporary_error")
                    if exc.retryable
                    else survey_bundle.get("storage_unavailable")
                )
            else:
                error_key = (
                    "survey_sheets_temporary"
                    if exc.retryable
                    else "survey_sheets_unavailable"
                )
                err_msg = t_strings["errors"][error_key]
            return (
                jsonify(
                    {
                        "status": "unavailable",
                        "storage": "google_sheets",
                        "retryable": exc.retryable,
                        "error": err_msg,
                    }
                ),
                503,
            )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=app.config["PORT"], debug=app.config["DEBUG"])
