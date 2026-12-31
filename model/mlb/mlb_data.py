"""Shared helpers for the MLB pipeline: ESPN fetches, the book order for stored prices, and no-vig maths.

ESPN only (Josh, 2026-12-30): MLB's own Stats API, Baseball Savant and FanGraphs are not used (their terms ban automated or
commercial use; briefs/mlb/research.md). History is ESPN's; Retrosheet is the cross-check, with its credit line shown.
"""
import json
import os
import subprocess
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
CACHE = os.path.join(DATA, "cache")
SITE = "https://site.api.espn.com/apis/site/v2/sports/baseball/mlb"
CORE = "https://sports.core.api.espn.com/v2/sports/baseball/leagues/mlb"

# Which stored book is the closing price, by season (briefs/mlb/research.md, section 2b). ESPN's "Live Odds" books (in-game prices)
# are never used. 40 = DraftKings (old feed), 45 = Caesars/William Hill, 43/52 = others, 58 = ESPN BET, 100 = DraftKings.
BOOKS = {2021: ["40", "45", "43", "1001"], 2022: ["40", "45", "52", "1001"], 2023: ["40", "45", "52", "1001"],
         2024: ["58", "40", "45"], 2025: ["58"], 2026: ["100"], 2027: ["100", "58"]}


def get(url, tries=3):
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "--compressed", "--max-time", "30", "-A", "Mozilla/5.0", url], capture_output=True, text=True)
        try:
            return json.loads(r.stdout)
        except ValueError:
            time.sleep(1 + i)
    return None


def implied(a):
    a = float(a)
    return 100 / (a + 100) if a > 0 else -a / (-a + 100)


def novig(a, b):
    """No-vig chance of side a from two American prices, or None if the pair is not a sane two-way market."""
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return None
    if abs(a) < 100 or abs(b) < 100:
        return None
    pa, pb = implied(a), implied(b)
    s = pa + pb
    if not 1.0 < s < 1.12:
        return None
    return pa / s


def load(name, default=None):
    try:
        return json.load(open(os.path.join(DATA, name)))
    except (OSError, ValueError):
        return default


def save(name, obj):
    p = os.path.join(DATA, name)
    json.dump(obj, open(p + ".tmp", "w"), separators=(",", ":"))
    os.replace(p + ".tmp", p)
