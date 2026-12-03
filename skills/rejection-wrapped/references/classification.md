# Classifying job emails

## Events

| Event | Signals |
|---|---|
| `applied` | Confirmation that an application was received or submitted. Date = email date. |
| `rejected` | Employer says the candidate will not proceed, the role is filled/closed for them, or they were "kept on file" instead of advancing. |
| `interview` | Invitation to schedule a screen, interview, assessment or case. One record per company per round is enough; the script only needs to know an interview happened. |
| `offer` | Explicit offer or offer letter. |

## Rejection stage

- `application`: no interview record or interview mention exists for that company before the rejection.
- `after_interview`: the email references a conversation, interview, assessment, or "meeting the team", or an earlier `interview` record exists.
- `final_round`: the email mentions final round, final interview, last stage, "you were a strong finalist", or similar.

## Not events (skip)

- Job alerts and recommendations ("jobs you may like", "new jobs matching").
- LinkedIn "your application was viewed" / "was sent" notifications — count "was sent" as `applied` only if no ATS confirmation exists for that company.
- Recruiter cold outreach the user never answered.
- Newsletters, marketing from ATS vendors, account/password emails.
- Rejections for things that are not jobs (school admissions, grants, apartment rentals) unless the user asked for them.

## Look-alikes: read past the greeting

Many ATS templates open with the same "Thank you for your interest in X" line whether they confirm or reject. Classify by the sentence after it, not by the subject. Open the plain-text body when the snippet stops before the verdict.

| Looks like | Actually | Tell-tale |
|---|---|---|
| "Thanks for your interest in X!" | `rejected` | "decided not to proceed", "not a fit this time" |
| "Agradecemos seu interesse na X" | `applied` | "só forneceremos feedback aos pré-selecionados" (only shortlisted hear back) |
| "Application Follow Up" | `rejected` | "move forward with other candidates" |
| "An update on your application" / "Important information about your application" | usually `rejected` | check the body |
| "Feedback do processo seletivo" / "Devolutiva" / "Retorno" | usually `rejected` | "decidimos não seguir", "não é a oportunidade ideal" |

## Edge cases from real inboxes

- **Role closed, frozen or filled** ("we've decided to close the role", "vaga congelada", "position recently filled"): `rejected`, stage `application` unless an interview happened. Put the reason in `phrase` so the story doesn't read it as personal.
- **Online assessments, coding challenges, take-home tests** (Amazon OA, HackerRank or Codility invites, "teste técnico"): `interview`. Reminders to finish the same assessment are not new events; "assessment completed" confirmations are not events.
- **Assessment then rejection:** if the rejection follows an assessment or mentions it, stage `after_interview`.
- **Withdrawn by the user** ("you withdrew your application"): not an event. Do not count it as a rejection; list it for the user.
- **Talent-pool re-invites** ("você faz parte do nosso banco de talentos… candidate-se novamente"): not an event.
- **"Finish your application" / "Complete your application" reminders:** not an event; the application was never submitted.
- **Document or data requests** (ID, passport, portfolio, salary expectation forms) after applying: not an event; the application is still open.
- **Recruiter interest in your profile** sent through an ATS ("X tem interesse em seu perfil") with no application from the user: not an event.
- **Internal mobility** (applying inside your current employer, e.g. "vaga interna", JobLovers-style programs): ask the user whether to include these. If no one can answer, include them and list them in the reply.
- **Interview logistics** (calendar invites, "confirmamos seu agendamento", BrightHire or recording notices, recruiter out-of-office): one `interview` record per company per round, from the invitation; the rest are not separate events.
- **Two roles in one thread** (two confirmations under one thread id): one record per role, same thread id.

## Edge cases

- Same company, several roles: keep separate records with the `role` filled; the script links each application to the closest later outcome for that company + role, falling back to company only.
- A rejection with no matching application email: still record it; the script back-fills an application with unknown date.
- Auto-rejection within minutes of applying is valid and makes a great "fastest no".
- Ambiguous emails ("we'll be in touch", status updates): skip and list them for the user at the end.
- Phrase: paraphrase or trim to the core idea in under 12 words; do not copy whole sentences.

## Extra fields

- **Time:** use the email's sent time converted to the user's time zone. If only a date is available, give the date alone.
- **Platform:** read it from the sender domain or footer (greenhouse.io → Greenhouse, myworkday.com → Workday, gupy.io → Gupy, lever.co → Lever, ashbyhq.com → Ashby, smartrecruiters.com → SmartRecruiters, linkedin.com "Easy Apply" → LinkedIn Easy Apply, indeed.com → Indeed). Use "Company site" when the employer's own domain sends it.
- **Automated vs human:** no-reply senders, "do not reply" footers and template wording → `automated: true`. A named recruiter writing personally (uses the user's name and refers to their conversation) → `false`. Leave out when unsure.
- **Feedback:** `true` only when the email names a specific reason ("we needed more SQL experience") or offers advice or a feedback call. "Your profile doesn't match" alone is not feedback.
