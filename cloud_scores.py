"""Live scores and finals for the hub, light enough to run every few minutes on GitHub's servers (no installs, no project data).

Run: python3 cloud_scores.py [output folder, default docs]   -> <folder>/scores.json
     python3 cloud_scores.py <folder> --watch <minutes>   (GitHub: repeat every 5 minutes through game hours, committing each change)
Also writes reviews.json: a post-game review of every final (NFL, college, NBA for three weeks; Champions League all season),
and rev_epl.json / rev_lal.json: the same review for every Premier League and La Liga final this season. They are kept in
their own files, loaded only on those leagues' match pages, so the main page does not grow by ~1 MB over a season.
Reads ESPN's public scoreboards for the NFL, college football (FBS), the NBA, the Champions League, the Premier League and
La Liga (yesterday and today). When a league match has gone final since epl.json / lal.json was built, it rebuilds that
league's page with model/hub_soccer.py, as it does the Champions League with model/hub_ucl.py.
The hub page loads scores.json when it opens and overlays live scores and finals on games its own data does not have yet.
When a Champions League match has gone final since ucl.json was built, it also rebuilds ucl.json (score, table, box score,
player stats) with model/hub_ucl.py, which needs nothing beyond Python and curl.
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

API = "https://site.api.espn.com/apis/site/v2/sports"
NFL_FIX = {"WSH": "WAS", "LAR": "LA"}  # ESPN abbreviations -> the hub's (nflverse)


def get(url):
    """curl, like the rest of the project: it is on every Mac and on GitHub's servers, and avoids Python certificate setup."""
    try:
        r = subprocess.run(["curl", "-sf", "--max-time", "30", "-A", "scores-refresh", url], capture_output=True, text=True)
        return json.loads(r.stdout) if r.returncode == 0 else {}
    except Exception as e:  # noqa: BLE001  one feed failing must not stop the others
        print("failed:", url, repr(e))
        return {}


def games(d, fix=None):
    out = []
    for e in d.get("events", []):
        c = e["competitions"][0]
        t = {x["homeAway"]: x for x in c["competitors"]}
        if "home" not in t or "away" not in t:
            continue
        st = e["status"]["type"]
        ab = lambda x: (fix or {}).get(x["team"]["abbreviation"], x["team"]["abbreviation"])
        sc = lambda x: int(x["score"]) if str(x.get("score", "")).isdigit() else None
        out.append(dict(id=e["id"], date=e["date"], home=ab(t["home"]), away=ab(t["away"]), hs=sc(t["home"]), as_=sc(t["away"]),
                        state=st.get("state"), final=bool(st.get("completed")), detail=st.get("shortDetail")))
    return out


PATH = {"nfl": "football/nfl", "cfb": "football/college-football", "nba": "basketball/nba", "ucl": "soccer/uefa.champions",
        "epl": "soccer/eng.1", "lal": "soccer/esp.1"}
SOCCER = ("ucl", "epl", "lal")
LEAGUES = ("epl", "lal")  # reviews in rev_<key>.json, pages rebuilt by hub_soccer.py


