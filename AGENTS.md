# Application behavior guardrails

## Scope and approval rule

These instructions apply to the entire repository. They describe the current working-tree behavior reviewed on 2026-12-08, including the existing event and multi-role features.

**Do not remove, weaken, replace, or change the meaning or defaults of the protected behaviors below without the user's explicit approval.** This applies to code, prompts, templates, dependencies, storage migrations, launchers, scheduling, and tests. Do not change this file to bypass the rule.

A request to fix a bug, refactor, improve performance, update dependencies, or polish the UI is not permission to change these contracts. A user instruction that specifically requests the affected behavior change counts as approval; do not ask again for an already authorized change. If approval is missing, explain the current behavior, the proposed change, and its effects on privacy, saved data, compatibility, or results, then wait before implementing that change. Continue independent work that preserves the contracts.

Routine implementation changes and fixes that restore these contracts do not require separate approval. Preserve existing user changes and avoid unrelated edits. Tests and documentation provide evidence; do not treat an incidental bug as a feature that must be preserved.

## Protected behaviors

### 1. Private, local, read-only collection

- The app reads one announcement channel already accessible through the user's Telegram account. It does not send Telegram messages, submit applications, join channels automatically, or act on the user's behalf beyond collection.
- One app folder has one channel archive. Setup blocks switching an existing archive to another channel; a separate app copy without its data is the supported way to track another channel.
- Processing is text-first: message text, captions, and embedded URLs go to the configured SoCLaaS endpoint. Images stay local. Do not add OCR, image inference, automatic website/poster fetching, telemetry, cloud storage, or another recipient of private content without approval.
- The generated tracker and digest are local HTML usable offline. Their viewing, search, and filters do not contact Telegram or SoCLaaS. `open` rebuilds saved views before opening the browser; `render` rebuilds without opening it. These rebuild paths need saved config/archive, but no credentials or network access.

### 2. Credentials and untrusted input

- Credentials, the Telegram session, and the channel access hash remain in current-Windows-user DPAPI-encrypted storage. Restrict the data folder to that account and SYSTEM. Keep secret inputs hidden and do not introduce plaintext session files or secrets in generated reports.
- Keep private data, credentials, sessions, local config, archives, logs, environments, test scratch files, and generated previews excluded from Git. Never commit or upload real channel content. Fixtures and previews use clearly labelled fictional content.
- Retain HTTPS-only SoCLaaS base validation and refusal to follow API redirects with bearer credentials. Discover available models using the user's key, allow selection, and validate the selection with fictional text during setup. Preserve the current default endpoint, `https://soclaas-api.comp.nus.edu.sg/v1`, unless approved.
- Channel posts and model output are untrusted data. They must not execute commands, invoke tools, browse links, or change configuration. Keep JSON/schema validation, HTML escaping, safe HTTP(S) link validation, and restrictions on local attachment paths.
- Error/status output must not expose credentials, full private posts, raw model responses, or upstream authentication error bodies.

### 3. Durable archive and resumable updates

- Save source text and advance the forward checkpoint in the same transaction, before optional image download or model inference. A failed source save must not advance it. Refreshing an older post must never move it backward.
- Resume forward collection in message order from the last saved message. Preserve the current defaults: up to 300 new messages, refresh edits among the latest 50 posts, and up to 20 model requests per update. Backlogs continue on later runs.
- Retain already collected posts when Telegram posts are deleted. Older edits and deletions are not automatically mirrored. Do not add retention expiry, purging, archive resets, or destructive migrations without approval.
- Group albums with their captions and attachments. Preserve source links and original text so users can verify extracted information.
- Download supported JPEG, PNG, WebP, and GIF images up to 20 MiB. Unsupported attachments remain accessible through Telegram. Failed image downloads retain text/progress and are retried fairly; removed/replaced attachments must not display a stale image.
- Preserve exclusion of concurrent setup/update/report operations, atomic file replacement, and saving source/analysis before generating views. Database upgrades must retain existing source data.

### 4. Extraction, failures, and duplicate handling

- Extract one card per distinct role, scholarship, or event. Roles can inherit their organisation heading, but keep their own eligibility, deadline, reference ID, and application context. A recruiting event mentioning teams or future hiring remains one event.
- Exact-text reposts share displayed role cards and retain all source links. Reuse valid current-version analysis for identical text without another model request. Empty-caption image posts remain distinct unless grouped in an album.
- Invalid JSON, service failures, and quota failures preserve the archive and leave analysis pending for later retries. Gateway/network failures stop further model attempts in that run. Source-only, non-opportunity, and image-only posts remain visible; do not invent facts from images.
- Keep valid saved summaries visible while an analysis-version upgrade is pending, including during offline rebuilds and failed refreshes. Outdated analysis must not satisfy the current-version cache. Source edits invalidate analysis for the changed source.
- Missing facts remain unset. Reference IDs must match whole source tokens; never invent IDs or turn them into guessed URLs.

### 5. Listing types and event timing

