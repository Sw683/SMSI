# SMSI Development Log

Project: **SMSI — Global Environmental Education & Waste-Management Community Platform**
Vision: *"Connecting People Worldwide to Share Knowledge and Build a Cleaner Planet."*
Mission: *"One Planet. Shared Responsibility. Cleaner Future."*

---

## Completed Phases

### Phase 1: Global Project Foundation, Flask Architecture & Multilingual-Ready Landing Page
- **Status**: Completed (5/5 Phase 1 tests passing)

### Phase 2 – Step 1: Reusable MongoDB Atlas Connection Module
- **Status**: Completed (live Atlas ping verified; 12/12 tests passing)
- **Features Implemented**:
  - Created `db/` package (`db/__init__.py`, `db/connection.py`) using `PyMongo` `MongoClient` with `python-dotenv` `.env` loading, explicit connection/server-selection/socket timeouts, UTC `tz_aware=True`, singleton client pooling, credential masking (`_sanitize_error_message`), placeholder/bracket validation, and admin `ping` verification.
  - Updated `requirements.txt` with `pymongo==4.20.3` and `dnspython==2.9.2`.
  - Updated `/api/health` in `app.py` to report live database ping status without exposing any URI or credentials.
  - Added `tests/test_phase2_connection.py` covering missing URI, placeholder URI, angle-bracket password, credential masking, client pooling, and live Atlas ping.

### Phase 2 – Step 2: Educational Database Foundation (Schemas, Indexes & Seed Data)
- **Status**: Completed (23/23 tests passing across Phase 1, Phase 2 Step 1, and Phase 2 Step 2)
- **Features Implemented**:
  - Created `db/schemas.py` defining `global_knowledge_modules` (Level 1 universal education) and `country_waste_guides` (Level 2 country-specific municipal disposal guidance), Python validation builders, MongoDB `$jsonSchema` strict validators, and index definitions (`uq_global_module_slug`, `uq_country_guide_country_lang`, `uq_country_guide_slug`, plus category/language/status/region query indexes).
  - Created `db/seed_data.py` with 3 universal modules (`waste-reduction`, `composting`, `ewaste-management`) and 4 country guides (`IN`, `DE`, `JP`, `KE`).
  - Created `db/init_db.py` (`initialize_educational_database`) using non-destructive collection creation/verification, idempotent `create_index`, and `$setOnInsert` upserts so repeated runs never duplicate or delete data.
  - Added `tests/test_phase2_education_db.py` with Python schema unit tests, mocked PyMongo tests, and non-destructive live Atlas verification tests.

### Phase 2 – Step 3: Visual Educational Learning System
- **Status**: Completed (33/33 tests passing across Phase 1, Phase 2 Step 1, Step 2, and Step 3)
- **Features Implemented**:
  - Created 4 original, accessible, SMSI-attributed SVG infographics in `static/images/diagrams/` (`plastic-waste-lifecycle.svg`, `ewaste-recovery-flow.svg`, `organic-composting-cycle.svg`, `hazardous-waste-containment.svg`).
  - Extended `db/schemas.py` with image metadata validation (`image_url`, `alt_text`, `caption`, `source_url`, `license`, `media_status`), video metadata validation (`video_url`, `title`, `source`, `duration`, `media_status`), tutorial steps, 5R hierarchy guidance (`reduce`, `reuse`, `repair`, `recycle`, `disposal`), and interactive quiz schema.
  - Created `db/visual_modules_data.py` with complete educational content for **Plastic Waste**, **E-Waste**, **Organic Waste**, and **Hazardous Waste**, keeping real photo and video slots cleanly marked `pending_verified_media` (no fake URLs).
  - Added `ensure_visual_learning_modules()` to `db/init_db.py` (inserted `plastic-waste-management` and `hazardous-waste-management` into `global_knowledge_modules` on Atlas, preserving `waste-reduction-fundamentals`, `composting-organic-waste`, and `electronic-waste-safety` intact).
  - Created `services/education_service.py` querying `global_knowledge_modules` from MongoDB Atlas and hydrating visual payloads seamlessly even before `collMod` runs.
  - Added `/education`, `/education/<slug>`, `/api/education/modules`, `/api/education/modules/<slug>`, homepage module preview cards, header `Visual Modules` link, responsive CSS (`static/css/styles.css`), and interactive JS quiz grading (`static/js/main.js`).

