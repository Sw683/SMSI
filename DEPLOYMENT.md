# SMSI Deployment Guide (Render + MongoDB Atlas)

This guide walks through deploying **SMSI** (`D:\SMSI`) safely to **Render** connected to your **MongoDB Atlas** database (`smsi_db`).

---

## 1. Pre-Deployment Checklist

Before pushing code or creating a Render service:

1. **Run all automated tests locally** from `D:\SMSI`:
   ```powershell
   .\venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
   Confirm every test passes (`OK`).
2. **Verify secrets are excluded**:
   - Never commit `.env` (already ignored by `.gitignore`).
   - Never paste `MONGO_URI` passwords or `SECRET_KEY` values into `render.yaml`, `config.py`, or Git commits.
3. **Check MongoDB Atlas user permissions**:
   - Keep `smsi_dev` scoped with **`readWrite`** on database **`smsi_db`** only.
   - If you temporarily granted `dbAdmin` for schema migrations (`collMod`), remove `dbAdmin` in **Atlas → Security → Database Access** once migrations are verified.

---

## 2. Initialize Git & Push to GitHub

*(As of preparation, `D:\SMSI` is not yet initialized as a Git repository and has no remote configured.)*

Run these commands from `D:\SMSI` in PowerShell:

1. **Initialize Git and verify ignored files**:
   ```powershell
   git init
   git status
   ```
   - **Check carefully**: Make sure `.env` and `venv/` do **NOT** appear under untracked files! Because `.gitignore` lists both, Git must hide them automatically.
2. **Create your first commit**:
   ```powershell
   git add .
   git commit -m "Prepare SMSI for Render production deployment"
   ```
3. **Create an empty GitHub repository** on `https://github.com` (do not add a second README/license if pushing an existing folder), then link and push:
   ```powershell
   git branch -M main
   git remote add origin https://github.com/<your-username>/<your-repo-name>.git
   git push -u origin main
   ```

---

## 3. Production Commands & Configuration

Render runs Linux containers, where Flask's built-in development server (`app.run`) must be replaced by **Gunicorn** (already pinned in `requirements.txt`):

- **Runtime**: Python (`3.14.3`)
- **Build Command**:
  ```bash
  pip install -r requirements.txt
  ```
- **Start Command**:
  ```bash
  gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60
  ```
  - `app:app` loads the `app` Flask WSGI object inside `app.py` (wrapped with Werkzeug `ProxyFix` so HTTPS headers from Render work cleanly).
  - `--bind 0.0.0.0:$PORT` listens on the dynamic port assigned by Render.
- **Health Check Path**: `/api/health`

---

## 4. Deploy on Render

### Option A: Blueprint Deploy (Recommended via `render.yaml`)
1. Log in to **Render** (`https://dashboard.render.com/`).
2. Click **New + → Blueprint**.
3. Connect your GitHub account and select your SMSI repository.
4. Render automatically detects [`render.yaml`](render.yaml), configures the Build Command, Start Command, `/api/health` check, `FLASK_DEBUG=false`, `SESSION_COOKIE_SECURE=true`, and auto-generates `SECRET_KEY`.
5. When prompted for **`MONGO_URI`** (`sync: false`), paste your Atlas connection string directly in the Render UI:
   ```text
   mongodb+srv://smsi_dev:<your-password>@<your-cluster>.mongodb.net/smsi_db?retryWrites=true&w=majority
   ```
   *(Replace `<your-password>` without `< >` brackets.)*
6. Click **Apply** to start the first build and deploy.

