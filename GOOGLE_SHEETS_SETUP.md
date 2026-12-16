# SMSI Google Sheets Anonymous Survey Setup Guide

This guide explains how to connect the **SMSI Waste Awareness Survey** backend (`services/survey_service.py`) to your private **Google Sheet** using a server-side **Google Cloud Service Account**.

- **Storage target**: Google Sheets ONLY (survey responses are never saved to MongoDB).
- **Privacy rule**: Strictly anonymous (only 5 multiple-choice codes, UI language code, UTC timestamp, and an opaque random `submission_id` for duplicate protection).
- **Security rule**: Service-account credentials stay on the server (`.env` locally, Render Environment Variables in production) and are never sent to browser JavaScript or GitHub.

---

## 1. Required Environment Variables

| Variable | Required? | Default | Purpose |
| --- | --- | --- | --- |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | **Yes** | — | The ID from your Google Sheet URL (`https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit`). Full Sheet URLs are also normalized automatically. |
| `GOOGLE_SHEETS_SHEET_NAME` | Recommended | `SurveyResponses` | Exact tab name inside your Google Sheet where rows will be appended. |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | **Yes (Render / Production)** | — | Full JSON content (or single-line / Base64-encoded JSON) of your Google Cloud Service Account key. |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | Local alternative | — | Path to a local ignored key file (for example `credentials/google-service-account.json`) when running locally instead of setting `GOOGLE_SERVICE_ACCOUNT_JSON`. |
| `GOOGLE_SHEETS_TIMEOUT_SECONDS` | Optional | `10.0` | HTTP timeout per Google Sheets API call (clamped `2.0`–`30.0` seconds). |
| `GOOGLE_SHEETS_MAX_RETRIES` | Optional | `2` | Bounded retries on transient `429` / `5xx` / network timeouts (clamped `0`–`4`). |

---

## 2. Step-by-Step Google Cloud Setup

1. Open [Google Cloud Console](https://console.cloud.google.com/) and select or create a project (for example, `smsi-survey`).
2. Enable the **Google Sheets API**:
   - Go to **APIs & Services -> Library**.
   - Search for **Google Sheets API** and click **Enable**.
3. Create a **Service Account**:
   - Go to **IAM & Admin -> Service Accounts** and click **Create Service Account**.
   - Give it a clear name such as `smsi-survey-writer` and click **Create and Continue** -> **Done** (no broad project IAM role is needed because access is granted directly on the specific Google Sheet).
4. Generate a JSON private key:
   - Open the created Service Account -> **Keys** tab -> **Add Key -> Create new key -> JSON**.
   - Save the downloaded `.json` key file securely outside the repo (or inside `D:\SMSI\credentials\`, which is ignored by `.gitignore`).
   - **Never commit this JSON file to Git or paste its contents into chat or frontend files.**

---

## 3. Step-by-Step Google Sheet Setup

1. Open [Google Sheets](https://sheets.google.com/) and create a blank spreadsheet (for example, `SMSI Waste Awareness Survey Responses`).
2. Rename the bottom worksheet tab from `Sheet1` to **`SurveyResponses`** (or set `GOOGLE_SHEETS_SHEET_NAME` to match your chosen tab name).
3. Copy the **Spreadsheet ID** from the browser URL:
   ```text
   https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit
   ```
4. Click **Share** on the Google Sheet, paste your Service Account's **`client_email`** (from inside the JSON key, ending in `.iam.gserviceaccount.com`), grant **Editor** permission, uncheck notification emails if desired, and click **Share**.
5. **Spreadsheet Schema & V1 -> V2 Non-Destructive Migration (`A:Q`)**:
   - **Legacy V1 Columns (`A:I`)** (preserved identically for existing rows):
     `submitted_at_utc | survey_version | language | q1_awareness | q2_segregation | q3_disposal | q4_special_waste | q5_circular_habits | submission_id`
   - **New V2 Additive Columns (`J:Q`)**:
     `v2_q1_household_segregation | v2_q2_collection_effectiveness | v2_q3_plastic_reduction | v2_q4_ewaste_awareness | v2_q5_reuse_recycle_frequency | opinion_biggest_problem | opinion_recommended_improvements | opinion_smsi_suggestions`
   - V2 submissions populate `A:C` (`submitted_at_utc`, `"2.0"`, `en`/`hi`/`hinglish`), `I` (`submission_id`), and `J:Q`, leaving `D:H` empty so historical V1 rows are never mixed with V2 meanings.
   - **Header initialization**:
     - Blank tab: all 17 headers (`A1:Q1`) are added automatically on first submission.
     - Existing V1 tab with empty `J1:Q1`: SMSI safely populates **only empty cells `J1:Q1`** on the first V2 write without modifying `A1:I1` or historical rows `2+`.
     - If you already placed custom columns or notes inside `J1:Q1` manually, SMSI leaves Row 1 untouched—either verify `J1:Q1` headers manually or set `GOOGLE_SHEETS_SHEET_NAME=SurveyResponsesV2` to use a fresh tab.

---

## 4. Local Development Configuration (`.env`)

In `D:\SMSI\.env` (ignored by `.gitignore`), add:

```dotenv
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id_here
GOOGLE_SHEETS_SHEET_NAME=SurveyResponses
GOOGLE_SERVICE_ACCOUNT_FILE=credentials/google-service-account.json
```

*(Or set `GOOGLE_SERVICE_ACCOUNT_JSON` directly instead of `GOOGLE_SERVICE_ACCOUNT_FILE`.)*

You can verify boolean configuration safely without printing any secret values:

```powershell
.\venv\Scripts\python.exe -c "from config import Config; from services.survey_service import has_google_sheets_credentials; print('configured=', has_google_sheets_credentials(Config))"
```

---

## 5. Render Production Configuration

SMSI's existing Render Web Service configuration (`render.yaml`, Python `3.14.3`, `pip install -r requirements.txt`, `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 60`) supports this integration out of the box using `google-auth` + `requests`.

In **Render Dashboard -> Your SMSI Service -> Environment**:

1. Add `GOOGLE_SHEETS_SPREADSHEET_ID` = `<your Spreadsheet ID>`
2. Add `GOOGLE_SHEETS_SHEET_NAME` = `SurveyResponses`
3. Add `GOOGLE_SERVICE_ACCOUNT_JSON` = *(paste the full JSON key text as one single line—SMSI also supports raw JSON newlines or Base64-encoded JSON)*
4. Save changes (Render restarts the service cleanly with the new environment variables).
5. Submit one test response via the live survey modal and verify that a new anonymous row appears in Google Sheets.
