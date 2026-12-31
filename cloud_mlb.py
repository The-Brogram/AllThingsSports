"""MLB runs on GitHub (no computer needed): new finals and box scores, then the MLB hub files.

Lives at the root of the public site repository next to model/mlb. The "mlb" workflow runs it:
- in the morning (mode "morning"): last night's finals with closing prices (fetch_history.py), their box scores (fetch_box.py),
  then hub_mlb.py (prices, the run simulation, standings, teams, players, player charts);
- every 30 minutes through the afternoon and evening (mode "pregame"): hub_mlb.py again for games starting soon, which picks up
  moved prices, posted lineups, props and the injury report. Nothing starting in the next 3 hours means nothing is rebuilt.
Off-season (no game within 7 days either way) the morning run only rebuilds on Mondays, for rosters and the injury report.
Run by hand: python3 cloud_mlb.py morning|pregame
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

SITE = os.path.dirname(os.path.abspath(__file__))
MLB = os.path.join(SITE, "model", "mlb")
sys.path.insert(0, MLB)


def step(name, cmd):
    r = subprocess.run([sys.executable, *cmd], cwd=MLB, capture_output=True, text=True)
    tail = (r.stdout + r.stderr).strip().splitlines()[-4:]
    print(f"[{name}] {'ok' if r.returncode == 0 else 'FAILED'}", *tail, sep="\n  ")
    return r


def starts(days_back, days_fwd):
    """Start times (UTC) of regular-season and postseason games ESPN lists from days_back ago to days_fwd ahead."""
    from mlb_data import SITE as API, get
    now = datetime.now(timezone.utc)
    out = []
    d = now - timedelta(days=days_back)
    while d <= now + timedelta(days=days_fwd):
        j = get(f"{API}/scoreboard?dates={d:%Y%m%d}") or {}
        out += [datetime.fromisoformat(e["date"].replace("Z", "+00:00")) for e in j.get("events", []) if e["season"]["type"] in (2, 3)]
        d += timedelta(days=1)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else "morning"
    now = datetime.now(timezone.utc)
    bad = []
    if mode == "pregame":
        if not any(timedelta(0) < t - now < timedelta(hours=3) for t in starts(0, 1)):
            print("nothing to run: no MLB game starts in the next 3 hours")
            return
    else:
        if not starts(2, 7) and now.weekday() != 0:
            print("off-season: no MLB game within 7 days; the Monday run refreshes rosters and injuries")
            return
        if step("history", ["fetch_history.py"]).returncode:
            bad.append("history")
        if step("box scores", ["fetch_box.py"]).returncode:
            bad.append("box scores")
    if step("hub", ["hub_mlb.py", SITE]).returncode:
        bad.append("hub")
    os.makedirs(os.path.join(MLB, "output"), exist_ok=True)
    json.dump(dict(ran=f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", mode=mode, failed=bad),
              open(os.path.join(MLB, "output", "cloud_stamp.json"), "w"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
