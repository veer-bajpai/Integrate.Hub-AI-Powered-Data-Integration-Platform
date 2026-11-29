# IntegrateHub v2.1: Bento redesign + four new features

## How to apply

Copy the contents of this folder over your IntegrateHub repository root. Files that are not in this
zip stay as they are: `static/assets/logos/*`, `.env.example`, `data/sample_contacts.csv`,
`demo/data/*.csv`, `.gitignore` and `.dockerignore`. You can also run
`git apply integratehub-v2.1.patch` from the repo root instead of copying.

No new Python packages. The database migrates itself at startup: new tables and columns are added
and existing data is kept. Back up `data/integratehub.db` first anyway.

```powershell
uvicorn app.main:app --reload
python demo/seed_demo.py      # optional: fresh demo workspace (move the old db aside first)
```

## What changed

| File | Change |
| --- | --- |
| `app/main.py` | New tables (`alert_rules`, `alert_events`, `destination_deliveries`) and columns. Background scheduler. Shared `run_rest_sync` with retry/backoff. Review/merge, quality, alert and destination endpoints, plus `/api/overview` and `/api/funnel`. Rejected webhooks are now logged. |
| `static/index.html` | Overview rebuilt as design #16 (Bento). New nav items and views: Review queue, Data quality, Destinations. Schedules & uptime panel on Connectors. Montserrat font. |
| `static/features.js` | New file: all UI logic for the overview, review queue, quality/alerts, destinations and schedules. |
| `static/app.js` | Small hooks: new view titles and loaders, overview refresh, the assistant box now calls the real assistant endpoint. |
| `static/styles.css` | Bento theme tokens (light + dark) appended, plus styles for the new components. The old Frost rules are still there, overridden. |
| `README.md`, `docs/architecture.md` | Feature notes, API table rows, new env vars, limitations. |

## Fixes found on the way

- `GET /api/dashboard` returned each connector's `secret_encrypted` value to the browser. It now
  uses `connector_view`, like `/api/connectors`.
- The topbar always said "All systems operational", even with a failing feed. It now reflects real
  connector state and links to Connectors when something is degraded.
- Connector health showed a degraded feed as "99.0%" in green. It now shows "Degraded" and the next retry time.

## New settings (.env)

| Variable | Default | Purpose |
| --- | --- | --- |
| `SCHEDULER_ENABLED` | `1` | Scheduled syncs, retries and metric alerts. Use `0` for scripts and tests. |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | empty | Email alerts. Without them, email alerts are logged as not sent. |

## What was tested

Tested against the demo seed (58 records, 12 duplicates, 4 connectors) with stand-in versions of the
two demo CSVs, which were not in the attachment:

- **Seeder:** runs unchanged on the refactored sync code.
- **API:** every new endpoint was called, including the errors: wrong role (403/404), bad input
  (422), retry backoff, a forced scheduler run, alert delivery results, and a REST push to a local
  receiver (47 sent, then 0 on re-push).
- **Browser:** sign-in, every new view, a merge, auto-merge, adding and test-sending an alert rule,
  setting a schedule, retrying a feed, the assistant, dark mode and a 390 px phone width. No console
  errors. Screenshots are in `design/built-app-screenshots/`.

### Not tested against the real services

These need your OAuth apps and a live account:

- HubSpot upsert
- Google Sheets append
- Slack `chat.postMessage`
- SMTP email

The request formats follow each provider's API. Push one test record before a full run.

## Design files

- `design/round1-concepts/`: designs 01–10 (HTML + PNG). Four of them show "+8 vs prev 7d", which
  was wrong; the real comparison is lower than last week. Five show sync success as 94.4% (17 of 18
  runs), which was never calculated from your data.
- `design/round2-skill-built/`: designs 11–20, built only from the dashboard-design and
  ui-ux-pro-max skills.
- `design/chosen-16-bento/`: the chosen direction.
- `design/gen.py`, `design/gen2.py`: the scripts that generate the mockups.
