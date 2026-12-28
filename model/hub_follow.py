"""Follow the Brogram: every graded pick, $25 a unit at the listed odds, for the Bet Tracker's "Follow the Brogram" tab.

    venv/bin/python hub_follow.py        (season.py and picks_desk.py call build() themselves)

Sources:
- picks/follow_history.json: the record through Dec 27, 2026 (217 picks Josh chose from his Kalshi and Polymarket history,
  written by private_tools/picks_to_tracker.py). Josh's choices (Dec 28, 2026): shown as normal picks, profit at the odds only.
- picks/picks.json: picks of the day and parlays typed into the Picks Desk. Each one joins once Josh grades it Won, Lost or Push.
Writes output/hub/follow.json. Never invents a pick: only what is in those two files.
"""
import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
HIST = os.path.join(ROOT, "picks", "follow_history.json")
DESK = os.path.join(ROOT, "picks", "picks.json")
OUT = os.path.join(ROOT, "output", "hub", "follow.json")
UNIT = 25


def dec(o, fmt="us"):
    try:
        v = float(str(o).lower().replace("x", "").strip())
    except (TypeError, ValueError):
        return None
    if fmt == "x":
        return v if v > 1 else None
    return (1 + v / 100 if v > 0 else 1 + 100 / -v) if abs(v) >= 100 else None


def amer(d):
    return round((d - 1) * 100) if d >= 2 else round(-100 / (d - 1))


def desk():
    """Graded Picks Desk picks and parlays, as follow rows."""
    if not os.path.exists(DESK):
        return []
    rows = []
    for day in json.load(open(DESK)).get("days") or []:
        for p in day.get("picks") or []:
            d = dec(p.get("odds"), p.get("fmt"))
            if p.get("result") in ("won", "lost", "push") and d:
                rows.append({"date": day["date"], "sp": p.get("sport") or "other", "kind": "single", "bet": p["bet"], "odds": amer(d),
                             "units": p.get("units") or 1, "result": p["result"], "posted": True})
        par = day.get("parlay")
        if par and par.get("legs") and par.get("result") in ("won", "lost", "push"):
            d = dec(par.get("odds"), par.get("fmt"))
            if not d:  # no combined price typed: multiply the legs, as the home page does
                ds = [dec(l.get("odds"), l.get("fmt")) for l in par["legs"]]
                d = None if not ds or None in ds else __import__("math").prod(ds)
            if d:
                rows.append({"date": day["date"], "sp": "parlay", "kind": "parlay", "bet": f"{len(par['legs'])}-leg parlay of the day", "odds": amer(d),
                             "units": par.get("units") or 1, "result": par["result"], "posted": True,
                             "legs": [{"bet": l["bet"], "game": "", "result": l.get("result") if l.get("result") in ("won", "lost", "push") else ""}
                                      for l in par["legs"]]})
    return rows


def build():
    hist = json.load(open(HIST))["picks"] if os.path.exists(HIST) else []
    picks = sorted(hist + desk(), key=lambda p: p["date"], reverse=True)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({"built": datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M ET"), "unit": UNIT, "picks": picks},
              open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    return OUT, len(picks)


if __name__ == "__main__":
    out, n = build()
    print(f"-> {out} ({n} picks)")
