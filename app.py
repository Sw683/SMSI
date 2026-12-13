"""
app.py - Main Flask application entry point for SMSI (Phase 2 - Step 3.5).

Serves:
- Home page (/) with links to visual modules and global catalog
- Visual & Expanded Educational System (/education, /education/<slug>)
- Global Resource Directory (/resources, /api/resources)
- Informational & Legal pages (/solutions, /about, /contact, /contribute, /guidelines, /legal)
- Health, i18n, catalog, and education JSON APIs
"""

import os
from datetime import datetime, timezone
from flask import Flask, abort, jsonify, render_template, request
from pymongo.errors import PyMongoError
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from data.global_catalog import (
    DISCOVERY_FILTERS,
    EDUCATION_LEVELS,
    GLOBAL_COUNTRIES,
    WASTE_PILLARS,
)
from db.connection import test_database_connection
from i18n.loader import get_translations
from services.education_service import (
    get_visual_module_by_slug,
    list_additional_modules,
    list_all_published_global_modules,
    list_visual_modules,
)
from services.resource_service import search_global_resources


def get_utc_iso_now() -> str:
    """Return current UTC time formatted as ISO-8601 string ending in 'Z'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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

    # --------------------------------------------------------------------------
    # TEMPLATE CONTEXT PROCESSOR
    # --------------------------------------------------------------------------
    @app.context_processor
    def inject_global_context():
        requested_lang = request.args.get("lang", app.config["DEFAULT_LANGUAGE"])
        i18n_bundle = get_translations(
            requested_lang=requested_lang,
            supported_languages=app.config["SUPPORTED_LANGUAGES"],
            default_lang=app.config["DEFAULT_LANGUAGE"],
        )

        return {
            "app_name": app.config["APP_NAME"],
            "app_vision": app.config["VISION"],
            "app_mission": app.config["MISSION"],
            "supported_languages": app.config["SUPPORTED_LANGUAGES"],
            "current_lang": i18n_bundle["meta"],
            "is_translation_fallback": i18n_bundle["is_fallback"],
            "t": i18n_bundle["strings"],
            "server_utc_now": get_utc_iso_now(),
        }

    # --------------------------------------------------------------------------
    # PAGE ROUTES
    # --------------------------------------------------------------------------
    @app.route("/")
    def home():
        """Render global SMSI home page with featured Visual Learning Modules."""
        visual_modules = []
        additional_modules = []
        modules_db_error = None
        try:
            visual_modules = list_visual_modules(language="en")
            additional_modules = list_additional_modules(language="en")
        except (PyMongoError, ValueError):
            modules_db_error = (
                "Visual modules could not be loaded from MongoDB right now. "
                "Visit /api/health for database diagnostics."
            )

        return render_template(
            "index.html",
            education_levels=EDUCATION_LEVELS,
            waste_pillars=WASTE_PILLARS,
            global_countries=GLOBAL_COUNTRIES,
            discovery_filters=DISCOVERY_FILTERS,
            visual_modules=visual_modules,
            additional_modules=additional_modules,
            modules_db_error=modules_db_error,
        )

    @app.route("/education")
    def education_hub():
        """
        Render the Visual & Expanded Educational Learning Hub displaying:
        - 4 Core Visual Learning Modules
        - 6 Specialized Waste Stream Modules
        - Any additional foundational global modules (e.g., waste-reduction-fundamentals)
        """
        visual_modules = []
        additional_modules = []
        other_modules = []
        db_error = None

        try:
            visual_modules = list_visual_modules(language="en")
            additional_modules = list_additional_modules(language="en")
            known_slugs = {item["slug"] for item in visual_modules + additional_modules}
            all_modules = list_all_published_global_modules(language="en")
            other_modules = [
                item for item in all_modules if item["slug"] not in known_slugs
            ]
        except (PyMongoError, ValueError):
            db_error = "Could not fetch educational modules from MongoDB Atlas."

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
        try:
            module = get_visual_module_by_slug(slug=slug, language="en")
            all_mods = list_all_published_global_modules(language="en")
            related_modules = [item for item in all_mods if item["slug"] != slug][:4]
        except (PyMongoError, ValueError):
            return (
                render_template(
                    "404.html",
                    error_title="Database Connection Unavailable",
                    error_message="We could not connect to MongoDB Atlas to load this learning module.",
                ),
                503,
            )

        if module is None:
            abort(404)

        return render_template(
            "education_module.html",
            module=module,
            related_modules=related_modules,
        )

    @app.route("/resources")
    def global_resources():
        """
        Render the Global Resource Directory (/resources) backed by MongoDB
        'global_resources', supporting search and filters for organization type,
        waste category, country, and official vs educational guidance.
        """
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
            )
        except (PyMongoError, ValueError):
            db_error = "Could not load Global Resource Directory from MongoDB Atlas."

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

    @app.errorhandler(404)
    def page_not_found(_error):
        """Render a friendly 404 page."""
        return (
            render_template(
                "404.html",
                error_title="Page Not Found",
                error_message="The requested topic or URL does not exist or is not published yet.",
            ),
            404,
        )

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
                "phase": "2.3.5",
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
            )
        except (PyMongoError, ValueError):
            return jsonify({"error": "Failed to query global resources from database."}), 503

        return (
            jsonify({"count": len(resources), "resources": resources, "facets": facets}),
            200,
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=app.config["PORT"], debug=app.config["DEBUG"])