def review(sport, g, fix=None):
    """Post-game review of one final from ESPN's game summary: winner and price, spread and total result, each team's leaders."""
    d = get(f"{API}/{PATH[sport]}/summary?event={g['id']}")
    if not d or g["hs"] is None or g["as_"] is None:
        return None
    ab = lambda x: (fix or {}).get(x, x)
    p = (d.get("pickcenter") or [{}])[0]
    sp, ou = p.get("spread"), p.get("overUnder")          # spread is the home team's line: negative = home favored
    mlh, mla = (p.get("homeTeamOdds") or {}).get("moneyLine"), (p.get("awayTeamOdds") or {}).get("moneyLine")
    hm = g["hs"] - g["as_"]
    r = dict(sport=sport, id=g["id"], date=g["date"], home=g["home"], away=g["away"], hs=g["hs"], as_=g["as_"], detail=g.get("detail"),
             winner=None if hm == 0 else (g["home"] if hm > 0 else g["away"]), ml_h=mlh, ml_a=mla, spread_home=sp, total=ou, line=p.get("details"), book=(p.get("provider") or {}).get("name"))
    if sp is not None:
        ats = hm + sp                                      # home team's margin against its line
        r["cover"] = None if ats == 0 else (g["home"] if ats > 0 else g["away"])
        r["fav"] = None if sp == 0 else (g["home"] if sp < 0 else g["away"])
    if ou is not None:
        t = g["hs"] + g["as_"]
        r["ou"] = "push" if t == ou else ("over" if t > ou else "under")
    if sport in SOCCER:  # soccer: three-way price, the draw, goals and red cards in order
        r["ml_d"] = ((p.get("drawOdds") or {}).get("moneyLine"))
        r["o_odds"], r["u_odds"] = p.get("overOdds"), p.get("underOdds")
        r["btts"] = bool(g["hs"] and g["as_"])
        r.pop("spread_home", None), r.pop("cover", None), r.pop("fav", None)
        ev = []
        for e in d.get("keyEvents") or []:
            k = ((e.get("type") or {}).get("text") or "")
            if k.startswith(("Goal", "Penalty - Scored", "Own Goal")) or k == "Red Card":
                who = [x.get("athlete", {}).get("displayName") for x in e.get("participants") or [] if x.get("athlete")]
                ev.append(dict(m=(e.get("clock") or {}).get("displayValue"), k=k, who=who[0] if who else None,
                               ast=who[1] if len(who) > 1 and k.startswith("Goal") else None, team=(e.get("team") or {}).get("displayName")))
        r["events"] = ev
    lead = []
    for t in d.get("leaders") or []:
        rows = []
        for c in t.get("leaders") or []:
            for x in (c.get("leaders") or [])[:1]:
                nm = (x.get("athlete") or {}).get("displayName")
                if nm and x.get("displayValue"):
                    rows.append(dict(cat=c.get("displayName") or c.get("name"), name=nm, line=x["displayValue"]))
        lead.append(dict(team=ab((t.get("team") or {}).get("abbreviation")), rows=rows[:5]))
    r["leaders"] = lead
    return r


def reviews(out, res):
    """Write a review for every final that does not have one yet (at most 25 per run), and drop reviews older than three weeks."""
    f = os.path.join(out, "reviews.json")
    try:
        R = json.load(open(f))
    except (OSError, ValueError):
        R = {}
    n, cut = 0, (datetime.now(timezone.utc) - timedelta(days=21)).isoformat()
    now = datetime.now(timezone.utc)
    season = f"{now.year if now.month >= 7 else now.year - 1}-07-01"  # Champions League reviews stay for the whole season
    try:  # every Champions League final this season, so a missed run or an older match still gets its review
        fx = json.load(open(os.path.join(out, "ucl.json")))["fx"]
        extra = [dict(id=x["id"], date=x["date"], home=x["h"].get("ab") or x["h"]["name"], away=x["a"].get("ab") or x["a"]["name"], hs=x.get("hs"),
                      as_=x.get("as"), final=bool(x.get("fin")), detail=x.get("detail")) for x in fx if x.get("fin")]
    except (OSError, ValueError, KeyError):
        extra = []
    live = {g["id"] for g in res.get("ucl", [])}
    for sport, fix in (("nfl", NFL_FIX), ("cfb", None), ("nba", None), ("ucl", None)):
        for g in res.get(sport, []) + ([x for x in extra if x["id"] not in live] if sport == "ucl" else []):
            k = f"{sport}:{g['id']}"
            if not g["final"] or k in R or n >= 25:
                continue
            r = review(sport, g, fix)
            if r:
                R[k] = r
                if sport == "nfl":
                    R[f"nfl:{g['away']}@{g['home']}"] = k   # the hub finds NFL games by teams
                n += 1
    keep = {k: v for k, v in R.items() if isinstance(v, str) or v.get("date", "9") >= (season if v.get("sport") == "ucl" else cut)}
    keep = {k: v for k, v in keep.items() if not isinstance(v, str) or v in keep}
    if n or len(keep) != len(R):
        json.dump(keep, open(f, "w"), separators=(",", ":"))
    print(f"reviews: {n} new, {sum(not isinstance(v, str) for v in keep.values())} on file")


