# Confirmed starting XIs from UEFA's match feed (posts about an hour before kick-off; ESPN often only at kick-off).
# Usage: pull_xi.py <data dir> [YYYY-MM-DD]. Reads <data dir>/sb.json (ESPN scoreboard) to pair each UEFA match with
# the ESPN event (same kick-off, closest team names) and writes <data dir>/xi_confirmed.json: {ESPN team name: [starters]}.
# Slates read that file to replace predicted XIs. Only matches with a full 11 a side are written.
import json, sys, subprocess, os, unicodedata
from difflib import SequenceMatcher

D = sys.argv[1]
day = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(os.path.normpath(D))


def get(url):
    r = subprocess.run(["curl", "-s", "--compressed", "-m", "30", url], capture_output=True)
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    for w in ("fc", "fk", "cf", "sc", "ac", "as", "vfb", "club", "saint-germain", "munchen", "munich"):
        s = s.replace(w, " ")
    return " ".join(s.split())


def sim(a, b):
    a, b = norm(a), norm(b)
    return 1.0 if (a in b or b in a) and min(len(a), len(b)) >= 3 else SequenceMatcher(None, a, b).ratio()


espn = []
for e in json.load(open(f"{D}/sb.json"))["events"]:
    c = e["competitions"][0]["competitors"]
    h = next(x for x in c if x["homeAway"] == "home")["team"]["displayName"]
    a = next(x for x in c if x["homeAway"] == "away")["team"]["displayName"]
    espn.append((e["date"][:16], h, a))

ms = get(f"https://match.uefa.com/v5/matches?competitionId=1&fromDate={day}&toDate={day}&limit=50&offset=0&order=ASC") or []
out, status = {}, []
for m in ms:
    ko = m["kickOffTime"]["dateTime"][:16]
    uh, ua = m["homeTeam"]["internationalName"], m["awayTeam"]["internationalName"]
    cands = [x for x in espn if x[0] == ko] or espn
    best = max(cands, key=lambda x: sim(uh, x[1]) + sim(ua, x[2]))
    if sim(uh, best[1]) + sim(ua, best[2]) < 0.9:
        status.append(f"{uh}-{ua}: no ESPN match"); continue
    if m.get("status") != "UPCOMING":  # books are frozen at kick-off
        status.append(f"{best[1]}-{best[2]}: {m.get('status')}, left as it was"); continue
    lu = get(f"https://match.uefa.com/v5/matches/{m['id']}/lineups") or {}
    xi = {}
    for side, name in (("homeTeam", best[1]), ("awayTeam", best[2])):
        f = (lu.get(side) or {}).get("field") or []
        xi[name] = [p["player"]["internationalName"] for p in f]
    if all(len(v) == 11 for v in xi.values()):
        out.update(xi); status.append(f"{best[1]}-{best[2]}: confirmed")
    else:
        status.append(f"{best[1]}-{best[2]}: {lu.get('lineupStatus', 'not posted')}")
json.dump(out, open(f"{D}/xi_confirmed.json", "w"), ensure_ascii=False, indent=1)
print("\n".join(status))
print(len(out), "teams confirmed")
