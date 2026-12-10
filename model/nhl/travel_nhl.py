"""Travel and rest for every game on the NHL page, the same read the NBA game pages give (hub_nba.travel):
where each team played last and how far it came, days off, back-to-backs, games and miles in the last week, the length of
the road trip or home stand, time zones crossed, and where it goes next. Facts for reading: the model does not use them.

Schedules: ESPN's team schedule (all 82 games with venue and neutral-site flag), fetched once a day per team and cached in
data/sched/. Distances are straight lines between arenas; a neutral-site game (Global Series and the like) has no known
arena, so legs in and out of it carry no distance.
"""
import json
import math
import os
from datetime import datetime, timedelta

import nhl_data as ND

# arena city, latitude, longitude, hours behind Eastern
ARENA = {"ANA": ("Anaheim", 33.808, -117.877, 3), "BOS": ("Boston", 42.366, -71.062, 0), "BUF": ("Buffalo", 42.875, -78.876, 0),
         "CAR": ("Raleigh", 35.803, -78.722, 0), "CBJ": ("Columbus", 39.969, -83.006, 0), "CGY": ("Calgary", 51.037, -114.052, 2),
         "CHI": ("Chicago", 41.881, -87.674, 1), "COL": ("Denver", 39.749, -105.008, 2), "DAL": ("Dallas", 32.790, -96.810, 1),
         "DET": ("Detroit", 42.341, -83.055, 0), "EDM": ("Edmonton", 53.547, -113.498, 2), "FLA": ("Sunrise", 26.158, -80.326, 0),
         "LA": ("Los Angeles", 34.043, -118.267, 3), "MIN": ("St. Paul", 44.945, -93.101, 1), "MTL": ("Montreal", 45.496, -73.569, 0),
         "NJ": ("Newark", 40.734, -74.171, 0), "NSH": ("Nashville", 36.159, -86.779, 1), "NYI": ("Elmont", 40.717, -73.725, 0),
         "NYR": ("New York", 40.751, -73.994, 0), "OTT": ("Ottawa", 45.297, -75.927, 0), "PHI": ("Philadelphia", 39.901, -75.172, 0),
         "PIT": ("Pittsburgh", 40.439, -79.989, 0), "SEA": ("Seattle", 47.622, -122.354, 3), "SJ": ("San Jose", 37.333, -121.901, 3),
         "STL": ("St. Louis", 38.627, -90.203, 1), "TB": ("Tampa", 27.943, -82.452, 0), "TOR": ("Toronto", 43.643, -79.379, 0),
         "UTA": ("Salt Lake City", 40.768, -111.901, 2), "VAN": ("Vancouver", 49.278, -123.109, 3), "VGK": ("Las Vegas", 36.103, -115.178, 3),
         "WPG": ("Winnipeg", 49.893, -97.144, 1), "WSH": ("Washington", 38.898, -77.021, 0)}