def league_reviews(out, res, cap=40):
    """Premier League and La Liga: a review for every final this season, in rev_<key>.json keyed by match id (at most cap new per run,
    so the season's backlog fills in over a few runs)."""
    for lg in LEAGUES:
        f = os.path.join(out, f"rev_{lg}.json")
        try:
            R = json.load(open(f))
        except (OSError, ValueError):
            R = {}
        try:
            fx = json.load(open(os.path.join(out, f"{lg}.json")))["fx"]
            extra = [dict(id=x["id"], date=x["date"], home=x["h"].get("ab") or x["h"]["name"], away=x["a"].get("ab") or x["a"]["name"], hs=x.get("hs"),
                          as_=x.get("as"), final=bool(x.get("fin")), detail=x.get("detail")) for x in fx if x.get("fin")]
        except (OSError, ValueError, KeyError):
            extra = []
        live = res.get(lg, [])
        ids = {g["id"] for g in live}
        todo = [g for g in live + sorted((x for x in extra if x["id"] not in ids), key=lambda x: x["date"], reverse=True) if g["final"] and g["id"] not in R]
        n = 0
        for g in todo[:cap]:
            r = review(lg, g)
            if r:
                R[g["id"]] = r
                n += 1
        if n:
            json.dump(R, open(f, "w"), separators=(",", ":"))
        print(f"reviews {lg}: {n} new, {len(R)} on file, {max(0, len(todo) - n)} still to write")


def league_rebuild(out, live, lg):
    """Rebuild one league's pages (epl.json / lal.json) when ESPN shows a final the page does not have yet."""
    f, code = os.path.join(out, f"{lg}.json"), os.path.join(out, "model", "hub_soccer.py")
    if not os.path.exists(code):
        return
    try:
        fx = json.load(open(f))["fx"]
    except (OSError, ValueError, KeyError):
        fx = []
    have = {x["id"]: x.get("fin") for x in fx}
    now = datetime.now(timezone.utc)
    new = [g for g in live if g["final"] and not have.get(g["id"])]
    late = [x for x in fx if not x.get("fin") and timedelta(hours=2.5) < now - datetime.fromisoformat(x["date"].replace("Z", "+00:00")) < timedelta(days=10)]
    if not new and not late:
        return
    r = subprocess.run([sys.executable, code, out, lg], capture_output=True, text=True, timeout=200)
    print(f"{lg} rebuild:", len(new) + len(late), "new final(s);", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[0])