### Phase 2 – Step 3.5: Global Resource Directory, Expanded 21-Section Knowledge Base & Professional Footer
- **Status**: Completed (40/40 tests passing across Phase 1 and Phase 2)
- **Features Implemented**:
  - Created 6 additional original SMSI CC BY 4.0 SVG infographics (`solid-municipal-waste-flow.svg`, `biomedical-waste-safety.svg`, `construction-demolition-recovery.svg`, `agricultural-waste-cycle.svg`, `battery-waste-safety.svg`, `industrial-waste-flow.svg`) in `static/images/diagrams/`.
  - Expanded all 4 existing core modules (`Plastic Waste`, `E-Waste`, `Organic Waste`, `Hazardous Waste`) in `db/visual_modules_data.py` and added 6 specialized modules (`Solid Municipal Waste`, `Biomedical Waste`, `Construction and Demolition Waste`, `Agricultural Waste`, `Battery Waste`, `Industrial Waste`) in `db/additional_modules_data.py`—each with 21 structured sections, cited statistics with years and verified URLs, case studies, misconceptions, FAQs, glossaries, 5R hierarchies, tutorials, and interactive quizzes.
  - Created `global_resources` MongoDB collection, strict `$jsonSchema` validator, indexes, and 26 verified official resources in `db/resources_data.py`, `db/init_db.py`, and `services/resource_service.py` (all external URLs checked live returning HTTP 200 OK on `2026-12-13`, with broken `www.`/404 paths fixed or excluded).
  - Built `/resources` searchable/filterable Global Resource Directory + `/api/resources` JSON endpoint + progressive JS live filtering (`initResourceDirectoryFilter()`).
  - Built the responsive 7-section Professional Global Footer in `templates/base.html` and live internal routes `/solutions`, `/about`, `/contact`, `/contribute`, `/guidelines`, `/legal` (without inventing contact details or organizations).

### Production Hosting Preparation (Render)
- **Status**: Completed (44/44 tests passing across all suites)
- **Features Implemented**:
  - Inspected Git state (`D:\SMSI` not yet initialized as a Git repo; no remote configured) and verified static/template asset paths contain zero hardcoded `localhost` or `127.0.0.1` URLs.
  - Added `gunicorn==27.0.1` to `requirements.txt` for production WSGI hosting on Render.
  - Hardened `config.py` (`DEBUG` defaults to `False` when unset; added `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SAMESITE`, `SESSION_COOKIE_SECURE` env support) and added Werkzeug `ProxyFix` + Render `SECRET_KEY` check in `app.py`.
  - Created `render.yaml` Blueprint (`gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`, `/api/health` check, `PYTHON_VERSION=3.14.3`, `sync: false` for `MONGO_URI`).
  - Created `DEPLOYMENT.md` covering Git/GitHub initialization, Render Blueprint/manual setup, MongoDB Atlas Network Access options, and post-deploy verification.
  - Added `tests/test_production_config.py` verifying fail-safe debug defaults, `RENDER=true` secret validation, `ProxyFix` HTTPS handling, and zero leaked secrets.

### Anonymous 5-Step Waste Awareness Survey Popup (Google Sheets Storage Architecture)
- **Status**: Completed locally (pending Google Sheets server credentials configuration; never saves survey responses to MongoDB)
- **Features Implemented**:
  - Created `templates/partials/waste_survey_modal.html`, `static/js/survey.js` (dynamically imported from `static/js/main.js` to keep `<head>` at a single deferred `<script>`), and White + Forest Green responsive CSS in `static/css/styles.css`.
  - Built 5 globally neutral multiple-choice questions, 4 neutral material category cards, anonymous & voluntary privacy notice, Skip / Close / Previous / Next / Submit flow, `localStorage` state persistence (`smsi_waste_survey_v1`), focus trapping, `Escape` dismissal, and footer reopen control (`#open-waste-survey-btn`).
  - Added complete English (`i18n/en.json`) and Hindi (`i18n/hi.json`) translations maintaining 100% key parity.
  - Created `services/survey_service.py` and `POST /api/survey/responses` targeting server-side Google Sheets storage only (`HTTP 503` honest unavailable error until server Google Sheets credentials and client adapter are enabled; strict rejection of PII fields with `HTTP 400`).
  - Added `tests/test_waste_awareness_survey.py`.

