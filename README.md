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

The ignored `data/` folder holds original message text, image attachments, a SQLite archive, generated HTML views, and encrypted credentials. Each opportunity has its own card, including when one announcement lists several roles. Cards retain the shared original announcement and image attachments. Exact text reposts share source links rather than repeating each role. The daily digest shows opportunities from posts published in the last 24 hours.

## Searching and deadlines

- Search a role, organisation or reference ID. Each card searches its own extracted details; other roles in the same original announcement cannot make it match.
- Use **Listing type** to separate **Direct career opportunities** (jobs, internships, scholarships and employment placements) from **Events and insight programmes**. A discovery or networking event remains an event even if students must apply and be selected. Programmes are classified by their purpose; unclear listings remain **Other / unclassified**.
- Use **Eligibility keywords** for whole-word matches against the role's listed eligibility. All words must match: `UG SoC CS`, for example. `IS` does not match `ISE`. These are keyword filters, not an automatic eligibility decision; broad faculty-only listings may require a broader search.
- The default view includes open listings and listings with an unconfirmed deadline. Choose **All listings**, **Expired only**, or **Unconfirmed deadlines only** to change it.
- Sort by soonest deadline, latest deadline, or newest post. Unconfirmed deadlines stay last in both deadline sorts.
- Dates such as `18 Dec 26`, `January 29, 2027`, `Jan. 29, 27`, and `2026-12-18` are normalised from the quoted source deadline. Explicit two-digit years mean 2000–2099. Missing years, ambiguous numeric dates and deadline ranges remain unconfirmed. A model-provided date cannot override that local parsing.
- Event cards separately show **Registration deadline** and **Event timing**. Approximate timing such as `End of February 2027` is retained verbatim without inventing exact days. Supported explicit event ranges, such as `February 24–25, 2027`, also store separate start/end dates. A stated single event date stores a start date without guessing an end. Internship work periods and graduation eligibility do not belong in event-date fields.
- Sorting and expiry use the application or registration deadline, not the event date. A deadline stays open through its Singapore calendar date and becomes expired the next day. Date filters do not evaluate a stated closing time within that day; an event with no confirmed registration deadline remains unconfirmed even if its timing is known.

The application button prioritises direct URLs listed in the opportunity's own application/registration context over poster documents and supported tracking wrappers. Another role's application link is not used as a fallback. A wrapper is decoded locally only to match a direct URL that is independently present in the message; otherwise the original registration wrapper can be retained. No linked pages or posters are automatically fetched to find an application link. Hidden Telegram hyperlinks and URL buttons retain their visible labels to help associate links with listings.

Reopen **2 - Open tracker.cmd** to regenerate saved views offline after an app update. Existing valid summaries remain visible while **Update now** or scheduled updates refresh them for newly added fields such as reference IDs. Source text is preserved during this upgrade.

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
The fictional preview contains four roles from one announcement and a discovery event. Select **All listings** to include expired examples, or **Events and insight programmes** to see the event's separate timing and registration deadline.

`tracker.py` contains the collector, SoCLaaS client, local storage and report generation. `view.html` is the report template; `example_fixture.py` and `event_fixture.py` supply fictional demo and test data. The PowerShell files handle setup and Windows scheduling; numbered launchers provide the user-facing controls. Use `python tracker.py render` to rebuild an existing archive's views without opening a browser or calling Telegram/SoCLaaS.

Moving an installed app requires disabling automatic updates first and re-enabling them from the new location. Recreate `.venv` after moving it because virtual environments contain location-specific paths. Credentials require the same Windows account, or a fresh sign-in.

## Publishing to GitHub

The project can be used as a standalone Git repository. Create an empty GitHub repository, review the files reported by `git status`, and make your initial commit before adding its remote and pushing. No repository visibility or software licence is assumed; choose those before sharing this project. Do not push private channel content.
