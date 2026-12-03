# Rejection Wrapped

Turn your job hunt into a tap-through, year-in-review story. Claude reads your Gmail for application confirmations, rejections, interview invites and offers, classifies them, and builds a colorful slide story with 40+ metrics: applications sent, rejection and response rates, your interview funnel, how far you got before each "no", your fastest rejection and longest wait, who ghosted you, your peak rejection month and weekday, late-night rejections, the line recruiters used most, human vs automated rejections, the platforms and languages of your hunt, and your job-hunt persona. It ends with a full-stats screen. It ends on an encouraging note, because every rejection is proof you kept trying.

![Preview of Rejection Wrapped slides, made with fictional demo data](docs/preview.png)

*Preview made with fictional demo data.*

Searches cover English, Portuguese and Spanish emails, plus common hiring platforms such as Greenhouse, Lever, Workday, Ashby, SmartRecruiters and Gupy.

## Requirements

**Gmail connector (required).** Connect Gmail in Claude (Settings → Connectors) before using the plugin. If Gmail isn't connected, Claude tells you and stops.

## Install

**Claude (web, desktop and mobile):** find **Rejection Wrapped** in the plugin directory and select Install.

**Claude Code:**

```
/plugin install rejection-wrapped --marketplace joserafaelSH/rejection-wrapped
```

## How to use

Ask Claude things like:

- "Make my rejection wrapped"
- "Job search wrapped for 2026"
- "How many job rejections did I get in the last 6 months?"

By default it covers the current calendar year. Name a period to change it.

## What the plugin does, runs and sends

- **Reads Gmail only.** It uses the Gmail connector's search and read tools. It never labels, archives, deletes, drafts, replies to or forwards any email.
- **Runs one local script.** `skills/rejection-wrapped/scripts/build_wrapped.py` (Python 3, standard library only) computes the stats from the classified records and fills in the HTML template. It makes no network requests.
- **Sends nothing to third parties.** No data leaves Claude except through the Gmail connector you already authorized.
- **Output.** In Claude apps that support artifacts, the story is published as an artifact, which is private to you until you choose to share it. Elsewhere (for example Claude Code) it is saved as a local HTML file.

## How it works

1. **Search.** Claude runs a set of Gmail searches for the chosen period (see `references/gmail-queries.md`).
2. **Classify.** Each email becomes an event: applied, rejected, interview or offer. Job alerts, newsletters, talent-pool re-invites, withdrawn applications and "finish your application" reminders are skipped. Online assessments count as interviews; closed or filled roles count as rejections.
3. **Check.** Anything doubtful (internal-mobility applications, look-alike templates) is put to you as a quick question before the story is built, or listed at the end if you're away.
4. **Compute.** The script links each reply to its application and computes every number, so nothing is estimated.
5. **Present.** The stats fill a story of up to 30 slides that you tap through. Slides without enough data are skipped. See `skills/rejection-wrapped/references/metrics.md` for every metric.

## Limitations

- It only sees what reached your Gmail. Applications made through job sites that don't email you won't be counted. LinkedIn Easy Apply is only counted if LinkedIn's "application sent" emails are turned on; Claude tells you when it found none.
- Classification is done by Claude reading subjects and snippets, so an odd email can be miscounted. Tell Claude about any mistakes and it will rebuild the story.
- Large inboxes take a few minutes to scan.

## Try it without your inbox

`examples/sample-records.json` holds fictional demo data. To build a demo story locally:

```
python3 skills/rejection-wrapped/scripts/build_wrapped.py examples/sample-records.json demo.html --name Alex
```

## Tests

Fictional fixtures in `tests/fixtures/` cover an empty scan, a tiny inbox, an English-only inbox with an offer, and a typical mixed inbox. Run them from the repository root:

```
python3 tests/run_tests.py
```

The runner checks the headline numbers against `tests/expected.json` and checks that every page is self-contained and holds no email addresses. After an intended change to the stats, refresh the expected values with `--update` and review the diff. GitHub Actions runs the same tests on every push.

## Privacy

The story shows company names, role titles, counts, dates and short paraphrased rejection lines. It never includes email bodies, recruiter names or email addresses.

## Files

- `skills/rejection-wrapped/SKILL.md` — the workflow Claude follows
- `skills/rejection-wrapped/references/gmail-queries.md` — Gmail search queries
- `skills/rejection-wrapped/references/classification.md` — how emails are classified and what is skipped
- `skills/rejection-wrapped/references/metrics.md` — every metric, the data it needs, and when its slide appears
- `skills/rejection-wrapped/scripts/build_wrapped.py` — stats and page builder
- `skills/rejection-wrapped/assets/wrapped-template.md` — the story page source, HTML in a fenced block (no external resources)
- `tests/` — fictional fixtures, expected numbers and the test runner

## License

MIT