### Education Hub Compact Card & Information Architecture Optimization
- **Status**: Completed locally
- **Features Implemented**:
  - Created `templates/partials/education_card.html` displaying strictly preview SVG/image, title, concise `<= 20`-word summary (`catalog.modules.*.card_summary` in `i18n/en.json` & `i18n/hi.json`), lesson & quiz counts, and `"Explore Module"` link across both `/` and `/education`.
  - Optimized `services/education_service.py` and `app.py` with `CARD_PROJECTION`, `COUNTRY_GUIDE_SUMMARY_PROJECTION`, shared in-memory TTL caches (`_CARD_DOCS_CACHE`, `_COUNTRY_GUIDES_CACHE`), and separated Section 10 Level 2 `country_waste_guides` lookups (`IN`, `DE`, `JP`, `KE`).
  - Reorganized `templates/education_module.html` into 14 structured sections preserving 100% of existing content across all 11 modules without inventing missing regulations.
  - Added compact `.edu-card`, `.module-section-kicker`, and `.country-guide-detail-card` styles in `static/css/styles.css`.
  - Added `tests/test_education_hub_optimization.py`.

### Google Sheets Survey Integration & Multilingual Survey V2
- **Status**: Google Sheets API v4 integration (`41c0ee7`) and Survey V2 (`d670585`) released on `master`
- **Features Implemented**:
  - Implemented server-side Google Sheets API v4 append client in `services/survey_service.py` (`google-auth==2.63.7`, `requests==2.34.2`) with bounded retries, confirmed row-write verification (`updatedRows >= 1`), and thread-safe + remote Column `I` duplicate protection.
  - Created `GOOGLE_SHEETS_SETUP.md`, updated `render.yaml`, `.gitignore`, `.env.example`, `requirements.txt`, `config.py`, and `DEPLOYMENT.md`.
  - Upgraded the survey to **Survey V2** (`static/data/survey_v2.json`, `templates/partials/waste_survey_modal.html`, `static/js/survey.js`, `static/css/styles.css`, `services/survey_service.py`, `app.py`) featuring:
    - Mandatory **Language Selection First** screen (`English (en)`, `हिन्दी (hi)`, `Hinglish (hinglish)`) with live in-modal language switching that preserves selected answers and entered text.
    - Five unbiased waste-awareness questions (`v2_q1_household_segregation` through `v2_q5_reuse_recycle_frequency`), optional **"Your Opinion Matters"** open-ended fields (`<= 500` chars with live counters and privacy reminders), interactive **Review** screen with Edit shortcuts, retry recovery preserving all inputs, and additive Google Sheets Columns `J:Q` preserving legacy V1 Columns `A:I`.
  - Expanded `tests/test_waste_awareness_survey.py` to cover V1 + V2 multilingual parity, validation, character limits, PII rejection, additive `J1:Q1` header extension, duplicates, and retry behavior.

