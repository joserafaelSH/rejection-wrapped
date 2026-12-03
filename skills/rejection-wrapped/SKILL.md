---
name: rejection-wrapped
description: "This skill should be used when the user asks for their \"rejection wrapped\", \"job search wrapped\", \"job hunt recap\", \"how many rejections did I get\", \"find my job rejections in Gmail\", \"count my job applications\", or wants a Wrapped-style year-in-review of job applications, rejections, denials and failed interviews found in their email.\n"
metadata:
  version: "1.0.0"
---

# Rejection Wrapped

Search the user's Gmail for job application emails, classify each reply (applied, rejected, interview, offer), compute stats with code, and publish a Wrapped-style year-in-review story page. Tone: playful, warm, never mocking. Rejections are a normal part of a job hunt; the closing slide always reframes them as effort and resilience.

## Ground rules

- Read-only. Never label, archive, trash, reply to, forward or draft anything in Gmail.
- Use only the Gmail connector's read tools (search threads, get thread/message). Before anything else, check that they are available. If they are missing, tell the user this plugin needs the Gmail connector, ask them to connect Gmail in Claude's connector settings, and stop.
- Keep the result private. Publish the artifact (artifacts start private) but do not suggest sharing it, and never put full email bodies, recruiter names or email addresses on the page. Company names, role titles, dates and one short paraphrased rejection line per company are fine.
- Do all counting and date arithmetic in `scripts/build_wrapped.py`, never by hand.

## Workflow

### 1. Settle the period

Default to the current calendar year (Jan 1 to today). If the user named a period ("last 6 months", "2025"), use that. Do not ask unless the request is ambiguous.

### 2. Search Gmail

Follow `references/gmail-queries.md` in its order: hiring-platform senders first, then LinkedIn Easy Apply, then the phrase queries with the noise exclusions. Each query gets the date bounds `after:YYYY/MM/DD before:YYYY/MM/DD` (`before:` is exclusive). Include the Portuguese and Spanish queries: many users apply in more than one language. Page through every result set and de-duplicate by thread id.

Keep the scan lean so a large inbox fits: skip senders that are obviously not employers without opening them, read dates and snippets with `get_thread` in `MINIMAL` format, run independent calls in parallel, and open a full body only when the snippet cannot settle the class.

### 3. Classify

For each thread, decide from the subject, sender and snippet; open the thread with `get_thread` only when the snippet is not decisive. Follow `references/classification.md` for the rules, the look-alike templates and the edge cases (newsletters, job alerts, talent-pool re-invites, withdrawn applications, "finish your application" reminders, etc. are NOT events).

Write one record per event to `records.json` in the working directory:

```json
{"company": "Acme", "role": "Data Analyst", "event": "rejected",
 "stage": "after_interview", "date": "2026-03-14T22:41", "thread_id": "18c...",
 "phrase": "decided to move forward with other candidates",
 "platform": "Greenhouse", "language": "en", "automated": true, "feedback": false}
```

Required:
- `company`, `event` (`applied` | `rejected` | `interview` | `offer`), `date`, `thread_id`
- `date`: the email's date in the user's local time, `YYYY-MM-DDTHH:MM` when the time is known (enables the time-of-day metrics), otherwise `YYYY-MM-DD`

Fill whenever the email shows it (each unlocks extra metrics; leave out rather than guess):
- `role`: job title as written in the email
- `stage` (rejections): `application` (no interview happened) | `after_interview` | `final_round`
- `phrase` (rejections): the core rejection line, paraphrased, under 12 words
- `platform`: where the application went through: the ATS or job site in the sender or links (Greenhouse, Lever, Workday, Gupy, LinkedIn Easy Apply, Indeed, company site…)
- `language`: two-letter code of the email's language (`en`, `pt`, `es`…)
- `automated` (rejections): `true` for no-reply / template mail, `false` when signed by a named person writing to the user
- `feedback` (rejections): `true` only when the email gives a concrete reason or advice beyond the template
- Normalize company names (strip "Inc.", "Careers", "Talent Team", ATS names like Greenhouse/Lever/Gupy/Workday; use the employer, not the ATS).

Save progress to the file as you go so a long scan is not lost.

### 4. Check the doubtful ones

Before building, if any threads were doubtful (internal-mobility applications, closed or frozen roles, look-alike templates you could not settle, withdrawn applications), ask the user about them in one AskUserQuestion call (up to 4 questions; group similar threads), with your proposed call as the first, recommended option. If the user is not there to answer, or no question tool exists, keep your proposed calls and list them in the final reply.

### 5. Compute and build

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/rejection-wrapped/scripts/build_wrapped.py" \
  records.json rejection-wrapped.html --title "Your 2026 Job Hunt, Wrapped" --name "<first name if known>"
```

The script de-duplicates, links each reply to its application, computes every metric listed in `references/metrics.md`, and injects them into `assets/wrapped-template.html`. It prints a JSON summary; read it to write the chat reply. If the scan found no job emails at all, the script exits with "No usable records found.": do not publish anything; tell the user no application emails turned up for the period and offer a wider period or a company name to search for. If the path variable is unset, locate the script next to this SKILL.md.

### 6. Publish and report

If an artifact tool is available, publish `rejection-wrapped.html` as an artifact (call its guide first if it has one). Otherwise (e.g. Claude Code), keep the file and tell the user where it is so they can open it in a browser. In the reply give the headline in two or three sentences: applications, rejections, interviews, and the one fun stat (e.g. fastest rejection). List any threads that were ambiguous and how they were counted, so the user can correct them; if the LinkedIn Easy Apply query found nothing, say those applications may be missing. Offer to rerun with corrections.

## The story page

The page has up to 30 slides grouped as: intro → volume and pace → outcomes and funnel → companies → speed → calendar → words and channels → persona → closing → a scrollable "full stats" screen. Slides whose data is missing or too thin are left out automatically, so a small inbox still gets a clean story. `references/metrics.md` lists every metric, the record fields it needs, and the slide that shows it.
