"""AllThingsInvesting Big Picture: check changes to invbig.json and merge them in.

invbig.json is the site's lasting record of what has moved markets since 2020: dated events, the rules and conditions
still in place ("standing"), and a short recap per year and quarter. It only grows: entries are added or corrected by
id, never dropped by this script. The weekly cloud routine "TheBrogram · Big Picture" runs:

    python3 big_check.py --add /tmp/big.json [--file invbig.json]

Nothing is written unless every check passes. `python3 big_check.py --file invbig.json` checks the whole file.
Uses the word, jargon, advice, outlet and reading-level rules of news_check.py (kept next to it).

Change file (any of the three keys):
  {"events": [{"id": "2020-03-15-fed-cuts-to-zero",       # date + short slug, lowercase, unique
               "date": "2020-03-15",                       # the day it happened
               "topic": one of news_check.TOPICS,
               "level": "major" | "notable",               # major: belongs in the story of the year; notable: of the month/quarter
               "headline": "...", "summary": "...", "why": "...",   # 90 chars / 25 to 80 words / at most 35 words
               "companies": [], "official": true,
               "sources": [{"outlet": "Federal Reserve", "url": "https://...", "published": "2020-03-15"}]}],   # 1 to 3
   "standing": [{"id": "tariffs-2025", "title": "...", "since": "2025-04-02",
                 "status": "in effect" | "changed" | "ended", "status_note": "...",   # what is true now, at most 40 words
                 "summary": "...", "why": "...", "checked": "2026-12-05", "sources": [...]}],
   "recaps": {"2025": {"text": "...", "written": "2026-01-03"},       # 40 to 150 words; keys YYYY or YYYY-Qn
              "2026": {"text": "...", "written": "2026-12-05", "so_far": true}}}
"""
import argparse
import json
import os
import re
import sys
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from news_check import ADVICE, FORECAST_CHATTER, JARGON, TOPICS, grade, outlet_ok, words  # noqa: E402

START = date(2020, 1, 1)
MAX_NEW_EVENTS = 15        # per run of the weekly routine (the first fill is loaded with --bulk)
LEVELS = ("major", "notable")
STATUS = ("in effect", "changed", "ended")
# Forecasts are left out of this page altogether (Josh, 3 Dec 2026: only events that have happened).
PREDICT = r"\bwill (likely|probably)\b|\bis expected to\b|\bare expected to\b|\bcould soon\b|\bpoised to\b|\bon track to\b|\bforecasters? (say|expect)"


def _date(s):
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def _text_checks(tag, h, s, y, lo=25, hi=80):
    bad = []
    if not h or len(h) > 90:
        bad.append(f"{tag}: headline/title must be 1 to 90 characters (has {len(h)})")
    n = len(words(s))
    if not lo <= n <= hi:
        bad.append(f"{tag}: summary must be {lo} to {hi} words (has {n})")
    if y is not None and (not y or len(words(y)) > 35):
        bad.append(f'{tag}: "why" must be one sentence of at most 35 words')
    text = " ".join(x for x in (h, s, y or "") if x)
    for pat, swap in JARGON.items():
        m = re.search(pat, text, re.I)
        if m:
            bad.append(f'{tag}: jargon "{m.group(0)}": {swap}')
    for pat in ADVICE:
        m = re.search(pat, text, re.I)
        if m:
            bad.append(f'{tag}: reads as advice or a promise ("{m.group(0)}")')
    for pat, what in ((FORECAST_CHATTER, "analyst or strategist forecast"), (PREDICT, "prediction")):
        m = re.search(pat, text, re.I)
        if m:
            bad.append(f'{tag}: {what} ("{m.group(0)}"): this page records only what has happened')
    g = grade(s + " " + (y or ""))
    if g > 12:
        bad.append(f"{tag}: too hard to read (grade {g:.1f}; aim for 9 or lower)")
    return bad