### Waste to Business ("Turn Waste Into Opportunity.") Knowledge Hub & Business Estimator
- **Status**: Completed locally (pending user review; not committed or pushed)
- **Features Implemented**:
  - Created 28 original, SMSI `CC BY 4.0` accessible SVG illustrations in `static/images/waste-to-business/` (`wtb-hero-circular.svg`, 7 `cat-*.svg`, and 20 `opp-*.svg`).
  - Built structured bilingual (`en` + `hi`) catalog modules `data/wtb_catalog.py`, `data/wtb_opportunities_bio.py`, and `data/wtb_opportunities_dry.py` covering **7 waste categories** (`Organic`, `Paper and Cardboard`, `Textile and Clothing`, `Plastic`, `Glass and Metal`, `Agricultural and Natural`, and `E-waste & Special-care` educational/authorized collection only) and **20 detailed opportunities** with zero fabricated price guarantees or profit claims.
  - Built `services/waste_to_business_service.py` providing validation (`validate_wtb_catalog`), multi-facet search/filtering (`search_wtb_opportunities`), detail lookup (`get_wtb_opportunity_by_id`), and user-input-only calculation logic (`calculate_business_estimate`).
  - Added `/waste-to-business`, `/waste-to-business/<opportunity_id>`, `/api/waste-to-business`, and `/api/waste-to-business/<opportunity_id>` in `app.py`, plus header and footer quick-nav links in `templates/base.html`.
  - Created `templates/waste_to_business.html`, `templates/waste_to_business_detail.html` (16 structured sections with point-first readability and expandable `<details>`), and `templates/partials/wtb_calculator.html`.
  - Added progressive `AbortController` search filtering (`initWtbDirectoryFilter()`) and accessible estimator validation (`initWtbCalculator()`) in `static/js/main.js` reading translations from `<body data-i18n>` (`tJs`), styled via `.wtb-*` White + Forest Green components in `static/css/styles.css`.
  - Added `tests/test_waste_to_business.py` covering routes, SVG assets, 7 categories, 20 detail pages (16 sections each), search/filtering, E-Waste CPCB safety & pending-video states, calculator math/errors, and bilingual EN/HI support.
  - **Direct YouTube Links Audit & UI Upgrade**: Audited all 20 opportunities across 7 categories, expanded oEmbed-verified YouTube coverage from 24 to 30 curated videos (19/20 opportunities with live-verified working URLs; `agri-residue-pressed-boards-briquettes` intentionally kept at honest `"Verified Video Tutorial Pending Curation"` state), updated `templates/waste_to_business_detail.html`, `static/css/styles.css`, and `i18n/en.json` / `i18n/hi.json` so every verified tutorial renders a clickable title link, visible `"Watch on YouTube"` (`"YouTube पर देखें"`) button with external-link SVG icon, `target="_blank" rel="noopener noreferrer"`, screen-reader new-tab notice, keyboard `:focus-visible` styling, and mobile full-width button layout.

### Education Hub Media Completion Project (`2026-12-17`)
- **Status**: Completed locally (pending user review; not committed or pushed)
- **Features Implemented**:
  - Audited all **11 published SMSI Education Hub modules** (`waste-reduction-fundamentals` + 4 core visual + 6 specialized modules) and inspected downloaded open-license assets visually to reject non-photographic graphics and mismatched frames.
  - Curated **44 unique, locally hosted Wikimedia Commons 960px thumbnails** (`Public domain`, `CC0`, `CC BY`, `CC BY-SA`) under `static/images/education/<module>/` covering all 11 primary module galleries plus **29 verified step-by-step tutorial photos** (`11` genuinely unsourced tutorial steps intentionally preserved as `"Step Photo Pending Verification"`).
  - Curated and live-verified via YouTube oEmbed & watch metadata **11 unique educational videos** (all `playable=True`, safe `https://www.youtube-nocookie.com/embed/...` embeds, exact durations, language codes, summaries, and `target="_blank" rel="noopener noreferrer"` `"Watch Video"` buttons).
  - Created `data/education_media_catalog.py` and integrated `_apply_education_media_catalog()` in `services/education_service.py` while keeping Phase 0 raw schema validators and MongoDB Atlas collections untouched.
  - Updated `templates/education_module.html`, `static/css/styles.css`, `i18n/en.json`, `i18n/hi.json`, `tests/test_phase2_visual_modules.py`, and `tests/test_education_media_completion.py`.

### Compact Global Waste Management Section (`2026-12-17`)
- **Status**: Completed locally (pending user review; not committed or pushed)
- **Features Implemented**:
  - Created bilingual country waste-management knowledge base `data/country_profiles.py` and service `services/country_service.py` covering all **15 catalog countries**, prioritizing **8 featured profiles** (`IN`, `DE`, `JP`, `US`, `GB`, `AU`, `CA`, `FR`) with live-verified official agency portals, reporting dates, national-vs-local distinctions, and transparent pending states for non-verified fields.
  - Redesigned `#countries` on `/` and added `/countries`, `/countries/<identifier>`, `/api/countries`, `/api/countries/compare`, and `/api/countries/<identifier>` in `app.py` via reusable partials `templates/partials/country_directory.html` and `templates/partials/country_compare.html`.
  - Built compact 6-section detail pages (`templates/country_detail.html`) featuring `Overview`, `Waste Rules`, `Recycling System`, `Policies`, `Business Opportunities` (linked to verified Waste to Business guides), and `Learn More` with expandable `Read More` `<details>` panels.
  - Added search, continent filtering, featured toggle, and two-country 5-dimension comparison (`initGlobalCountryDirectory()`, `initGlobalCountryCompare()` in `static/js/main.js` + bilingual EN/HI UI labels).
  - Created `tests/test_global_countries.py`.

