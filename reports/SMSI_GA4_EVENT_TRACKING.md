# SMSI Google Analytics 4 Event Tracking & Conversion Funnel Specification

- **Property Measurement ID:** Existing `G-R0Y240JLXX` (configured via `Config.GA4_MEASUREMENT_ID` / optional `GA4_MEASUREMENT_ID` environment variable; never hardcoded as a new property ID)
- **Date:** 2026-12-25
- **Scope:** Verified privacy-safe event instrumentation, server-side one-time confirmation delivery, conversion funnel design, and GA4 portal setup guide.

---

## 1. Architecture & Privacy Rules

### 1.1 Delivery Mechanism (No Duplicate Events & Strict Zero-PII)
1. **Configuration:** `config.py` exposes `GA4_MEASUREMENT_ID = os.environ.get("GA4_MEASUREMENT_ID", "G-R0Y240JLXX").strip() or "G-R0Y240JLXX"`. `templates/base.html` loads `gtag.js` inside `<head>` unless `suppress_analytics=True`.
2. **Sensitive Route Suppression (`suppress_analytics=True`):**
   - `/community/auth/reset-password` (`GET` and `POST`): prevents single-use password-reset tokens or reset URLs from ever being sent to Google Analytics.
   - `/community/admin` and `/community/admin/*`: prevents moderator workflow views from skewing public engagement metrics or exposing admin activity.
   - Local `/dataset-review` pages: isolated from `base.html` and GA4 completely.
3. **Server-Verified One-Time Event Queue (`session["_ga4_events"]`):**
   - Instead of firing GA4 events on button clicks (which double-count validation failures, failed CSRF/rate-limit POSTs, or repeated form submits) or URL query flags (which replay on browser Reload/Back), Flask routes append verified non-PII events into `session["_ga4_events"]` **only after database persistence succeeds**.
   - On the next rendered HTML template response (`inject_global_context` in `app.py`), queued events are popped once from `session`, serialized safely onto `<body data-ga4-events="...">`, and flushed once by deferred `static/js/main.js` via `window.smsiAnalytics.track(...)`.
   - `window.smsiAnalytics` maintains an in-memory `Set` of dispatched `event_id`s per page load and strips any keys outside the strict non-PII parameter allowlist.
4. **Prohibited Fields (Never Transmitted):**
   - No email addresses, usernames, passwords, phone numbers, residential addresses, MongoDB `_id` / `user_id` values, CSRF tokens, reset tokens, Google `sub` IDs, raw IP addresses, post titles/descriptions, comment bodies, or vote reasons.

---

## 2. Implemented & Reserved Event Specification

### 2.1 Active Implemented Events

