# Metrics catalog

Every metric `scripts/build_wrapped.py` computes. "Needs" names the record fields beyond the required ones (company, event, date). A slide is skipped when its data is missing or below the threshold.

## Volume and pace
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Applications sent (confirmations + rejections with no confirmation) | `applications` | — | always |
| Companies contacted | `companies` | — | always |
| First application of the period | `first_application` | — | with applications |
| Applications per month, busiest month | `apps_by_month`, `busiest_app_month` | — | ≥5 applications |
| Longest daily applying streak | `app_streak` | — | streak ≥2 days |
| Most applications in one day | `max_apps_one_day` | — | ≥3 in a day |
| Weekend applications | `weekend_apps` | — | ≥3 |
| Late-night applications (10 PM–5 AM) | `night_apps` | time in `date` | ≥3 |

## Outcomes and funnel
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Rejections, rejection rate | `rejections`, `rejection_rate` | — | ≥1 rejection |
| Companies that replied, response rate | `responded`, `response_rate` | — | always |
| Interviews, interview rate | `interviews`, `interview_rate` | — | always (funnel) |
| Offers, interview-to-offer rate | `offers`, `offer_rate` | — | always (funnel) |
| Rejections by stage | `stages` | `stage` | ≥3 rejections |
| Final-round rejections ("so close") | `final_rounds` | `stage` | ≥1 |
| Ghosted (no reply after 30 days) / still waiting | `ghosted`, `still_waiting` | — | ≥1 ghosted |

## Companies and roles
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Top rejecter | `top_rejecter` | — | a company rejected ≥2 times |
| Top 5 rejecting companies | `top_companies` | — | ≥3 companies |
| Companies applied to more than once | `repeat_companies` | — | ≥1 and no comeback |
| Comeback: rejected, later interview or offer | `comeback` | — | found |
| Most-chased role titles | `top_roles` | `role` | ≥2 titles |

## Speed
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Fastest rejection (days) | `fastest_no` | — | ≥1 linked rejection |
| Rejections within 1 day | `auto_rejections` | — | on fastest slide if ≥2 |
| Typical (median) days to a rejection | `median_days_to_no` | — | ≥3 rejections |
| Average days to any reply | `avg_days_to_reply` | — | full stats |
| Total days spent waiting | `total_wait_days` | — | with median slide |
| Longest wait for any reply | `longest_wait` | — | >0 days |

## Calendar
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Rejections per month, peak month | `by_month`, `busiest_month` | — | ≥3 rejections |
| Rejections per weekday, peak weekday | `by_weekday`, `top_weekday` | — | ≥5 rejections |
| Weekend rejections | `weekend_rejections` | — | on weekday slide |
| Toughest day (most rejections in one day) | `worst_day` | — | ≥2 in a day |
| Longest stretch without a rejection | `calm_streak` | — | ≥7 days |
| Late-night rejections, most common hour | `late_rejections`, `top_rejection_hour` | time in `date` | ≥2 |
| First and last rejection | `first_rejection`, `last_rejection` | — | first shown on rejections slide |

## Words and channels
| Metric | Key | Needs | Slide shown when |
|---|---|---|---|
| Most-heard rejection line | `top_phrase` | `phrase` | ≥1 |
| Number of different rejection lines | `distinct_phrases` | `phrase` | ≥3, on phrase slide |
| Human-written vs automated rejections | `human_rejections`, `automated_rejections` | `automated` | any known |
| Rejections with real feedback | `feedback_count` | `feedback` | ≥1 |
| Top application platforms | `platforms` | `platform` | ≥2 platforms |
| Languages of the hunt | `languages` | `language` | ≥2 languages |

## Persona
First rule that matches: The Closer (an offer) · The Comeback Kid · The Final Boss (≥2 final rounds) · The Conversation Starter (many interviews) · The Night Owl (≥30% late-night applications) · The Speedrunner (mostly instant auto-rejections) · The Polyglot (≥3 languages) · The Ghost Whisperer (>40% ghosted) · The Weekend Warrior (≥35% weekend applications) · The Persistent One (≥50 applications) · The Explorer (default).