### Homepage Cleanup — Remove Duplicate Multilingual Architecture Section (`2026-12-17`)
- **Status**: Completed locally (pending user review; not committed or pushed)
- **Changes**:
  - Removed the duplicate `#languages` ("Multilingual & Review-First Architecture") language-card section from `templates/index.html` to eliminate redundancy with the header language selector (`#lang-select`), preserving all translation dictionaries (`i18n/en.json`, `i18n/hi.json`, `i18n/loader.py`), `/set-language`, Global Waste Management, Education Hub, Waste to Business, Survey V2, and Phase 0 changes.
  - Added homepage assertion in `tests/test_i18n_multilingual.py`.

### Phase 1 Notes (Archived Features Implemented)
  - Modular Flask application factory (`create_app()`) with environment-based configuration (`config.py`, `.env.example`).
  - Global Two-Level Educational Framework & 8 Universal Environmental Education Pillars (`data/global_catalog.py`).
  - Global multi-continent starter country catalog (India, US, UK, Germany, Japan, Australia, Canada, France, Brazil, Kenya, Nigeria, South Africa, Singapore, Indonesia, Vietnam) open to worldwide expansion.
  - Translation-ready i18n architecture (`i18n/en.json`, `i18n/loader.py`) launching in English with UTF-8 Unicode support, RTL readiness (`dir="rtl"` for Arabic), and `reviewed` status tracking for 8 planned languages (`hi`, `es`, `fr`, `de`, `ja`, `ar`, `pt`, `zh`).
  - UTC backend timestamps (`get_utc_iso_now()`) + client-side browser local time formatting (`Intl.DateTimeFormat` in `static/js/main.js`).
  - Live JSON endpoints (`/api/health`, `/api/i18n/<lang_code>`, `/api/catalog`).
  - Accessible, responsive HTML/CSS frontend (`templates/base.html`, `templates/index.html`, `static/css/styles.css`) including privacy-first community rules and inactive donation transparency notice.

---

