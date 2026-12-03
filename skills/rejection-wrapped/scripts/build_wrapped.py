#!/usr/bin/env python3
"""Turn classified job-email records into a Wrapped-style HTML story.

Usage: build_wrapped.py records.json out.html [--title T] [--name N] [--today YYYY-MM-DD]
Prints a JSON summary of the computed stats to stdout.

Record fields (see references/classification.md):
  company, role, event (applied|rejected|interview|offer), date (YYYY-MM-DD or YYYY-MM-DDTHH:MM, local time),
  stage, phrase, thread_id, platform, language, automated (bool), feedback (bool)
"""
import argparse, json, re, statistics, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "wrapped-template.md"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
GHOST_DAYS = 30
LANG_NAMES = {"en": "English", "pt": "Portuguese", "es": "Spanish", "fr": "French", "de": "German", "it": "Italian"}


def load_template():
    """Return the page source held in the ```html block of the template file."""
    text = TEMPLATE.read_text(encoding="utf-8")
    return text.split("```html\n", 1)[1].rsplit("\n```", 1)[0] + "\n"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def parse_dt(s):
    """Return (date, hour or None)."""
    s = str(s or "").strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(s[:len(datetime(2000, 1, 1).strftime(fmt))], fmt)
            return dt.date(), (dt.hour if "H" in fmt else None)
        except ValueError:
            continue
    return None, None


def as_bool(v):
    if isinstance(v, bool):
        return v
    if v is None:
        return None
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def load(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        raw = raw.get("records", [])
    seen, out = set(), []
    for r in raw:
        ev = norm(r.get("event"))
        if ev not in {"applied", "rejected", "interview", "offer"} or not r.get("company"):
            continue
        d, hour = parse_dt(r.get("date"))
        key = (norm(r["company"]), norm(r.get("role")), ev, d, r.get("thread_id") if ev != "interview" else None)
        if key in seen:
            continue
        seen.add(key)
        out.append({
            "company": r["company"].strip(), "ckey": norm(r["company"]), "role": (r.get("role") or "").strip(),
            "event": ev, "stage": norm(r.get("stage")) or None, "date": d, "hour": hour,
            "phrase": (r.get("phrase") or "").strip(), "platform": (r.get("platform") or "").strip(),
            "language": norm(r.get("language"))[:2] or None,
            "automated": as_bool(r.get("automated")), "feedback": as_bool(r.get("feedback")),
        })
    out.sort(key=lambda r: (r["date"] or date.min, r["hour"] or 0))
    return out


def find_application(apps, rec):
    """Latest application for the same company (prefer same role) on or before rec's date."""
    cands = [a for a in apps.get(rec["ckey"], []) if a["date"] and rec["date"] and a["date"] <= rec["date"]]
    same_role = [a for a in cands if rec["role"] and norm(a["role"]) == norm(rec["role"])]
    pool = same_role or cands
    return pool[-1] if pool else None


def longest_run(days):
    """Longest run of consecutive calendar days in a set of dates -> (length, start, end)."""
    best = (0, None, None)
    ds = sorted(set(days))
    i = 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] - ds[j] == timedelta(days=1):
            j += 1
        if j - i + 1 > best[0]:
            best = (j - i + 1, ds[i], ds[j])
        i = j + 1
    return best


def iso(d):
    return d.isoformat() if d else None


def pct(a, b):
    return round(100 * a / b) if b else 0


def title_role(s):
    return " ".join(w if any(c.isupper() for c in w) else w.capitalize() for w in s.split())