def ucl_rebuild(out, live):
    """Rebuild the Champions League pages when ESPN shows a final that ucl.json does not have yet (box score, table, leaders)."""
    f, code = os.path.join(out, "ucl.json"), os.path.join(out, "model", "hub_ucl.py")
    if not os.path.exists(code):
        return
    try:
        fx = json.load(open(f))["fx"]
    except (OSError, ValueError, KeyError):
        fx = []
    have = {x["id"]: x.get("fin") for x in fx}
    new = [g for g in live if g["final"] and not have.get(g["id"])]
    # catch-up: a match that kicked off 2.5+ hours ago (within ten days) and is still not final in ucl.json
    now = datetime.now(timezone.utc)
    late = [x for x in fx if not x.get("fin") and timedelta(hours=2.5) < now - datetime.fromisoformat(x["date"].replace("Z", "+00:00")) < timedelta(days=10)]
    if not new and not late:
        return
    new += late
    r = subprocess.run([sys.executable, code, out], capture_output=True, text=True, timeout=240)
    print("ucl rebuild:", len(new), "new final(s);", (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[0])


def main(out=None):
    out = out or (sys.argv[1] if len(sys.argv) > 1 else "docs")
    et = datetime.now(timezone.utc) - timedelta(hours=5)
    nba = []
    for d in (et - timedelta(days=1), et):
        nba += games(get(f"{API}/basketball/nba/scoreboard?dates={d:%Y%m%d}"))
    res = dict(updated=datetime.now(timezone.utc).isoformat(timespec="seconds"), nfl=games(get(f"{API}/football/nfl/scoreboard"), NFL_FIX),
               cfb=games(get(f"{API}/football/college-football/scoreboard?groups=80&limit=300")), nba=nba)
    ucl = []
    for d in (et - timedelta(days=1), et):
        ucl += games(get(f"{API}/soccer/uefa.champions/scoreboard?dates={d:%Y%m%d}"))
    res["ucl"] = ucl
    for lg in LEAGUES:
        L = []
        for d in (et - timedelta(days=1), et):
            L += games(get(f"{API}/{PATH[lg]}/scoreboard?dates={d:%Y%m%d}"))
        res[lg] = L
    os.makedirs(out, exist_ok=True)
    reviews(out, res)
    ucl_rebuild(out, ucl)
    for lg in LEAGUES:
        league_rebuild(out, res[lg], lg)
    league_reviews(out, res)
    f = os.path.join(out, "scores.json")
    try:  # leave the file alone when nothing but the timestamp would change, so GitHub only records real changes
        old = json.load(open(f))
        if all(old.get(k) == res[k] for k in ("nfl", "cfb", "nba", "ucl") + LEAGUES):
            print("scores: no change")
            return res
    except (OSError, ValueError):
        pass
    json.dump(res, open(f, "w"), separators=(",", ":"))
    print("scores:", {k: f"{sum(g['final'] for g in v)}/{len(v)} final" for k, v in res.items() if k != "updated"})
    return res


SAVED = ["scores.json", "reviews.json", "rev_epl.json", "rev_lal.json", "ucl.json", "uclh.json", "epl.json", "eplh.json",
         "lal.json", "lalh.json", "model/ucl", "model/leagues"]


def save(out):
    """Commit and push whatever this pass changed (GitHub only), retrying over other runs' pushes."""
    git = lambda *a: subprocess.run(["git", "-C", out, *a], capture_output=True, text=True)
    paths = [x for x in SAVED if os.path.exists(os.path.join(out, x))]
    if not git("status", "--porcelain", *paths).stdout.strip():
        return
    git("config", "user.name", "scores-bot")
    git("config", "user.email", "scores-bot@users.noreply.github.com")
    git("add", *paths)
    git("commit", "-q", "-m", "scores")
    for _ in range(4):
        if git("pull", "--rebase", "--autostash", "-q").returncode == 0 and git("push", "-q").returncode == 0:
            print("saved and pushed")
            return
        git("rebase", "--abort")
        time.sleep(8)
    print("push failed; the next pass tries again")


def when(g):
    try:
        return datetime.fromisoformat(g["date"].replace("Z", "+00:00"))
    except (KeyError, ValueError):
        return None


def watch(out, minutes):
    """GitHub drops most scheduled runs when it is busy (1 in 8 started, Dec 31 2026 - Jan 1 2027), so each run that does start
    keeps going: a pass every 5 minutes while a game is live or about to start, longer sleeps until the next kickoff inside the
    window, and it stops when nothing is left before the deadline."""
    end = time.time() + minutes * 60
    while True:
        res = main(out)
        save(out)
        now = datetime.now(timezone.utc)
        left = (end - time.time()) / 60
        gs = [g for k, v in res.items() if k != "updated" for g in v if not g["final"]]
        # live, or past its start time but not begun (a late start; postponed games turn "post" and drop out)
        live = [g for g in gs if g["state"] == "in" or (g["state"] == "pre" and when(g) and now - timedelta(hours=1) <= when(g) <= now)]
        nxt = sorted(w for w in (when(g) for g in gs if g["state"] == "pre") if w and w > now)
        if live or (nxt and (nxt[0] - now).total_seconds() < 35 * 60):
            wait = 5
        elif nxt and (nxt[0] - now).total_seconds() / 60 < left - 5:
            wait = min(15, (nxt[0] - now).total_seconds() / 60 - 5)
        else:
            print("watch: nothing live or due before the deadline; done")
            return
        if left < wait + 1:
            print("watch: out of time; the next scheduled run carries on")
            return
        print(f"watch: {len(live)} live, next kickoff {nxt[0]:%H:%M}Z" if nxt else f"watch: {len(live)} live", f"- sleeping {wait:.0f} min")
        time.sleep(wait * 60)


if __name__ == "__main__":
    if "--watch" in sys.argv:
        i = sys.argv.index("--watch")
        mins = float(sys.argv[i + 1])
        del sys.argv[i:i + 2]
        watch(sys.argv[1] if len(sys.argv) > 1 else "docs", mins)
    else:
        main()