## Files Created
- `.gitignore` — Excludes `venv/`, `__pycache__/`, `.env`, and future `static/uploads/`.
- `.env.example` — Safe template for environment variables (`FLASK_APP`, `FLASK_DEBUG`, `PORT`, `SECRET_KEY`, `MONGO_URI`).
- `requirements.txt` — Python dependencies (`Flask==3.1.3`, `python-dotenv==1.2.4`, `pymongo==4.20.3`, `dnspython==2.9.2`).
- `db/__init__.py` — Package marker for `db/`.
- `db/connection.py` — Reusable MongoDB Atlas `MongoClient`, `.env` loader, timeouts, credential-safe error handling, and `ping` verification.
- `db/schemas.py` — Level 1 & Level 2 MongoDB `$jsonSchema` validators, Python builders (including visual media & quiz validation), and index definitions.
- `db/seed_data.py` — Starter sample documents (3 global modules, 4 country guides).
- `db/visual_modules_data.py` — Expanded 21-section data for Plastic Waste, E-Waste, Organic Waste, and Hazardous Waste.
- `db/additional_modules_data.py` — Expanded 21-section data for Solid Municipal, Biomedical, C&D, Agricultural, Battery, and Industrial Waste.
- `db/resources_data.py` — 26 HTTP-verified official organization, government, research, and dataset entries.
- `db/init_db.py` — Idempotent, non-destructive database initializer CLI (`initialize_educational_database`, `ensure_visual_learning_modules`, `ensure_additional_educational_modules`, `ensure_global_resources`).
- `services/__init__.py` — Package marker for `services/`.
- `services/education_service.py` — MongoDB query & 21-section hydration layer across all 10+ educational modules.
- `services/resource_service.py` — Search & multi-facet filter service for MongoDB `global_resources`.
- `static/images/diagrams/plastic-waste-lifecycle.svg` — Original Plastic Waste SVG infographic.
- `static/images/diagrams/ewaste-recovery-flow.svg` — Original E-Waste SVG infographic.
- `static/images/diagrams/organic-composting-cycle.svg` — Original Organic Composting SVG infographic.
- `static/images/diagrams/hazardous-waste-containment.svg` — Original Hazardous Waste SVG infographic.
- `static/images/diagrams/solid-municipal-waste-flow.svg` — Original Solid Municipal Waste SVG infographic.
- `static/images/diagrams/biomedical-waste-safety.svg` — Original Biomedical Waste SVG infographic.
- `static/images/diagrams/construction-demolition-recovery.svg` — Original C&D Waste SVG infographic.
- `static/images/diagrams/agricultural-waste-cycle.svg` — Original Agricultural Waste SVG infographic.
- `static/images/diagrams/battery-waste-safety.svg` — Original Battery Waste SVG infographic.
- `static/images/diagrams/industrial-waste-flow.svg` — Original Industrial Waste SVG infographic.
- `templates/education_hub.html` — Visual & Specialized Modules hub page (`/education`).
- `templates/education_module.html` — Expanded 21-section visual module detail page (`/education/<slug>`).
- `templates/resources.html` — Searchable Global Resource Directory (`/resources`).
- `templates/solutions.html`, `templates/about.html`, `templates/contact.html`, `templates/contribute.html`, `templates/guidelines.html`, `templates/legal.html` — Internal footer pages.
- `templates/404.html` — Friendly 404/error page template.
- `render.yaml` — Render Blueprint definition (`gunicorn`, `/api/health`, safe env vars).
- `DEPLOYMENT.md` — Step-by-step Git, Render, and MongoDB Atlas Network Access guide.
- `tests/test_production_config.py` — Automated Render production safety and config tests.
- `tests/test_phase2_connection.py` — Automated connection, safety, and live Atlas ping tests.
- `tests/test_phase2_education_db.py` — Automated schema unit, mock DB, and non-destructive Atlas tests.
- `tests/test_phase2_visual_modules.py` — Automated tests for all 4 core visual modules, SVGs, routes, and APIs.
- `tests/test_phase2_step3_5_resources_and_expanded.py` — Automated tests for `global_resources`, `/resources`, all 10 expanded modules, and the 7-section footer.
- `config.py` — Central configuration, UTC standard, and global language registry.
- `data/__init__.py` — Package marker for `data/`.
- `data/global_catalog.py` — Global education levels, 8 waste pillars, starter countries, and discovery filters.
- `i18n/__init__.py` — Package marker for `i18n/`.
- `i18n/en.json` — English UI text dictionary.
- `i18n/loader.py` — UTF-8 translation loader with safe English fallback.
- `app.py` — Flask application factory, HTML routes, and JSON APIs.
- `templates/base.html` — Master accessible Jinja2 layout with dynamic `lang` and `dir`.
- `templates/index.html` — Global SMSI landing page.
- `static/css/styles.css` — Responsive design tokens, Flexbox, CSS Grid, and RTL-friendly logical CSS.
- `static/js/main.js` — Mobile nav toggle, language selector, UTC-to-local time formatter, and `/api/health` fetch check.
- `tests/__init__.py` — Package marker for `tests/`.
- `tests/test_phase1.py` — Automated `unittest` test suite for Phase 1.
- `services/survey_service.py` — Strict anonymous survey validator and Google-Sheets-only backend storage boundary.
- `templates/partials/waste_survey_modal.html` — Centered, accessible two-panel Survey V2 modal dialog (Language Selection First -> Q1–Q5 -> Your Opinion Matters -> Review -> Confirmation).
- `static/data/survey_v2.json` — Canonical Survey V2 translation dictionary for English (`en`), Hindi (`hi`), and conversational Hinglish (`hinglish`).
- `static/js/survey.js` — Modular interactive 8-step Survey V2 controller with live in-modal language switching, character counters, answer review screen, `localStorage` persistence (`smsi_waste_survey_v2`), retry preservation, and focus trap.
- `GOOGLE_SHEETS_SETUP.md` — Google Cloud, Google Sheets `A:Q` schema, `.env`, and Render environment setup guide.
- `tests/test_waste_awareness_survey.py` — Unit and integration tests for the anonymous survey popup and Google Sheets error/success behavior.
- `templates/partials/education_card.html` — Reusable compact Scientific Journal card partial for `/` and `/education`.
- `tests/test_education_hub_optimization.py` — Automated tests for compact cards, MongoDB projections, query caching, Section 10 country guides, and 100% content preservation.
- `data/wtb_catalog.py`, `data/wtb_opportunities_bio.py`, `data/wtb_opportunities_dry.py` — Structured EN/HI Waste to Business catalog (7 categories, 20 opportunities, oEmbed-verified YouTube links, live-verified CPCB/MSME/UNEP/Basel references).
- `services/waste_to_business_service.py` — Catalog validation, search/filter queries, detail lookup, and educational batch estimator logic.
- `static/images/waste-to-business/*.svg` — 28 accessible `CC BY 4.0 (SMSI)` hero, category, and opportunity illustrations.
- `templates/waste_to_business.html`, `templates/waste_to_business_detail.html`, `templates/partials/wtb_calculator.html` — Hub, 16-section opportunity guides, and educational estimator templates.
- `tests/test_waste_to_business.py` — Automated test suite covering routes, catalog parity, calculator math/validation, CPCB safety notices, and EN/HI translations.
- `data/education_media_catalog.py` — Verified open-license local photograph catalog (44 local assets across 11 modules) and oEmbed-verified YouTube educational video metadata (11 unique videos) with explicit pending status for unverified tutorial steps.
- `static/images/education/<module>/` — 44 verified locally hosted Wikimedia Commons 960px JPEG/PNG photographs with zero external image hotlinking.
- `tests/test_education_media_completion.py` — Automated test suite verifying file existence, dimensions, attribution metadata, YouTube embed/watch links, honest pending step preservation, missing-media fallbacks, EN/HI parity, and CSS guardrails.
- `data/country_profiles.py` — Bilingual catalog of 15 countries (8 priority verified + 7 baseline/partial) with cited regulations, official portals, and comparison rows.
- `services/country_service.py` — Search, continent filtering, 6-section country detail hydration, Waste to Business links, and two-country comparison service.
- `templates/partials/country_directory.html`, `templates/partials/country_compare.html`, `templates/countries.html`, `templates/country_detail.html` — Reusable compact country UI cards, 5-row comparison matrix, and 6-section country guides.
- `tests/test_global_countries.py` — Automated verification suite covering all 15 country pages, filtering, comparison, bilingual EN/HI rendering, and zero platform regressions.
- `DEV_LOG.md` — This development log.