def miles(a, b):
    """Straight-line miles between two arenas, rounded to 10; 0 for the same arena, None when a site is unknown."""
    if a not in ARENA or b not in ARENA:
        return None
    if a == b:
        return 0
    la1, lo1, la2, lo2 = map(math.radians, (ARENA[a][1], ARENA[a][2], ARENA[b][1], ARENA[b][2]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return int(round(3958.8 * 2 * math.asin(math.sqrt(h)) / 10) * 10)


def schedule(t, today):
    """Team t's regular-season and playoff games: [{day, site, ha, opp, city}], oldest first."""
    d = os.path.join(ND.D, "sched")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{t}.json")
    if os.path.exists(f):
        j = json.load(open(f))
        if j.get("got") == today:
            return j["rows"]
    rows = []
    for st in (2, 3):
        js = ND.get(f"{ND.SITE}/teams/{t.lower()}/schedule?seasontype={st}") or {}
        for e in js.get("events", []):
            c = e["competitions"][0]
            sides = {x["homeAway"]: ND.ab(x["team"]["abbreviation"]) for x in c["competitors"]}
            if t not in sides.values() or len(sides) != 2:
                continue
            neutral = bool(c.get("neutralSite"))
            home = sides.get("home")
            city = (c.get("venue") or {}).get("address", {}).get("city")
            rows.append({"day": f"{ND.to_et(e['date'][:16]):%Y-%m-%d}", "site": None if neutral else home,
                         "ha": "N" if neutral else ("H" if home == t else "A"), "opp": sides["away"] if home == t else home,
                         "city": city if neutral else ARENA.get(home, (city,))[0]})
    rows = sorted({r["day"]: r for r in rows}.values(), key=lambda r: r["day"])
    if rows:
        json.dump({"got": today, "rows": rows}, open(f, "w"), separators=(",", ":"))
    return rows


def team(t, day, today):
    rows = schedule(t, today)
    i = next((k for k, r in enumerate(rows) if r["day"] == day), None)
    if i is None:
        return None
    D = lambda r: datetime.strptime(r["day"], "%Y-%m-%d")
    cur, past = rows[i], rows[:i]
    city = lambda r: r["city"] or "a neutral site"
    leg = lambda a, b: None if a["site"] is None or b["site"] is None else miles(a["site"], b["site"])
    out = dict(to=city(cur), ha=cur["ha"], flags=[])
    trail, seq = [], past[-5:] + [cur]
    for k, r in enumerate(seq):
        prev = seq[k - 1] if k else (past[-6] if len(past) > 5 else None)
        trail.append([r["day"], city(r), r["ha"], r["opp"], None if prev is None else leg(prev, r), None if prev is None else (D(r) - D(prev)).days])
    out["trail"] = trail
    if past:
        last = past[-1]
        gap, mi = (D(cur) - D(last)).days, leg(last, cur)
        tz = None if last["site"] is None or cur["site"] is None else ARENA[last["site"]][3] - ARENA[cur["site"]][3]  # + = moved east
        out.update(frm=city(last), last=last["day"], last_opp=last["opp"], last_ha=last["ha"], gap=gap, mi=mi, tz=tz, b2b=gap == 1)
        if gap == 1:
            out["flags"].append("Second night of a back-to-back" + ("" if mi is None else ", no travel" if mi == 0 else f", after a {mi:,}-mile trip"))
        for n, d in ((3, 4), (4, 6), (5, 7)):
            if len(past) >= n - 1 and (span := (D(cur) - D(past[-(n - 1)])).days + 1) <= d:
                out["flags"].append(f"{n}{'rd' if n == 3 else 'th'} game in {span} nights")
        if tz and abs(tz) >= 2:
            out["flags"].append(f"{abs(tz)} time zones {'east' if tz > 0 else 'west'} of the last game")
    n = 1
    for r in reversed(past):
        if r["ha"] != cur["ha"]:
            break
        n += 1
    out["run"] = n
    if cur["ha"] == "A" and n >= 3:
        out["flags"].append(f"Game {n} of a road trip")
    wk = [r for r in past if (D(cur) - D(r)).days <= 6] + [cur]
    legs = [leg(a, b) for a, b in zip(wk, wk[1:])]
    out["g7"], out["mi7"] = len(wk), int(sum(x for x in legs if x)) if legs else 0
    if i + 1 < len(rows):
        nx = rows[i + 1]
        out["next"] = [nx["day"], city(nx), nx["ha"], nx["opp"], leg(cur, nx), (D(nx) - D(cur)).days]
        if out["next"][5] == 1:
            out["flags"].append("First night of a back-to-back: plays " + ("at home" if nx["ha"] == "H" else f"in {city(nx)}") + " tomorrow")
    return out


def add(days):
    """Attach trv = {team: travel} to every game on the NHL page (days: {date: [game rows]})."""
    today = f"{ND.et_now():%Y-%m-%d}"
    for day, L in days.items():
        for g in L:
            g["trv"] = {s["ab"]: team(s["ab"], day, today) for s in (g["a"], g["h"])}