def compute(records, today):
    apps = defaultdict(list)
    for r in records:
        if r["event"] == "applied":
            apps[r["ckey"]].append(r)
    applied = [r for r in records if r["event"] == "applied"]
    rejections = [r for r in records if r["event"] == "rejected"]
    interviews = [r for r in records if r["event"] == "interview"]
    offers = [r for r in records if r["event"] == "offer"]

    # --- Link replies to applications
    backfilled = 0
    waits = []                      # (days, company, kind)
    replied_apps = set()            # id() of application records that got any reply
    for r in rejections + interviews + offers:
        a = find_application(apps, r)
        if a is None:
            if r["event"] == "rejected":
                backfilled += 1
            continue
        replied_apps.add(id(a))
        waits.append(((r["date"] - a["date"]).days, r["company"], r["event"]))
    n_apps = len(applied) + backfilled

    # --- Ghosting
    later = defaultdict(list)
    for r in records:
        if r["event"] != "applied" and r["date"]:
            later[r["ckey"]].append(r["date"])
    ghosted, still_waiting = [], 0
    for a in applied:
        if not a["date"] or any(d >= a["date"] for d in later.get(a["ckey"], [])):
            continue
        if (today - a["date"]).days > GHOST_DAYS:
            ghosted.append(a["company"])
        else:
            still_waiting += 1

    interviewed = {r["ckey"] for r in interviews} | {r["ckey"] for r in rejections if r["stage"] in ("after_interview", "final_round")}
    offer_cos = {r["ckey"] for r in offers}

    # --- Companies
    rej_by_co = Counter(r["company"] for r in rejections)
    top = rej_by_co.most_common(1)[0] if rej_by_co and rej_by_co.most_common(1)[0][1] >= 2 else None
    apps_by_co = Counter(a["company"] for a in applied)
    repeat_cos = [{"company": c, "count": n} for c, n in apps_by_co.most_common() if n >= 2]
    comeback = None
    for ck in sorted({r["ckey"] for r in rejections}):
        first_rej = min(r["date"] for r in rejections if r["ckey"] == ck and r["date"])
        good = [r for r in interviews + offers if r["ckey"] == ck and r["date"] and r["date"] > first_rej]
        if good:
            g = min(good, key=lambda r: r["date"])
            comeback = {"company": g["company"], "event": g["event"], "days": (g["date"] - first_rej).days}
            break
    final_rounds = [r["company"] for r in rejections if r["stage"] == "final_round"]

    # --- Speed
    rej_waits = [w for w in waits if w[2] == "rejected"]
    fastest = min(rej_waits, key=lambda w: w[0]) if rej_waits else None
    longest = max(waits, key=lambda w: w[0]) if waits else None
    rej_days = [w[0] for w in rej_waits]
    reply_days = [w[0] for w in waits]
    auto_rej = sum(1 for d in rej_days if d <= 1)

    # --- Calendar
    rej_month = [0] * 12
    app_month = [0] * 12
    rej_wd = [0] * 7
    for r in rejections:
        if r["date"]:
            rej_month[r["date"].month - 1] += 1
            rej_wd[r["date"].weekday()] += 1
    for a in applied:
        if a["date"]:
            app_month[a["date"].month - 1] += 1
    busiest = max(range(12), key=lambda i: rej_month[i]) if any(rej_month) else None
    busiest_app = max(range(12), key=lambda i: app_month[i]) if any(app_month) else None
    top_wd = max(range(7), key=lambda i: rej_wd[i]) if any(rej_wd) else None

    app_days = Counter(a["date"] for a in applied if a["date"])
    streak = longest_run(app_days.keys())
    max_app_day = app_days.most_common(1)[0] if app_days else None
    rej_days_c = Counter(r["date"] for r in rejections if r["date"])
    worst_day = rej_days_c.most_common(1)[0] if rej_days_c else None
    rej_dates = sorted(rej_days_c)
    calm = None
    for a, b in zip(rej_dates, rej_dates[1:]):
        gap = (b - a).days - 1
        if calm is None or gap > calm["days"]:
            calm = {"days": gap, "from": iso(a), "to": iso(b)}
    weekend_rej = sum(1 for r in rejections if r["date"] and r["date"].weekday() >= 5)
    weekend_apps = sum(1 for a in applied if a["date"] and a["date"].weekday() >= 5)
    timed_rej = [r for r in rejections if r["hour"] is not None]
    timed_apps = [a for a in applied if a["hour"] is not None]
    late_rej = sum(1 for r in timed_rej if r["hour"] >= 22 or r["hour"] < 6)
    night_apps = sum(1 for a in timed_apps if a["hour"] >= 22 or a["hour"] < 5)
    rej_hours = Counter(r["hour"] for r in timed_rej)
    top_hour = rej_hours.most_common(1)[0][0] if rej_hours else None

    # --- Words
    phrases = Counter(norm(r["phrase"]).strip(" .!") for r in rejections if r["phrase"])
    top_phrase = phrases.most_common(1)[0] if phrases else None

    # --- Roles, platforms, languages, humans
    roles, role_label = Counter(), {}
    for a in applied:
        if a["role"]:
            k = norm(a["role"]); roles[k] += 1; role_label.setdefault(k, title_role(a["role"].strip()))
    roles = Counter({role_label[k]: n for k, n in roles.items()})
    plat_src = [a for a in applied if a["platform"]] or [r for r in records if r["platform"]]
    platforms = Counter(r["platform"] for r in plat_src)
    langs = Counter(LANG_NAMES.get(r["language"], r["language"].upper()) for r in records if r["language"])
    auto_known = [r for r in rejections if r["automated"] is not None]
    human_rej = sum(1 for r in auto_known if r["automated"] is False)
    feedback = sum(1 for r in rejections if r["feedback"])

    stages = Counter(r["stage"] or "application" for r in rejections)
    n_rej = len(rejections)
    responded = len(replied_apps) + backfilled
    ghost_ratio = len(ghosted) / n_apps if n_apps else 0

    # --- Persona (first match wins)
    if offer_cos:
        persona = ("The Closer", "You turned the hunt into an offer. Every no before it was a rehearsal.")
    elif comeback:
        persona = ("The Comeback Kid", "A company said no, then came back for you. That's growth.")
    elif stages.get("final_round", 0) >= 2:
        persona = ("The Final Boss", "You keep reaching the last round. You're the one they agonise over.")
    elif len(interviewed) >= max(3, n_apps * 0.2):
        persona = ("The Conversation Starter", "Recruiters want to talk to you. The interviews are coming in.")
    elif timed_apps and night_apps >= max(5, len(timed_apps) * 0.3):
        persona = ("The Night Owl", "Most of your applications went out after dark. Cover letters by moonlight.")
    elif fastest and fastest[0] <= 2 and stages.get("application", 0) >= n_rej * 0.7:
        persona = ("The Speedrunner", "Applicant tracking bots replied faster than humans ever could. Their loss.")
    elif len(langs) >= 3:
        persona = ("The Polyglot", "You job-hunted in " + str(len(langs)) + " languages. Borders don't stop you.")
    elif ghost_ratio > 0.4:
        persona = ("The Ghost Whisperer", "Half the internet went quiet on you. You kept applying anyway.")
    elif applied and weekend_apps >= len(applied) * 0.35:
        persona = ("The Weekend Warrior", "Saturdays and Sundays were application days. Dedication.")
    elif n_apps >= 50:
        persona = ("The Persistent One", "Fifty-plus shots taken. Volume is how hunts are won.")
    else:
        persona = ("The Explorer", "You tested the waters across different companies and roles.")

    first_app = applied[0] if applied else None
    first_rej = rejections[0] if rejections else None
    last_rej = rejections[-1] if rejections else None

    return {
        # Volume
        "applications": n_apps,
        "companies": len({r["ckey"] for r in records}),
        "busiest_app_month": {"m": MONTHS[busiest_app], "n": app_month[busiest_app]} if busiest_app is not None else None,
        "apps_by_month": [{"m": MONTHS[i], "n": app_month[i]} for i in range(12)],
        "app_streak": {"days": streak[0], "from": iso(streak[1]), "to": iso(streak[2])} if streak[0] else None,
        "max_apps_one_day": {"date": iso(max_app_day[0]), "n": max_app_day[1]} if max_app_day else None,
        "weekend_apps": weekend_apps,
        "night_apps": night_apps if timed_apps else None,
        "first_application": {"company": first_app["company"], "date": iso(first_app["date"])} if first_app else None,
        # Outcomes
        "rejections": n_rej,
        "rejection_rate": pct(n_rej, n_apps),
        "responded": responded,
        "response_rate": pct(responded, n_apps),
        "interviews": len(interviewed),
        "interview_rate": pct(len(interviewed), n_apps),
        "offers": len(offer_cos),
        "offer_rate": pct(len(offer_cos), len(interviewed)),
        "stages": {k: stages.get(k, 0) for k in ("application", "after_interview", "final_round")},
        "final_rounds": final_rounds,
        "ghosted": len(ghosted),
        "still_waiting": still_waiting,
        # Speed
        "fastest_no": {"company": fastest[1], "days": fastest[0]} if fastest else None,
        "auto_rejections": auto_rej,
        "median_days_to_no": round(statistics.median(rej_days)) if rej_days else None,
        "avg_days_to_reply": round(statistics.mean(reply_days), 1) if reply_days else None,
        "total_wait_days": sum(reply_days),
        "longest_wait": {"company": longest[1], "days": longest[0], "kind": longest[2]} if longest else None,
        # Calendar
        "by_month": [{"m": MONTHS[i], "n": rej_month[i]} for i in range(12)],
        "busiest_month": {"m": MONTHS[busiest], "n": rej_month[busiest]} if busiest is not None else None,
        "by_weekday": [{"m": WEEKDAYS[i], "n": rej_wd[i]} for i in range(7)],
        "top_weekday": {"d": WEEKDAYS[top_wd], "n": rej_wd[top_wd]} if top_wd is not None else None,
        "worst_day": {"date": iso(worst_day[0]), "n": worst_day[1]} if worst_day else None,
        "calm_streak": calm,
        "weekend_rejections": weekend_rej,
        "late_rejections": late_rej if timed_rej else None,
        "top_rejection_hour": top_hour,
        "first_rejection": {"company": first_rej["company"], "date": iso(first_rej["date"])} if first_rej else None,
        "last_rejection": {"company": last_rej["company"], "date": iso(last_rej["date"])} if last_rej else None,
        # Companies and roles
        "top_rejecter": {"company": top[0], "count": top[1]} if top else None,
        "top_companies": [{"company": c, "count": n} for c, n in rej_by_co.most_common(5)],
        "repeat_companies": repeat_cos[:5],
        "comeback": comeback,
        "top_roles": [{"role": r, "count": n} for r, n in roles.most_common(5)],
        # Words and channels
        "top_phrase": {"text": top_phrase[0], "count": top_phrase[1]} if top_phrase else None,
        "distinct_phrases": len(phrases),
        "platforms": [{"name": p, "count": n} for p, n in platforms.most_common(5)],
        "languages": [{"name": l, "count": n} for l, n in langs.most_common()],
        "human_rejections": human_rej if auto_known else None,
        "automated_rejections": (len(auto_known) - human_rej) if auto_known else None,
        "feedback_count": feedback,
        "persona": {"name": persona[0], "blurb": persona[1]},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records")
    ap.add_argument("out")
    ap.add_argument("--title", default=None)
    ap.add_argument("--name", default="")
    ap.add_argument("--today", default=None)
    a = ap.parse_args()
    today = parse_dt(a.today)[0] if a.today else date.today()
    records = load(a.records)
    if not records:
        sys.exit("No usable records found.")
    stats = compute(records, today)
    stats["title"] = a.title or f"Your {today.year} Job Hunt, Wrapped"
    stats["name"] = a.name
    stats["year"] = today.year
    html = load_template()
    payload = json.dumps(stats, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace("/*__DATA__*/null", payload).replace("__TITLE__", stats["title"].replace("<", "&lt;"))
    Path(a.out).write_text(html, encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