## Files Modified
- `requirements.txt` — Added `pymongo==4.20.3`, `dnspython==2.9.2`, and `gunicorn==27.0.1`.
- `.env.example` — Added `SESSION_COOKIE_SECURE=False` local dev setting.
- `config.py` — Changed `DEBUG` default to `False`, added cookie hardening flags, and added non-secret Google Sheets survey config lookups.
- `app.py` — Added `ProxyFix` middleware, `/resources`, `/api/resources`, footer routes, `?scope=` support, `RENDER=true` `SECRET_KEY` guard, `POST /api/survey/responses` routed strictly to `services/survey_service.py`, `summary_only=True` card queries on `/` and `/education`, and Section 10 `country_waste_guides` lookups on `/education/<slug>`.
- `i18n/en.json` & `i18n/hi.json` — Added `nav.visual_modules`, `nav.resources`, multilingual labels, complete bilingual Waste Awareness Survey strings (`survey` + `js` keys), 13–17 word `card_summary` copy for all 11 modules, compact card labels, `education.author_label`, and bilingual 14-section module headings (`sec_01_kicker`–`sec_14_kicker`, `country_guidance_*`).
- `templates/base.html` — Added `Global Resources` nav link, responsive 7-section Professional Global Footer, `#open-waste-survey-btn` trigger, and `partials/waste_survey_modal.html`.
- `templates/partials/education_card.html` — Added verified `preview_photo` branch (`local_asset or image_url` via `static_asset_url()`, `edu-card-img-photo`, width/height, `decoding="async"`) while preserving SVG diagram and icon fallbacks.
- `templates/index.html` — Unified Featured Visual Learning & Specialized Waste-Management sections into `.edu-cards-grid` using `partials/education_card.html` with a CTA linking `/education`.
- `templates/education_hub.html` — Replaced detailed module summaries with `.edu-cards-grid` compact cards via `partials/education_card.html`.
- `templates/education_module.html` — Reorganized all preserved 21-section content into 14 numbered Scientific Journal sections plus separated Level 2 `country_waste_guides` cards in Section 10, and updated Section 12 & Section 14 verified photo rendering with dimensions, `author`, clickable `source_name`/`source_url`, and license while keeping SVG diagrams and pending boxes intact.
- `static/css/styles.css` — Added styling for 7-column global footer, `/resources` filters, 21-section module blocks, White + Forest Green Scientific Journal theme, Waste Awareness Survey modal + mobile responsive layout, compact `.edu-card` / `.country-guide-detail-card` components, and `.edu-card-img-photo { object-fit: cover; }`.
- `static/js/main.js` — Added `initModuleQuiz()`, `.utc-timestamp` conversion, `initResourceDirectoryFilter()`, and lazy first-visit/footer survey loader.
- `db/schemas.py` — Extended validator for 14 categories, 21-section modules, and added `GLOBAL_RESOURCES_VALIDATOR` (unchanged for survey; zero MongoDB survey collection).
- `db/init_db.py` — Added `ensure_additional_educational_modules()` and `ensure_global_resources()` (unchanged for survey).
- `services/education_service.py` — Extended hydration across all 10+ educational modules, added MongoDB field projections (`CARD_PROJECTION` including `"images": {"$slice": 1}`, `COUNTRY_GUIDE_SUMMARY_PROJECTION`), `_resolve_verified_photo()` + `preview_photo` card serialization, 300s TTL in-memory caching with `clear_education_caches()`, `summary_only` compact card mode, and `get_country_guides_for_category()` for `IN`, `DE`, `JP`, `KE`.
- `tests/test_phase2_visual_modules.py` — Updated `test_04` assertions to verify real Wikimedia Commons attribution and `Watch Video` / `youtube-nocookie.com/embed` playback cleanly.
- `DEV_LOG.md` — Recorded Phase 2, Render Production Hosting Preparation, Waste Awareness Survey Popup, Education Hub Optimization, Phase 0 Photo Schema Preparation, Waste to Business, and Education Hub Media Completion progress.

