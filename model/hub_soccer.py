"""Premier League and La Liga pages for the hub's Soccer section: <key>.json (season) and <key>h.json (head-to-head history).

Built from ESPN wherever this runs (this computer or GitHub), with the same code and the same page shape as the
Champions League (hub_ucl.py), so one set of Soccer pages serves all three competitions:
- every 2026-27 league fixture and result, grouped by calendar week (Monday to Sunday; ESPN has no matchweek numbers),
- the league table with ESPN's zone notes (Champions League places, relegation and so on),
- box scores, goals and red cards, and player stats for finished matches (league games only),
- DraftKings prices: the posted price before kickoff, the closing price from the match summary after it,
- each club's results in every competition this season (home / away splits),
- every league meeting since 2002-03 between this season's clubs, for head-to-head.
Finished matches and past seasons are fetched once and kept in leagues/<key>/cache.

No model of our own: the chances shown are DraftKings' prices with the bookmaker margin removed (Josh's choice, Dec 30, 2026;
a simple rating model lost to the closing price over 2021-26). Research: briefs/soccer/.
"""
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import hub_ucl as U

ROOT = os.path.dirname(os.path.abspath(__file__))
LEAGUES = {
    "epl": {"slug": "eng.1", "name": "Premier League", "since": 2002},
    "lal": {"slug": "esp.1", "name": "La Liga", "since": 2002},
}
SEASON = 2026  # ESPN's season year for 2026-27


def cache_dir(key):
    return os.path.join(ROOT, "leagues", key, "cache")


def week_of(day):
    """Monday of the week a match day falls in, and a label like 'Dec 28 – Jan 3'."""
    d = date.fromisoformat(day)
    mon = d - timedelta(days=d.weekday())
    sun = mon + timedelta(days=6)
    lab = f"{mon.strftime('%b')} {mon.day} – {sun.strftime('%b') + ' ' if sun.month != mon.month else ''}{sun.day}"
    return mon.isoformat(), lab


def live_window(key):
    try:
        fx = json.load(open(os.path.join(cache_dir(key), "fixtures.json")))
    except (OSError, ValueError):
        return True
    now = datetime.now(timezone.utc)
    for f in fx:
        if f.get("fin"):
            continue
        ko = datetime.fromisoformat(f["date"].replace("Z", "+00:00"))
        if -6 * 3600 < (ko - now).total_seconds() < 15 * 60:
            return True
    return False


def _fixtures(key):
    slug, out = LEAGUES[key]["slug"], []
    for y in (SEASON, SEASON + 1):
        d = U.get(U.SITE + f"{slug}/scoreboard?dates={y}&limit=1000")
        if not d or "events" not in d:
            return None
        for e in d["events"]:
            if (e.get("season") or {}).get("year") != SEASON:
                continue
            c = e["competitions"][0]
            t = {x["homeAway"]: x for x in c["competitors"]}
            if "home" not in t or "away" not in t:
                continue
            st = e["status"]["type"]
            if st.get("name") in ("STATUS_POSTPONED", "STATUS_CANCELED"):
                continue
            day = U.local_day(e["date"])
            wk, lab = week_of(day)
            f = {"id": e["id"], "date": e["date"], "day": day, "md": None, "wk": wk, "stage": lab,
                 "h": {"id": t["home"]["team"]["id"], "name": t["home"]["team"]["displayName"], "ab": t["home"]["team"].get("abbreviation", "")},
                 "a": {"id": t["away"]["team"]["id"], "name": t["away"]["team"]["displayName"], "ab": t["away"]["team"].get("abbreviation", "")},
                 "st": st.get("state"), "fin": bool(st.get("completed")), "detail": st.get("shortDetail", ""),
                 "venue": (c.get("venue") or {}).get("fullName", "")}
            if c.get("timeValid") is False and st.get("state") == "pre":
                f["tbc"] = 1  # La Liga posts kickoff times a few weeks ahead; until then ESPN shows a placeholder
            if st.get("state") != "pre":
                f["hs"], f["as"] = int(U.num(t["home"].get("score")) or 0), int(U.num(t["away"].get("score")) or 0)
            o = (c.get("odds") or [None])[0]
            if o and st.get("state") == "pre" and (o.get("provider") or {}).get("name") == "DraftKings":
                M = o.get("moneyline") or {}
                cl = lambda k: ((M.get(k) or {}).get("close") or {}).get("odds")
                tot = o.get("total") or {}
                ou = lambda k: ((tot.get(k) or {}).get("close") or {}).get("odds")
                if None not in (cl("home"), cl("draw"), cl("away")):
                    f["odds"] = {"ml": [cl("home"), cl("draw"), cl("away")], "ou": o.get("overUnder"), "o": ou("over"), "u": ou("under"), "by": "DraftKings"}
            out.append(f)
    out.sort(key=lambda f: (f["date"], f["h"]["name"]))
    return out