def _source_checks(tag, srcs, lo_d=None, hi_d=None):
    bad = []
    if not isinstance(srcs, list) or not 1 <= len(srcs) <= 3:
        return [f"{tag}: needs 1 to 3 sources"]
    for src in srcs:
        u = str((src or {}).get("url", ""))
        if not re.match(r"https://[^\s/]+\.[^\s/]+/\S+", u):
            bad.append(f"{tag}: source url must be a full https link to the report ({u or 'missing'})")
        elif not outlet_ok(u):
            bad.append(f"{tag}: {u.split('/')[2]} is not on the list of outlets in news_check.py")
        if not str((src or {}).get("outlet", "")).strip():
            bad.append(f"{tag}: every source needs its outlet's name")
        p = _date((src or {}).get("published"))
        if not p:
            bad.append(f'{tag}: source "published" must be a date like 2020-03-15')
        elif (lo_d and p < lo_d) or (hi_d and p > hi_d):
            bad.append(f"{tag}: source dated {p} is outside {lo_d} to {hi_d}: it must report the event itself")
    return bad


def check_event(e, today):
    tag = f"event {e.get('id', '?')}"
    bad = []
    d = _date(e.get("date"))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]{3,60}", str(e.get("id", ""))):
        bad.append(f"{tag}: id must be the date plus a short lowercase slug, like 2020-03-15-fed-cuts-to-zero")
    if not d or not START <= d <= today:
        return bad + [f"{tag}: date must be between {START} and today"]
    if not str(e["id"]).startswith(d.isoformat()):
        bad.append(f"{tag}: id must start with its date")
    if e.get("topic") not in TOPICS:
        bad.append(f"{tag}: topic must be one of {TOPICS}")
    if e.get("level") not in LEVELS:
        bad.append(f'{tag}: level must be "major" or "notable"')
    bad += _text_checks(tag, str(e.get("headline", "")).strip(), str(e.get("summary", "")).strip(), str(e.get("why", "")).strip())
    bad += _source_checks(tag, e.get("sources"), d - timedelta(days=3), d + timedelta(days=60))
    cos = e.get("companies", [])
    if not isinstance(cos, list) or any(not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,6}", str(c)) for c in cos):
        bad.append(f"{tag}: companies must be a list of tickers like NVDA")
    return bad


def check_standing(s, today):
    tag = f"standing {s.get('id', '?')}"
    bad = []
    if not re.fullmatch(r"[a-z0-9-]{3,60}", str(s.get("id", ""))):
        bad.append(f"{tag}: id must be a short lowercase slug")
    since, chk = _date(s.get("since")), _date(s.get("checked"))
    if not since or since > today:
        bad.append(f"{tag}: since must be a past date")
    if not chk or chk > today:
        bad.append(f"{tag}: checked must be the date its status was last confirmed")
    if s.get("status") not in STATUS:
        bad.append(f"{tag}: status must be one of {STATUS}")
    note = str(s.get("status_note", "")).strip()
    if not note or len(words(note)) > 40:
        bad.append(f"{tag}: status_note must say what is true now, in at most 40 words")
    bad += _text_checks(tag, str(s.get("title", "")).strip(), str(s.get("summary", "")).strip(), str(s.get("why", "")).strip())
    for pat in list(JARGON) + ADVICE + [FORECAST_CHATTER, PREDICT]:
        m = re.search(pat, note, re.I)
        if m:
            bad.append(f'{tag}: status note uses "{m.group(0)}": plain facts about what is true now')
    bad += _source_checks(tag, s.get("sources"), (since - timedelta(days=3)) if since else None, today)
    return bad


def check_recap(k, r, today):
    tag = f"recap {k}"
    m = re.fullmatch(r"(\d{4})(?:-Q([1-4]))?", str(k))
    if not m or not 2020 <= int(m.group(1)) <= today.year:
        return [f"{tag}: key must be a year from 2020 or a quarter like 2026-Q4"]
    if not isinstance(r, dict):
        return [f"{tag}: must be an object with text and written"]
    bad = _text_checks(tag, "x", str(r.get("text", "")).strip(), None, 40, 150)
    w = _date(r.get("written"))
    if not w or w > today:
        bad.append(f"{tag}: written must be a past date")
    y, q = int(m.group(1)), m.group(2)
    end = date(y, 12, 31) if not q else (date(y, int(q) * 3 + 1, 1) - timedelta(days=1) if int(q) < 4 else date(y, 12, 31))
    if end >= today and not r.get("so_far"):
        bad.append(f'{tag}: this period has not ended, so mark it "so_far": true')
    return bad


