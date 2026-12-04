# Setup: GitHub Repository Secrets

Add under **Settings → Secrets and variables → Actions → New repository secret**.
This repository **must be public** (or the release assets otherwise publicly downloadable): Meta fetches `video.mp4` from the release URL.

| Secret | Needed by | Required now? |
|---|---|---|
| `CLAUDE_CODE_OAUTH_TOKEN` | produce-and-verify | yes |
| `GEMINI_API_KEY` | produce-and-verify (Gemini CLI auth) | yes |
| `GH_PAT` | produce-and-verify (clone private `hyperframes`) | yes |
| `INSTAGRAM_ACCESS_TOKEN` | publish-reel | later |
| `INSTAGRAM_BUSINESS_ACCOUNT_ID` | publish-reel | later |

## 1. `CLAUDE_CODE_OAUTH_TOKEN`
Locally run `claude setup-token`, follow the browser login, copy the printed token (uses your Claude subscription).

## 2. `GEMINI_API_KEY`
Create a key at <https://aistudio.google.com/apikey>. The `gemini` CLI reads it from the environment automatically. (Vertex AI alternative: set `GOOGLE_GENAI_USE_VERTEXAI` + credentials instead — the workflow file would need those env vars added.) Video QA needs a model with video support; default is `gemini-2.5-pro` (override with env `GEMINI_MODEL`).

## 3. `GH_PAT`
Fine-grained token at <https://github.com/settings/personal-access-tokens/new>: Resource owner `mae-academy`, repository access → **`mae-academy/hyperframes`**, permission **Contents: Read-only**. (A classic PAT with `repo` scope also works.)

## 4. `INSTAGRAM_ACCESS_TOKEN` and `INSTAGRAM_BUSINESS_ACCOUNT_ID` (later)
1. Convert the Instagram account to Professional (Business/Creator) and link it to a Facebook Page.
2. Create an app at <https://developers.facebook.com/apps> (Business type) and add **Instagram Graph API**.
3. Request permissions `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement` (App Review required for non-test users).
4. In Graph API Explorer generate a user token, exchange it for a **long-lived token** (60 days):
   `GET /oauth/access_token?grant_type=fb_exchange_token&client_id=APP_ID&client_secret=APP_SECRET&fb_exchange_token=SHORT_TOKEN`
   → store as `INSTAGRAM_ACCESS_TOKEN`. Refresh it before expiry.
5. Get the ID: `GET /me/accounts` → Page id, then `GET /{page-id}?fields=instagram_business_account` → store `instagram_business_account.id` as `INSTAGRAM_BUSINESS_ACCOUNT_ID`.

Until both are set, `publish-reel` exits successfully with a log line saying the Reel is approved and awaiting credentials.

## Pipeline timing (Asia/Amman, UTC+3)
| Workflow | Local | Cron (UTC) |
|---|---|---|
| produce-and-verify | 04:00, 16:00 | `0 1,13 * * *` |
| publish-reel | 06:00, 18:00 | `0 3,15 * * *` |

GitHub cron can run several minutes late; production has a 2 h window before publishing. Run either workflow manually via **Actions → Run workflow**.

## Local use
```bash
pip install -r requirements.txt && npm i -g @google/gemini-cli
git clone https://github.com/mae-academy/hyperframes hyperframes-engine
export GEMINI_API_KEY=...
claude   # MCP server "studio" is registered in .mcp.json; run /auto-pipeline
```