---

## Known Errors / Environment Notes
- **Git / GitHub Setup Pending User Execution**: `D:\SMSI` is not initialized with Git yet; follow Section 2 of `DEPLOYMENT.md` to run `git init`, verify `.env` is ignored, and push to GitHub before connecting Render.
- Atlas `global_resources` collection is live on MongoDB Atlas (`smsi_db`, 26 verified docs, 4 indexes). Because `smsi_dev` on Atlas still has `readWrite` without `dbAdmin` (`collMod` returns code 8000), `global_knowledge_modules` on Atlas preserves its 5 core docs while `services/education_service.py` transparently supplements the expanded 21-section data and 6 new category modules until temporary `dbAdmin` is toggled on `smsi_db` and `python -m db.init_db` runs once.
- During HTTP link verification on `2026-12-13`, `https://www.cpcb.nic.in/` and `https://www.swm.cpcb.gov.in/` failed TLS certificate checks, while canonical CPCB URLs **`https://cpcb.gov.in/`** and **`https://swm.cpcb.gov.in/`** returned `200 OK`; `https://www.fao.org/platform-food-loss-and-waste/en/` returned `404` and was excluded.
- Automated browser QA could not connect to Google Chrome (`DevToolsActivePort` missing), so live browser inspection should be verified at `http://127.0.0.1:5000/`.

---

## Pending Tasks (Roadmap)
- **Optional Atlas Migration Completion**: Temporarily add `dbAdmin` on `smsi_db` to `smsi_dev`, run `.\venv\Scripts\python.exe -m db.init_db` to write embedded visual fields into MongoDB documents via `collMod`, then remove `dbAdmin`.
- **Phase 2 – Step 4 (Next)**: Level 2 Country-Specific Waste Guidance pages and APIs powered by `country_waste_guides`.
- **Phase 3**: Global Privacy-First User Accounts & Authentication (Country + Preferred Language, no residential addresses).
- **Phase 4**: Community Articles, Practical Solutions, Location Tagging (Required Country, Optional State/Province & City) & Secure Media Uploads.
- **Phase 5**: Global Content Discovery Filters & Global Ideas Hub.
- **Phase 6**: Comments, Appreciation, Misleading Content Reporting & Moderation Queue.
- **Phase 7**: Multilingual Expansion & Community Translation Review Workflow.
- **Phase 8**: Global Open-Access Donation Transparency Architecture (disabled until legal & payment-provider setup).