| Event Name | Exact Server / Client Trigger Condition | Safe Parameters Allowed | Duplicate Prevention | Recommended GA4 Key Event |
| :--- | :--- | :--- | :--- | :--- |
| `sign_up` | Strictly after HTTP 201/302 completion of `register_community_user()` in `/community/auth/register` OR `complete_oauth_registration()` in `/community/auth/oauth/complete` | `method` (`"email"` or `"google"`), `page_language` (`"en"`, `"hi"`, etc.), `has_country` (`true`/`false`) | Queued once per created account in `session["_ga4_events"]`, popped on first HTML render, guarded by `event_id` | **Yes (Key Event)** |
| `login` | Strictly after `authenticate_community_user()` succeeds in `/community/auth/login` OR `resolve_oauth_identity()` returns `outcome="authenticated"` for non-admin members in `/community/auth/google` | `method` (`"email"` or `"google"`), `page_language` | Queued once per authenticated login redirect, popped cleanly on next HTML render | **Yes (Key Event)** (or standard funnel step) |
| `community_view` | Rendered on `GET /community` (`feed`) once per page view | `feed_filter_category`, `feed_sort`, `has_search_query`, `posts_shown`, `page_number`, `viewer_status` (`"member"` / `"guest"`), `page_language` | Emitted once via `<body data-ga4-page-event>` inside deferred `main.js` | No (Funnel step) |
| `post_create` | Strictly after `create_community_post()` inserts a `pending_review` post in `POST /community/new` | `waste_category`, `has_image`, `has_external_link`, `moderation_status` (`"pending_review"`), `page_language` | Server short-window duplicate post block + submit-button lock + one-time `session["_ga4_events"]` queue | **Yes (Key Event)** |
| `comment_create` | Strictly after `add_community_comment()` inserts an approved comment or 1-level reply in `POST /community/posts/<id>/comments` | `waste_category`, `is_reply` (`true`/`false`), `page_language` | Server duplicate comment block + submit-button lock + one-time `session["_ga4_events"]` queue | **Yes (Key Event)** |
| `post_like` | Strictly after `submit_post_vote()` succeeds in `POST /community/posts/<id>/vote` **only when `vote == "good"`** (SMSI's verified constructive upvote action; `"bad"` votes do not fire `post_like`) | `waste_category`, `vote_type` (`"good"`), `page_language` | `submit_post_vote` upserts by `(post_id, user_id)` + submit guard + one-time queue | **Yes (Key Event)** |

### 2.2 Reserved / Deferred Events (Not Fired Until Real Workflows Exist)

Per SMSI honesty rules (*no fake events for unbuilt features*), the following events are **NOT** fired in production yet and remain dormant until the corresponding product workflows are built:

| Event Name | Why Currently Dormant | Planned Valid Trigger Condition | Planned Parameters |
| :--- | :--- | :--- | :--- |
| `waste_report_submit` | SMSI does not yet implement a civic waste-dumping / municipal collection report endpoint (`POST /community/report` is strictly community *content moderation* reporting, and `/api/survey/responses` is an anonymous attitude survey) | Fire strictly on confirmed HTTP 201 persistence of a future civic waste report endpoint | `waste_stream`, `has_photo`, `region_code`, `page_language` |
| `booking_start` | No waste pickup, recycling drop-off slot, or service booking flow exists yet in `app.py` / `routes/` | Fire strictly when an authenticated/eligible user submits or enters Step 1 of a real validated booking session | `booking_service_type`, `waste_category`, `page_language` |
| `booking_complete` | No booking persistence/confirmation backend exists yet | Fire strictly after server confirmation of a real booking creation record | `booking_service_type`, `waste_category`, `page_language` |

---

## 3. Conversion Funnel Architecture

### Primary Community Growth Funnel
Tracked across real GA4 events only (never treating form-page opens as completions):

1. **Step 1 — Website Visit:** `session_start` / `page_view` (any public route: `/`, `/education`, `/waste-to-business`, `/resources`, `/countries`)
2. **Step 2 — Signup (`sign_up`):** Verified member registration via Email or Google OAuth (`method`)
3. **Step 3 — Login (`login`):** Verified member authentication via Email or Google OAuth (`method`)
4. **Step 4 — Community Visit (`community_view`):** Active Community feed load (`viewer_status = "member"` vs `"guest"`)
5. **Step 5 — First Contribution (`post_create` OR `comment_create` OR `post_like`):** First published comment, post submission, or reasoned Good feedback vote
6. **Step 6 — Return Visit:** Subsequent session where returning user triggers `login` or `community_view` (`viewer_status = "member"` / GA4 `New vs returning` cohort)

### Low-Engagement Page Drop-Off Clues
- Pairing `page_view` (`page_location` on `/education`, `/waste-to-business`, `/resources`, `/`) with `community_view` and downstream `sign_up` allows measuring click-through conversion from educational content into active Community participation via clean internal CTAs (`from=education_hub`, `from=waste_to_business`, `from=resources`, `from=home_ideas`).

---

## 4. GA4 Property & Console Configuration Checklist (Manual Admin Steps)

Code emits events to `gtag('event', ...)` cleanly, and the following manual configurations inside the **Google Analytics 4 UI** (Admin -> Data display) complete reporting:

1. **Mark Key Events (Admin -> Events -> Key events):**
   - Wait up to 24h (or test immediately via GA4 **DebugView**) after events fire on production, then toggle **Mark as key event** for:
     - `sign_up`
     - `login`
     - `post_create`
     - `comment_create`
     - `post_like`
   - Reserve `waste_report_submit`, `booking_start`, `booking_complete` until those backend workflows launch.
2. **Register Custom Dimensions (Admin -> Custom definitions -> Create custom dimension):**
   - Event scope parameters to register for clean breakdown tables:
     - `waste_category` (Parameter name: `waste_category`)
     - `page_language` (Parameter name: `page_language`)
     - `viewer_status` (Parameter name: `viewer_status`)
     - `feed_filter_category` (Parameter name: `feed_filter_category`)
     - `feed_sort` (Parameter name: `feed_sort`)
     - `is_reply` (Parameter name: `is_reply`)
     - `has_image` (Parameter name: `has_image`)
3. **Create Funnel Exploration Report (Explore -> Funnel exploration):**
   - Add Funnel Steps: `session_start` -> `sign_up` -> `login` -> `community_view` -> (`post_create` OR `comment_create` OR `post_like`) -> returning `session_start` (or `viewer_status = member` in a separate closed/open funnel).

---

## 5. Verification Steps

1. **Automated Unit & Flask Route Tests (`tests/test_google_analytics.py` & `tests/test_analytics_community_improvements.py`):**
   - Verify failed signup/login/post/comment/vote (HTTP 400/401/403/409/429) NEVER queue GA4 events.
   - Verify confirmed `POST` -> `302` -> `GET` renders the queued event once in `<body data-ga4-events="...">` and clears `session["_ga4_events"]` immediately so a subsequent `GET` reload contains `[]`.
   - Verify zero PII (`email`, `username`, passwords, text bodies, tokens) appears inside `data-ga4-events` or `data-ga4-page-event`.
   - Verify `/community/auth/reset-password` and `/community/admin` omit `gtag.js` (`G-R0Y240JLXX` absent when `suppress_analytics=True`).
2. **Browser / GA4 DebugView Verification:**
   - Open DevTools Console / GA4 DebugView (`?debug_mode=1` or GA Debugger Chrome extension) on localhost:
     - Inspect `window.dataLayer` after registering -> confirm `['event', 'sign_up', { method: 'email', ... }]` appears once.
     - Refresh page -> confirm `sign_up` does NOT refire.
     - Load `/community` -> confirm single `community_view` event.
     - Submit post, comment, and Good vote -> confirm exact single emission of `post_create`, `comment_create`, `post_like`, and zero emission on `"bad"` vote or invalid submission.