def _hist(key, y):
    """One calendar year of league results. ESPN's old calendars hold 'ghost' events filed under the wrong season with wrong
    scores (184 in the EPL's 2010), so a result is kept only if its season fits its date."""
    d = U.get(U.SITE + f"{LEAGUES[key]['slug']}/scoreboard?dates={y}&limit=1000")
    if not d or "events" not in d:
        return None
    rows = []
    for e in d["events"]:
        c = e["competitions"][0]
        if not c["status"]["type"].get("completed"):
            continue
        t = {x["homeAway"]: x for x in c["competitors"]}
        if "home" not in t or "away" not in t:
            continue
        yr, day = (e.get("season") or {}).get("year"), e["date"][:10]
        if not yr or not (f"{yr}-07-01" <= day <= f"{yr + 1}-07-31"):
            continue
        rows.append([day, t["home"]["team"]["id"], t["away"]["team"]["id"], int(U.num(t["home"].get("score")) or 0),
                     int(U.num(t["away"].get("score")) or 0), t["home"]["team"]["displayName"], t["away"]["team"]["displayName"],
                     f"{yr}-{str(yr + 1)[2:]}"])
    return rows


def history(key, clubs):
    """League meetings between this season's clubs since 2002-03 (past years fetched once)."""
    rows, this, cache = [], datetime.now().year, cache_dir(key)
    for y in range(LEAGUES[key]["since"], this + 1):
        rows += U.kept(f"hist/{y}.json", None if y < this - 1 else 6 * 3600, lambda y=y: _hist(key, y), cache) or []
    rows = [r for r in rows if r[1] in clubs and r[2] in clubs and r[7] >= f"{LEAGUES[key]['since']}-"]
    return sorted({r[0] + r[1] + r[2]: r for r in rows}.values())


def build_one(key, hub):
    L, cache = LEAGUES[key], cache_dir(key)
    os.makedirs(cache, exist_ok=True)
    fx = U.kept("fixtures.json", 60 if live_window(key) else 1800, lambda: _fixtures(key), cache) or []
    if not fx:
        print(f"{L['name']}: no fixtures from ESPN; keeping the last pages")
        return {k: os.path.join(hub, k) for k in (f"{key}.json", f"{key}h.json") if os.path.exists(os.path.join(hub, k))}
    boxes = {}
    for f in fx:
        if f["st"] != "pre":
            b = U.box(f, L["slug"], cache)
            if b:
                for t in b["t"].values():
                    if t.get("apass") and t.get("tpass"):
                        t["pass"] = round(t["apass"] / t["tpass"], 3)
                boxes[f["id"]] = b
    for f in fx:
        b = boxes.get(f["id"])
        if b and f["fin"]:
            f["bx"] = {"h": b["t"].get(f["h"]["id"], {}), "a": b["t"].get(f["a"]["id"], {})}
            f["ev"] = [dict(e, s="h" if e["t"] == f["h"]["id"] else "a") for e in b.get("ev") or [] if e["t"] in (f["h"]["id"], f["a"]["id"])]
            if b.get("cl"):
                f["odds"] = b["cl"]  # DraftKings' closing price, from the match summary
    teams, players = U.split_ucl(fx, boxes)
    tab = U.kept("table.json", 60 if live_window(key) else 1800, lambda: U._table(L["slug"]), cache) or []
    ids = sorted({f[s]["id"] for f in fx for s in "ha"})
    names = {f[s]["id"]: f[s]["name"] for f in fx for s in "ha"}
    sched = U.all_comps(ids, names, cache)
    data = {"built": datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M"), "season": "2026-27", "lg": key, "lname": L["name"],
            "table": tab, "fx": fx,
            "teams": {tid: {"name": names.get(tid, tid), "ucl": teams.get(tid, {}), "players": players.get(tid, [])[:45], "games": sched.get(tid, [])} for tid in ids},
            "model": []}
    out = os.path.join(hub, f"{key}.json")
    json.dump(data, open(out, "w"), separators=(",", ":"), ensure_ascii=False)
    hist = os.path.join(hub, f"{key}h.json")
    json.dump(history(key, set(ids)), open(hist, "w"), separators=(",", ":"), ensure_ascii=False)
    fin, priced = sum(f["fin"] for f in fx), sum(1 for f in fx if f.get("odds"))
    print(f"{L['name']}: {len(fx)} fixtures ({fin} final, {len(boxes)} box scores, {priced} with DraftKings prices), {len(tab)} in the table")
    return {f"{key}.json": out, f"{key}h.json": hist}


def build(hub, keys=None):
    files = {}
    for key in keys or LEAGUES:
        t0 = time.time()
        try:
            files.update(build_one(key, hub))
        except Exception as ex:  # noqa: BLE001  one league's error never stops the other or the hub
            print(f"{LEAGUES[key]['name']}: build failed: {ex!r}")
        print(f"  ({time.time() - t0:.0f}s)")
    return files


if __name__ == "__main__":
    # python hub_soccer.py [hub folder] [epl|lal ...]: cloud_scores.py rebuilds just the league with a new final
    print(build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "output", "hub"), [k for k in sys.argv[2:] if k in LEAGUES] or None))
