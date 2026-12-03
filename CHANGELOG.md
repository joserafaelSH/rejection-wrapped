# Changelog

## 1.0.1 — 2026-12-03

Packaging fixes for plugin directory validation. The story page is unchanged.

- The story page template is now a Markdown file with the HTML in a fenced block, which the build script reads.
- Removed an unrecognized field from `.mcp.json`.
- Re-compressed the preview image without changing its pixels.
- Updated the GitHub Actions used by the tests.

## 1.0.0 — 2026-12-03

First public release.

- **Leaner Gmail scan.** Searches hiring-platform senders first, then LinkedIn Easy Apply, then phrase queries with noise exclusions for job alerts and newsletters. Reads dates and snippets with compact thread reads, and opens a full email only when the snippet doesn't settle it. Covers more platforms: Recruitee, Rippling, InHire, Teamtailor, BambooHR, Personio and more.
- **Sharper classification**, from a real inbox: look-alike "thanks for your interest" templates, closed or frozen roles, online assessments as interviews, withdrawn applications, talent-pool re-invites, "finish your application" reminders, document requests and internal-mobility applications.
- **Check step.** Doubtful threads are put to the user as a quick question before the story is built.
- **Empty scans** end with a clear message instead of an empty story.
- **Tests.** Fictional fixtures, expected headline numbers, privacy and self-containment checks, and a GitHub Actions workflow.
- Author, homepage and install instructions filled in.

## 0.2.0 — 2026-12-03

- 30+ new metrics: response rate, interview and offer rates, rejections by stage, final rounds, median wait, total days waiting, rejections within a day, applying streak, biggest application day, weekend and late-night activity, peak rejection weekday, toughest day, longest rejection-free stretch, late-night rejections, comeback companies, repeat applications, top roles, platforms, languages, human vs automated rejections, rejections with feedback, distinct rejection lines.
- Optional record fields: time of day, platform, language, automated, feedback.
- New slides for each group, plus a scrollable "full stats" screen with a replay button.
- Four new personas: The Comeback Kid, The Night Owl, The Polyglot, The Weekend Warrior.
- `references/metrics.md`: catalog of every metric, the data it needs, and when its slide appears.

## 0.1.0 — 2026-12-03

First release.

- Rejection Wrapped skill: searches Gmail (English, Portuguese, Spanish and common hiring platforms) for application confirmations, rejections, interview invites and offers.
- Classifies each email and tags rejections by stage: application, after interview, final round.
- Stats script: applications, rejection rate, interview and offer funnel, top rejecter, fastest "no", longest wait, ghosting (30+ days), rejections by month, most-heard rejection line, job-hunt persona.
- Tap-through story page with 13 slides, keyboard and touch navigation, no external resources.
- Read-only Gmail access; output published privately as an artifact, or saved as an HTML file in Claude Code.