### Option B: Manual Web Service Setup
If you prefer creating a Web Service manually instead of Blueprint:
1. Click **New + → Web Service** and choose your GitHub repo.
2. **Runtime**: `Python 3`
3. **Build Command**: `pip install -r requirements.txt`
4. **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`
5. Under **Environment → Environment Variables**, add:
   - `PYTHON_VERSION` = `3.14.3`
   - `FLASK_DEBUG` = `false`
   - `SESSION_COOKIE_SECURE` = `true`
   - `SECRET_KEY` = *(click Generate or paste a 64-character hex string)*
   - `MONGO_URI` = *(your private MongoDB Atlas connection string)*
   - `GOOGLE_SHEETS_SPREADSHEET_ID`, `GOOGLE_SHEETS_SHEET_NAME`, `GOOGLE_SERVICE_ACCOUNT_JSON` = *(optional until ready; see [GOOGLE_SHEETS_SETUP.md](GOOGLE_SHEETS_SETUP.md) to enable anonymous survey writes to Google Sheets)*
   - Password Reset Email (Render Free uses HTTPS port `443` via Brevo API because Render Free blocks outbound SMTP ports `465` and `587`):
     - `EMAIL_PROVIDER` = `brevo_api`
     - `BREVO_API_KEY` = *(your server-side Brevo transactional API key)*
     - `SMTP_FROM_EMAIL` = *(verified sender email address, bare email without `<...>`)*
     - `SMTP_FROM_NAME` = `SMSI Community`
     - `PUBLIC_BASE_URL` = `https://smsi.onrender.com`
     - `EMAIL_HTTP_TIMEOUT_SECONDS` = `10`
     - *(If running on a paid tier or local network where SMTP ports are open, set `EMAIL_PROVIDER=smtp` alongside `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS=true`, `SMTP_USE_SSL=false`.)*
6. Under **Health Check Path**, enter `/api/health` and click **Deploy Web Service**.

---

## 5. MongoDB Atlas Network Access for Render

Locally, MongoDB Atlas only allowed your home/office IP address. Render servers run in cloud data centers whose outbound IP addresses can change (especially on Render Free/Starter tiers).

To allow Render to connect to MongoDB Atlas:

1. Log in to **MongoDB Atlas** (`https://cloud.mongodb.com`) → **Security → Network Access**.
2. Choose one of these two options:
   - **If you are on Render Free / Starter tier (dynamic outbound IPs)**:
     Click **Add IP Address** → select **Allow Access from Anywhere** (`0.0.0.0/0`) and click **Confirm**.
     - *Security note*: Your database remains protected by TLS encryption (`mongodb+srv://`), strong password authentication, and `smsi_dev`'s least-privilege `readWrite` scope restricted strictly to `smsi_db`.
   - **If you upgrade to a Render plan with static outbound IPs**:
     Copy Render's specific outbound IP addresses from your Render Service **Connect / Outbound IPs** panel and add only those exact IPs in Atlas Network Access instead of `0.0.0.0/0`.
3. Do not hardcode credentials or share your `MONGO_URI` publicly.

---

## 6. Post-Deployment Verification

Once Render reports **Live**, open your Render URL (`https://<your-service>.onrender.com`) and check:

1. **Health & Live Database Ping**:
   `https://<your-service>.onrender.com/api/health`
   - Confirm `"status": "ok"`, `"database_connected": true`, `"database_name": "smsi_db"`, and that zero credentials appear.
2. **Homepage & UTC/Local Time**:
   `https://<your-service>.onrender.com/`
   - Confirm the status badge reads `Online (Phase 2.3.5 • MongoDB Connected)` and displays the 7-section global footer.
3. **Educational Modules & SVG Diagrams**:
   `https://<your-service>.onrender.com/education` and `/education/plastic-waste-management`
   - Confirm all 10 modules, original SVG diagrams, 21 sections, and interactive quiz work on desktop and mobile.
4. **Global Resource Directory**:
   `https://<your-service>.onrender.com/resources` and `/api/resources`
   - Confirm all 26 verified official resources load and search/filter cleanly.

---

## 7. Common Troubleshooting

- **Build fails on `gunicorn` or dependencies**: Confirm `requirements.txt` is at the repository root and matches `pip install -r requirements.txt`.
- **Render shows `database_connected: false` with 5s timeout**: Check **Atlas → Network Access** to ensure Render's outbound IPs (or `0.0.0.0/0`) are allowed and confirm `MONGO_URI` in Render **Environment** has no `< >` brackets around the password.
- **502 Bad Gateway / Boot timeout**: Verify your Render **Start Command** uses `app:app --bind 0.0.0.0:$PORT` (Render requires binding to `$PORT`, not hardcoded `5000`).
- **Missing `SECRET_KEY` error on boot**: Ensure `SECRET_KEY` is set in Render Environment Variables when `RENDER=true`.
