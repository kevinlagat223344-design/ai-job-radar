# AI Job Radar — Personal Starter (v1)

A local-first starter app for discovering AI training, data annotation, LLM evaluation and related remote roles.

## What works in v1
- Streamlit dashboard
- SQLite storage and duplicate detection
- Public-source collectors for Remotive, Arbeitnow and RemoteOK
- Basic transparent keyword relevance scoring
- Optional Telegram and email notifications for newly discovered listings
- Micro1 opportunities shortcut; no unsupported candidate API or account scraping

## What is intentionally not automated
- Applying to jobs
- Logging into Micro1 or storing Micro1 passwords/cookies
- Scraping private Discord/Telegram communities
- Claiming Kenya eligibility when the listing does not explicitly confirm it

Micro1's public expert page says candidates can explore open opportunities through its job portal and check application status in the talent dashboard. This starter therefore links to the official expert page while we investigate a supported candidate-side integration.

## Run on Windows 11

1. Install Python 3.11 or newer from https://www.python.org/downloads/ . During installation, enable **Add Python to PATH**.
2. Extract this ZIP into a folder such as `C:\AI-Job-Radar`.
3. Open Command Prompt in that folder.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Copy `.env.example` to `.env` and configure alerts when ready.
7. Start the app:

   ```powershell
   streamlit run app.py
   ```

Your browser should open the local dashboard.

## Set up Telegram alerts

1. In Telegram, open `@BotFather` and create a bot.
2. Copy the bot token into `TELEGRAM_BOT_TOKEN` in `.env`.
3. Open your new bot and send it `/start`.
4. Obtain your chat ID using a trusted Telegram bot/API method, then set `TELEGRAM_CHAT_ID`.
5. Never share the bot token publicly or commit `.env` to GitHub.

## Set up email alerts

For Gmail, use an App Password if your account supports it. Do not put your normal Gmail password in this project. Fill in `SMTP_USERNAME`, `SMTP_PASSWORD`, and `EMAIL_TO`.

## Sources and limitations

- Remotive API: https://remotive.com/remote-jobs/api
- Arbeitnow API: https://www.arbeitnow.com/api
- RemoteOK: https://remoteok.com/api
- Micro1 expert portal: https://www.micro1.ai/experts
- Reddit Data API rules: https://support.reddithelp.com/hc/en-us/articles/16160319875092-Reddit-Data-API-Wiki
- Telegram Bot API: https://core.telegram.org/bots/api

Public APIs may change, rate-limit requests, or have their own use conditions. This starter does not bypass logins, CAPTCHAs, paywalls or platform restrictions.

## Next build stages

1. Verify this app runs on your computer.
2. Configure and test Telegram + email alerts.
3. Add scheduled scanning.
4. Add Reddit and other community connectors with appropriate API access.
5. Add deeper AI research, Kenya eligibility evidence, scam checks and explainable ranking.
6. Investigate Micro1's authorized candidate-side integration options.