def check_all(store, today):
    bad = []
    ids = set()
    for e in store.get("events", []):
        if e.get("id") in ids:
            bad.append(f"event {e.get('id')}: id used twice")
        ids.add(e.get("id"))
        bad += check_event(e, today)
    sids = set()
    for s in store.get("standing", []):
        if s.get("id") in sids:
            bad.append(f"standing {s.get('id')}: id used twice")
        sids.add(s.get("id"))
        bad += check_standing(s, today)
    for k, r in (store.get("recaps") or {}).items():
        bad += check_recap(k, r, today)
    per_year = {}
    for e in store.get("events", []):
        if e.get("level") == "major":
            per_year[str(e.get("date"))[:4]] = per_year.get(str(e.get("date"))[:4], 0) + 1
    for y, n in per_year.items():
        if n > 12:
            bad.append(f"{y} has {n} major events: keep at most 12, mark the rest notable")
    return bad


def merge(store, ch):
    out = {"about": "A dated record of the biggest events for markets and investing since 2020, the rules still in place, "
                    "and a short recap per year and quarter. Written by AI (Claude) from the linked reports. Facts only, no forecasts, no advice.",
           "topics": TOPICS, "events": list(store.get("events", [])), "standing": list(store.get("standing", [])),
           "recaps": dict(store.get("recaps") or {})}
    for key in ("events", "standing"):
        by = {x["id"]: i for i, x in enumerate(out[key])}
        for x in ch.get(key, []) or []:
            if x.get("id") in by:
                out[key][by[x["id"]]] = x
            else:
                out[key].append(x)
    out["recaps"].update(ch.get("recaps") or {})
    out["events"].sort(key=lambda e: (e["date"], e["id"]), reverse=True)
    out["standing"].sort(key=lambda s: (s["status"] != "in effect", s["since"]), reverse=False)
    out["updated"] = datetime.now().astimezone().isoformat(timespec="seconds")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--add", help="JSON with new or corrected events, standing items or recaps")
    ap.add_argument("--file", default="invbig.json")
    ap.add_argument("--bulk", action="store_true", help="first fill: no limit on new events")
    a = ap.parse_args()
    today = date.today()
    store = json.load(open(a.file)) if os.path.exists(a.file) else {}
    if not a.add:
        bad = check_all(store, today)
        ev = store.get("events", [])
        print(f"{a.file}: {len(ev)} events, {len(store.get('standing', []))} standing, {len(store.get('recaps', {}))} recaps: "
              + ("all checks pass" if not bad else "\n- " + "\n- ".join(bad)))
        sys.exit(1 if bad else 0)
    ch = json.load(open(a.add))
    old = {e["id"] for e in store.get("events", [])}
    new = [e for e in ch.get("events", []) or [] if e.get("id") not in old]
    bad = []
    if not a.bulk and len(new) > MAX_NEW_EVENTS:
        bad.append(f"{len(new)} new events in one run: at most {MAX_NEW_EVENTS}. Keep only what truly mattered.")
    out = merge(store, ch)
    bad += check_all(out, today)
    if bad:
        print("NOT ADDED. Fix these and run again:\n- " + "\n- ".join(bad))
        sys.exit(1)
    tmp = a.file + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    os.replace(tmp, a.file)
    print(f"added: {len(new)} new events, {len(ch.get('events', []) or []) - len(new)} corrected, "
          f"{len(ch.get('standing', []) or [])} standing items, {len(ch.get('recaps') or {})} recaps. "
          f"{a.file} now has {len(out['events'])} events.")


if __name__ == "__main__":
    main()