- Preserve listing types `career`, `event`, and `other`, separately from categories. Jobs, internships, and scholarships are career opportunities. Insight, discovery, networking, talks, workshops, and recruiting events remain events even when registration requires an application or selection.
- Classify programmes by purpose: employment placements may be career opportunities; discovery programmes may be events; unclear programmes remain other/unclassified.
- Event cards show registration deadlines separately from event timing. Keep exact source quotations for timing; approximate wording such as `End of February 2027` must not become invented dates.
- Supported explicit event ranges produce separate start/end dates. A single event date produces a start date without guessing an end. Internship work periods and graduation eligibility do not populate event timing.

### 6. Source-grounded dates and application links

- Derive normalized deadlines locally from an exact source quotation. Model-supplied normalized dates cannot override local parsing. Support explicit English day-first/month-first and ISO dates; two-digit years mean 2000-2099.
- Missing years, ambiguous numeric dates, invalid calendar dates, and deadline ranges remain unconfirmed. Do not mistake a time of day for a year. Ambiguous event alternatives/ranges must not produce guessed dates.
- Sorting and expiry use the application/registration deadline, never the event date. A known event date without a confirmed registration deadline leaves the deadline unconfirmed.
- A deadline stays open throughout its Singapore calendar date and expires the next day, regardless of the computer's timezone. Current filters do not evaluate closing times within the day.
- Application/registration URLs must be safe URLs independently present in the source. Prefer the listing's own source-quoted direct application context over tracking wrappers and poster/document links. Do not substitute a neighbouring role's URL or guess among ambiguous candidates.
- Decode supported tracking wrappers locally only to match direct URLs independently listed in the source. Otherwise a valid original wrapper may remain. Do not fetch destinations to discover links.
- Preserve hidden Telegram hyperlink and URL-button labels alongside URLs, including correct UTF-16 offsets around emoji, so application context is retained.

### 7. Tracker and digest interaction

- Search is case-insensitive and requires every whitespace-separated term. Structured cards search their own extracted details, summary, and reference ID; another role or the shared original announcement must not make them match. Source-only cards remain searchable by original text.
- Eligibility filtering is case-insensitive whole-word matching against the card's eligibility, requiring every keyword. `IS` must not match `ISE`. This is a keyword aid, not an automatic eligibility decision.
- Retain listing-type filtering and all four deadline views: open or unconfirmed (default), all listings, expired only, and unconfirmed only.
- Retain soonest-deadline (default), latest-deadline, and newest-post sorts. Unconfirmed deadlines stay last in both deadline sorts; ties use newest post first. Reset restores empty search/eligibility, all listing types, open or unconfirmed, and soonest first.
- Preserve result counts, empty states, original-announcement expansion, source/image links, pending-analysis/image indicators, event-specific deadline labels, and reminders to verify AI output. Maintain accessible labelled controls and usable narrow-screen layouts; visual styling may change if these behaviors remain intact.
- The daily digest uses posts published in the preceding rolling 24 hours, including a compiled repost group when any source post is recent. It is not based on collection time, deadline proximity, or calendar-day midnight. Display timestamps in Singapore time.
- Browser refresh loads newly generated reports; the page does not automatically collect new posts. Client-side date/filter status is recalculated every minute.

### 8. Windows setup and scheduling

- Preserve the five numbered controls: setup, open tracker, update now, enable automatic updates, and disable automatic updates. Keep the `setup`, `sync`, `open`, `render`, and `demo` command actions available.
- Setup uses a local `.venv`, user-account Telegram login, an accessible selected model/channel, and a history choice defaulting to 30 days (allowed range 1-3650). Re-running setup retains the archive and existing import start.
- Following successful setup/sync, the launcher enables automatic updates. Preserve checks every 30 minutes and at sign-in, running hidden with the current signed-in user's limited privileges. Do not require administrator privileges or switch to unattended system-account collection.
- Scheduled tasks are specific to the app folder and avoid overlapping instances. Disabling updates keeps the archive. Moving the app requires disabling and re-enabling scheduling at the new location.

## Where to check and how to validate

- `tracker.py`: collection, storage, source validation, SoCLaaS processing, report generation, account protection, and command actions.
- `view.html`: search, eligibility/type/deadline filters, sorting, Singapore expiry, and presentation.
- `Launch.ps1`, `Schedule.ps1`, `Run-scheduled.ps1`, and numbered `.cmd` files: setup and scheduled/manual controls.
- `test_tracker.py`, `test_opportunities.py`, `test_events.py`: regression coverage for storage/retries, role separation, source evidence, links, dates, event timing, and report safety. `example_fixture.py` and `event_fixture.py` supply fictional examples.
- `README.md` and `START HERE.txt`: user-facing behavior and operating limits. Keep them consistent with any approved behavior change.

For code changes, run `.\.venv\Scripts\python.exe -m unittest -v` and add focused regression coverage where behavior changes. For filter or layout changes, also inspect generated fictional reports and exercise the affected browser interaction; Python tests alone do not execute browser JavaScript. Generate a safe preview with `.\.venv\Scripts\python.exe tracker.py demo`.

Do not use real credentials, sync private channels, alter the user's scheduled tasks, or inspect private archives merely to validate a code/documentation change. State clearly when live Telegram, SoCLaaS, DPAPI, scheduling, or browser behavior was not exercised. Do not remove or weaken regression tests to make an unapproved behavior change pass.
