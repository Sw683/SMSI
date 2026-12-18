# SMSI Community Authentication & OAuth Migration Guide

This guide documents the database schema changes, environment variables, and safe Atlas migration steps required for Google Identity Services and optional passwordless social accounts in **SMSI Community**.

---

## 1. Required OAuth & Provider Environment Variables

Configure these strictly in local `D:\SMSI\.env` (ignored by Git) and Render Dashboard **Environment → Environment Variables**. Never commit credentials, secrets, or tokens.

### Google Identity Services (Official Sign In With Google)
* `GOOGLE_OAUTH_CLIENT_ID` — Web OAuth Client ID from Google Cloud Console.
* **Authorized JavaScript Origins:**
  * Local development: `http://127.0.0.1:5000`
  * Production: `https://smsi.onrender.com`
* Verified on the Flask backend via `google.oauth2.id_token.verify_oauth2_token()` checking cryptographic signature, `iss`, `aud`, `exp`, per-session `nonce`, and `email_verified=true`.

### Instagram Professional Account (Optional Post-Login Future Integration)
* `META_APP_ID` and `META_APP_SECRET` — Leave empty until an approved Meta app for Business/Creator professional accounts exists. SMSI never exposes a consumer Instagram login button.

### Forgot Password Guidance
* Forgot Password displays privacy-safe recovery guidance and verified contact channels honestly without fabricating password reset email delivery until transactional email infrastructure is explicitly configured.

---

## 2. Database Schema & Index Migration (`smsi_db.community_users`)

### Schema Updates (`db/community_schemas.py`)
1. Preserves all existing email/password users and bootstrapped admin accounts unchanged (`password_hash` remains valid string `minLength: 20` on existing records).
2. Allows `password_hash: null` strictly for verified social-only member accounts (`"oneOf": [{"bsonType": "string", "minLength": 20, "maxLength": 512}, {"bsonType": "null"}]`).
3. Adds optional social identity fields (`additionalProperties: False` retained):
   * `auth_providers` (`array` of `"password"`, `"google"`, `"linkedin"`)
   * `google_sub` (`string | null`)
   * `linkedin_sub` (`string | null`)
   * `email_verified` (`bool | null`)
   * `instagram_professional_connected` (`bool | null`, default `false`)
4. Adds 2 unique partial indexes so multiple password users with `null` social IDs never conflict:
   * `uq_community_user_google_sub`: `[("google_sub", 1)]`, `unique=True`, `partialFilterExpression={"google_sub": {"$type": "string"}}`
   * `uq_community_user_linkedin_sub`: `[("linkedin_sub", 1)]`, `unique=True`, `partialFilterExpression={"linkedin_sub": {"$type": "string"}}`

---

## 3. Safe Production Atlas Migration Procedure (Run Only When Explicitly Approved)

1. Temporarily grant **`dbAdmin@smsi_db`** alongside `readWrite@smsi_db` in MongoDB Atlas Database Access so `collMod` can update `COMMUNITY_USERS_VALIDATOR` cleanly.
2. Run strictly `ensure_community_database()` (never drops collections or deletes documents):
   ```powershell
   .\venv\Scripts\python.exe -c "from db.init_db import ensure_community_database; from db.connection import close_mongo_client; print(ensure_community_database()); close_mongo_client()"
   ```
3. Verify `community_users` reports `validator_updated=True` and lists all `5` custom indexes (`uq_community_user_email_lower`, `uq_community_user_username_lower`, `idx_community_user_role_status`, `uq_community_user_google_sub`, `uq_community_user_linkedin_sub`), while existing documents remain untouched.
4. Immediately **remove `dbAdmin@smsi_db`** in MongoDB Atlas so runtime credentials revert to least-privilege **`readWrite@smsi_db`** only.
