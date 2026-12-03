#!/usr/bin/env python3
"""Regression tests for build_wrapped.py. Standard library only.

Run from the repository root:  python3 tests/run_tests.py
Each fixture is fictional. Expected headline numbers live in tests/expected.json;
after an intended change to the stats, refresh them with --update and review the diff.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/rejection-wrapped/scripts/build_wrapped.py"
FIXTURES = ROOT / "tests/fixtures"
EXPECTED = ROOT / "tests/expected.json"
TODAY = "2026-12-03"
HEADLINE = ["applications", "companies", "rejections", "interviews", "offers", "ghosted",
            "still_waiting", "rejection_rate", "response_rate", "fastest_no", "longest_wait",
            "top_rejecter", "median_days_to_no", "persona"]
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def build(fixture, out):
    p = subprocess.run([sys.executable, "-I", str(SCRIPT), str(fixture), str(out), "--today", TODAY, "--name", "Test"],
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def check(name, fixture, expected, update):
    errors = []
    records = json.loads(fixture.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out.html"
        code, stdout, stderr = build(fixture, out)
        if not records:
            if code == 0:
                errors.append("empty input should exit non-zero")
            return errors, None
        if code != 0:
            return [f"exit {code}: {stderr.strip()[-300:]}"], None
        stats = json.loads(stdout)
        html = out.read_text(encoding="utf-8")
    head = {k: stats.get(k) for k in HEADLINE}
    # invariants that must hold for any input
    n_rej = len({(r["company"], r.get("role"), r["date"][:10]) for r in records if r["event"] == "rejected"})
    if stats["rejections"] != n_rej:
        errors.append(f"rejections {stats['rejections']} != rejected records {n_rej}")
    for k in ("rejection_rate", "response_rate", "interview_rate", "offer_rate"):
        if not 0 <= (stats.get(k) or 0) <= 100:
            errors.append(f"{k} out of range: {stats.get(k)}")
    if "{{" in html or "__STATS__" in html:
        errors.append("template placeholder left in page")
    if EMAIL.search(html):
        errors.append("page contains an email address")
    if "<script src=" in html or re.search(r'href="https?://', html):
        errors.append("page loads an external resource")
    if not update:
        exp = expected.get(name)
        if exp is None:
            errors.append("no expected values; run with --update")
        else:
            for k, v in exp.items():
                if head.get(k) != v:
                    errors.append(f"{k}: got {head.get(k)!r}, expected {v!r}")
    return errors, head


def main():
    update = "--update" in sys.argv
    expected = json.loads(EXPECTED.read_text()) if EXPECTED.exists() else {}
    new, failed = {}, 0
    for fixture in sorted(FIXTURES.glob("*.json")):
        name = fixture.stem
        errors, head = check(name, fixture, expected, update)
        if head is not None:
            new[name] = head
        print(("FAIL " if errors else "ok   ") + name)
        for e in errors:
            print("     - " + e)
        failed += bool(errors)
    if update:
        EXPECTED.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {EXPECTED.relative_to(ROOT)}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
