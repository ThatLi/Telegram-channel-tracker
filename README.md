# Telegram Opportunity Tracker

A Windows app that compiles a private Telegram announcement channel into a searchable local tracker and daily digest. It uses message text and captions, retains image attachments, and organises opportunities using your choice of model through SoCLaaS. No OCR is required.

## Getting started

You need Windows, Python 3.11 or newer (tested with Python 3.14), access to the channel through your own Telegram account, Telegram application credentials from [my.telegram.org](https://my.telegram.org), and a SoCLaaS API key.

1. Download or clone this repository into a private local folder.
2. Double-click **1 - Set up.cmd**.
3. Enter your credentials privately in the setup window, then select the channel, an accessible chat model, and a history window.
4. Open **2 - Open tracker.cmd** to review collected opportunities.

Setup creates an isolated `.venv` folder and installs the dependencies. After a successful first sync, it enables Windows checks every 30 minutes while you are signed in. The computer must be awake and online for collection; subsequent checks resume from the last saved message.

The default SoCLaaS endpoint is `https://soclaas-api.comp.nus.edu.sg/v1`. Available models are discovered using your key rather than hardcoded.

See [START HERE.txt](START%20HERE.txt) for detailed setup, privacy, troubleshooting, and controls for automatic updates.

## What gets saved

The ignored `data/` folder holds original message text, image attachments, a SQLite archive, generated HTML views, and encrypted credentials. Source posts remain available if summarisation fails. Exact text duplicates share a tracker card; albums stay together. The daily digest shows posts published in the last 24 hours.

Credentials and the Telegram login session are encrypted for the current Windows account using DPAPI. Folder permissions restrict local data to that account and SYSTEM. Message text, captions and embedded URLs are sent to the configured SoCLaaS endpoint; images remain local. Other software running as your Windows user can still access your data.

**Never commit or upload your `data/` folder, API keys, Telegram sessions, or personal archives.** The repository's ignore rules exclude these, local environments, logs, and generated previews. Review files before publishing. The supplied preview uses fictional data only.

## Limits

- Each update collects up to 300 new messages and makes up to 20 model requests. Backlogs continue on following runs.
- Edits to the latest 50 channel posts are refreshed. Older edits and deletions are not mirrored automatically.
- Common image formats up to 20 MiB are downloaded. Other attachments remain accessible through Telegram.
- AI summaries can be wrong. Verify application dates and eligibility against the saved original.
- One channel is tracked per app folder. No Telegram messages or job applications are sent.

## Development

From this folder, after creating the environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
```

Generate a fictional preview without credentials or network access:

```powershell
.\.venv\Scripts\python.exe tracker.py demo
```

Open `preview/tracker.html` in your browser. Generated previews and test scratch files are excluded from Git.

`tracker.py` contains the collector, SoCLaaS client, local storage and report generation. `view.html` is the report template. The PowerShell files handle setup and Windows scheduling; numbered launchers provide the user-facing controls.

Moving an installed app requires disabling automatic updates first and re-enabling them from the new location. Recreate `.venv` after moving it because virtual environments contain location-specific paths. Credentials require the same Windows account, or a fresh sign-in.

## Publishing to GitHub

The project can be used as a standalone Git repository. Create an empty GitHub repository, review the files reported by `git status`, and make your initial commit before adding its remote and pushing. No repository visibility or software licence is assumed; choose those before sharing this project. Do not push private channel content.
