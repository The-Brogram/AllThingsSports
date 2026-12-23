"""NHL downloads: ESPN (games, DraftKings lines and props, probable goalies, injuries, standings), the NHL stats API (player and
team season stats) and DailyFaceoff (starting goalies). Sources and traps: briefs/nhl/research.md and sources.json.

Everything is fetched with curl (Python's own SSL has failed on this machine). Finished games are cached once in data/final/;
everything else is re-fetched each run.
"""
import json
import os
import re
import subprocess
import time
import unicodedata
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
SITE = "https://site.api.espn.com/apis/site/v2/sports/hockey/nhl"
CORE = "https://sports.core.api.espn.com/v2/sports/hockey/leagues/nhl"
STATS = "https://api.nhle.com/stats/rest/en"
SEASON = "20262027"
# ESPN abbreviation <- other sources' abbreviations
TO_ESPN = {"LAK": "LA", "TBL": "TB", "NJD": "NJ", "SJS": "SJ", "UTAH": "UTA"}
CLUBS = {"ANA", "BOS", "BUF", "CAR", "CBJ", "CGY", "CHI", "COL", "DAL", "DET", "EDM", "FLA", "LA", "MIN", "MTL", "NJ", "NSH", "NYI",
         "NYR", "OTT", "PHI", "PIT", "SEA", "SJ", "STL", "TB", "TOR", "UTA", "VAN", "VGK", "WPG", "WSH"}


def ab(x):
    x = (x or "").upper()
    return TO_ESPN.get(x, x)


def et_now():
    """Eastern time (fixed -5 in winter; -4 from the second Sunday of March to the first Sunday of November)."""
    u = datetime.now(timezone.utc)
    y = u.year
    mar = datetime(y, 3, 8, 7, tzinfo=timezone.utc)
    mar += timedelta(days=(6 - mar.weekday()) % 7)
    nov = datetime(y, 11, 1, 6, tzinfo=timezone.utc)
    nov += timedelta(days=(6 - nov.weekday()) % 7)
    return u + timedelta(hours=-4 if mar <= u < nov else -5)


def to_et(iso):
    u = datetime.strptime(iso.replace("Z", ""), "%Y-%m-%dT%H:%M").replace(tzinfo=timezone.utc)
    off = et_now() - datetime.now(timezone.utc)
    return u + timedelta(seconds=round(off.total_seconds() / 3600) * 3600)


def get(url, tries=3, ua=None):
    for i in range(tries):
        cmd = ["curl", "-s", "-L", "--compressed", "--max-time", "30", url]
        if ua:
            cmd[1:1] = ["-A", ua]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            if ua:
                return r.stdout
            try:
                return json.loads(r.stdout)
            except ValueError:
                pass
        time.sleep(1 + i)
    return None


def name_key(n):
    n = unicodedata.normalize("NFKD", n or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", n)


# ---------- ESPN ----------
def scoreboard(day):
    """day: YYYY-MM-DD (ET). ESPN's dates= is the ET game date."""
    return (get(f"{SITE}/scoreboard?dates={day.replace('-', '')}&limit=100") or {}).get("events", [])


def summary(eid, final=False):
    f = os.path.join(D, "final", f"{eid}.json")
    if final and os.path.exists(f):
        return json.load(open(f))
    s = get(f"{SITE}/summary?event={eid}")
    done = bool(s) and ((((s.get("header") or {}).get("competitions") or [{}])[0].get("status") or {}).get("type") or {}).get("state") == "post"
    if s and final and done:   # only a finished game is cached for good (a pre-game copy would block grading forever)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        keep = {k: s.get(k) for k in ("boxscore", "plays", "header", "gameInfo", "seasonseries", "leaders", "lastFiveGames", "injuries",
                                       "pickcenter", "goalies")}
        keep["plays"] = [p for p in (s.get("plays") or []) if p.get("scoringPlay")]
        json.dump(keep, open(f, "w"), separators=(",", ":"))
        return keep
    return s


def standings():
    return get("https://site.api.espn.com/apis/v2/sports/hockey/nhl/standings?level=3")


def props(eid):
    """DraftKings player props for one game: [{aid, market, line, price, open, upd}], in feed order (over first in each pair)."""
    out, page, pages = [], 1, 1
    while page <= pages:
        d = get(f"{CORE}/events/{eid}/competitions/{eid}/odds/100/propBets?limit=100&page={page}")
        if not d:
            break
        pages = d.get("pageCount", 1)
        for it in d.get("items", []):
            aid = re.search(r"athletes/(\d+)", (it.get("athlete") or {}).get("$ref", ""))
            am = (it.get("odds") or {}).get("american") or {}
            tgt = ((it.get("current") or {}).get("target") or {}).get("value")
            out.append(dict(aid=aid.group(1) if aid else None, market=it["type"]["name"], line=tgt, price=am.get("value"), open=am.get("open"),
                            upd=it.get("lastUpdated")))
        page += 1
    return out


def roster(team_id):
    """ESPN roster: {athlete id: (name, position)}."""
    r = get(f"{SITE}/teams/{team_id}/roster") or {}
    out = {}
    for grp in r.get("athletes", []):
        for a in grp.get("items", []):
            out[a["id"]] = (a.get("displayName"), (a.get("position") or {}).get("abbreviation"))
    return out


# ---------- DailyFaceoff ----------
def dailyfaceoff(day):
    """Starting goalies by ESPN team abbreviation: {ab: {n, st, rep, t}}. st is DailyFaceoff's status (Confirmed, Likely, Unconfirmed...)."""
    html = get(f"https://www.dailyfaceoff.com/starting-goalies/{day}", ua="Mozilla/5.0 (Macintosh) AllThingsSports-hub")
    if not html:
        return {}
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        return {}
    try:
        rows = json.loads(m.group(1))["props"]["pageProps"]["data"]
    except (ValueError, KeyError):
        return {}
    out = {}
    for r in rows:
        for side in ("home", "away"):
            out[ab(r.get(f"{side}TeamAbbreviation"))] = dict(n=r.get(f"{side}GoalieName"), st=r.get(f"{side}NewsStrengthName") or "Unconfirmed",
                                                             rep=r.get(f"{side}NewsSourceName"), t=r.get(f"{side}NewsCreatedAt"))
    return out


# ---------- NHL stats API ----------
def nhl_rows(kind, report, sort="points"):
    rows, start = [], 0
    while True:
        q = (f"{STATS}/{kind}/{report}?limit=100&start={start}&sort=%5B%7B%22property%22:%22{sort}%22,%22direction%22:%22DESC%22%7D%5D"
             f"&cayenneExp=seasonId={SEASON}%20and%20gameTypeId=2")
        d = get(q) or {}
        part = d.get("data", [])
        rows += part
        start += 100
        if len(part) < 100 or start >= d.get("total", 0):
            break
    return rows


def season_stats():
    """Skaters, goalies and teams for this season, in the old NHL stats-API row shape the hub reads.

    Since mid-December 2026 api.nhle.com/stats/rest refuses every season query ("Unsupported request (SEASON)"),
    so this reads NHL.com's per-team club stats (api-web) and adds what that feed lacks (hits, blocks, team
    power play, penalty kill, shots and faceoffs) from our own ESPN box scores in data/hub/. Power-play points
    are in neither source, so they stay empty."""
    import pandas as pd
    st = (get("https://api-web.nhle.com/v1/standings/now") or {}).get("standings", [])
    hub = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "hub")
    yr = int(SEASON[4:])
    try:
        P = pd.read_csv(os.path.join(hub, f"players_{yr}.csv.gz"))
        P = P[P.stype == 2].sort_values("date")
    except (OSError, ValueError):
        P = pd.DataFrame(columns=["name", "tm", "ht", "bs", "date"])
    last_tm = {name_key(n): t for n, t in zip(P.name, P.tm)}  # latest ESPN team per player (traded players)
    hb = P.groupby(P.name.map(name_key))[["ht", "bs"]].sum() if len(P) else None
    sk, gl = {}, {}
    for t in st:
        club = t["teamAbbrev"]["default"]
        d = get(f"https://api-web.nhle.com/v1/club-stats/{club}/now") or {}
        for r in d.get("skaters", []):
            n = f"{r['firstName']['default']} {r['lastName']['default']}"
            x = sk.setdefault(r["playerId"], dict(playerId=r["playerId"], skaterFullName=n, positionCode=r.get("positionCode"), teams=[], gamesPlayed=0,
                                                  goals=0, assists=0, points=0, plusMinus=0, penaltyMinutes=0, ppGoals=0, shGoals=0,
                                                  gameWinningGoals=0, shots=0, _toi=0.0, _fo=0.0, _fog=0, ppPoints=None))
            gp = r.get("gamesPlayed") or 0
            x["teams"].append(club)
            for a, b in (("gamesPlayed", "gamesPlayed"), ("goals", "goals"), ("assists", "assists"), ("points", "points"), ("plusMinus", "plusMinus"),
                         ("penaltyMinutes", "penaltyMinutes"), ("ppGoals", "powerPlayGoals"), ("shGoals", "shorthandedGoals"),
                         ("gameWinningGoals", "gameWinningGoals"), ("shots", "shots")):
                x[a] += r.get(b) or 0
            x["_toi"] += (r.get("avgTimeOnIcePerGame") or 0) * gp
            if r.get("faceoffWinPctg"):
                x["_fo"] += r["faceoffWinPctg"] * gp
                x["_fog"] += gp
        for r in d.get("goalies", []):
            n = f"{r['firstName']['default']} {r['lastName']['default']}"
            x = gl.setdefault(r["playerId"], dict(goalieFullName=n, teams=[], gamesPlayed=0, gamesStarted=0, wins=0, losses=0, otLosses=0,
                                                  shotsAgainst=0, saves=0, goalsAgainst=0, shutouts=0, timeOnIce=0))
            x["teams"].append(club)
            for a, b in (("gamesPlayed", "gamesPlayed"), ("gamesStarted", "gamesStarted"), ("wins", "wins"), ("losses", "losses"),
                         ("otLosses", "overtimeLosses"), ("shotsAgainst", "shotsAgainst"), ("saves", "saves"), ("goalsAgainst", "goalsAgainst"),
                         ("shutouts", "shutouts"), ("timeOnIce", "timeOnIce")):
                x[a] += r.get(b) or 0
    for x in sk.values():
        gp, k = x["gamesPlayed"] or 1, name_key(x["skaterFullName"])
        x["teamAbbrevs"] = last_tm.get(k) or x["teams"][-1]
        x["shootingPct"] = x["goals"] / x["shots"] if x["shots"] else None
        x["timeOnIcePerGame"] = x.pop("_toi") / gp
        fo, fog = x.pop("_fo"), x.pop("_fog")
        x["faceoffWinPct"] = fo / fog if fog else None
        if hb is not None and k in hb.index:
            x["hits"], x["blockedShots"] = int(hb.at[k, "ht"]), int(hb.at[k, "bs"])
    for x in gl.values():
        x["teamAbbrevs"] = last_tm.get(name_key(x["goalieFullName"])) or x["teams"][-1]
        x["savePct"] = x["saves"] / x["shotsAgainst"] if x["shotsAgainst"] else None
        x["goalsAgainstAverage"] = 3600 * x["goalsAgainst"] / x["timeOnIce"] if x["timeOnIce"] else None
    try:
        T = pd.read_csv(os.path.join(hub, f"teams_{yr}.csv.gz"))
        T = T[T.stype == 2]
        O = T[["gid", "tm", "sog", "fw", "ppg", "ppo", "pen"]].rename(columns=lambda c: "o_" + c if c != "gid" else c)
        T = T.merge(O, on="gid")
        T = T[T.tm != T.o_tm]
        agg = T.groupby("tm").agg(n=("gid", "size"), sog=("sog", "sum"), osog=("o_sog", "sum"), fw=("fw", "sum"), ofw=("o_fw", "sum"),
                                  ppg=("ppg", "sum"), ppo=("ppo", "sum"), oppg=("o_ppg", "sum"), oppo=("o_ppo", "sum"), pim=("pim", "sum"),
                                  pen=("pen", "sum"), drawn=("o_pen", "sum"), hit=("hit", "sum"), blk=("blk", "sum"),
                                  sho=("ga", lambda v: int((v == 0).sum())))
    except (OSError, ValueError, KeyError):
        agg = None
    tm = []
    for t in st:
        a = ab(t["teamAbbrev"]["default"])
        gp = t["gamesPlayed"] or 1
        r = dict(ab=a, teamFullName=t["teamName"]["default"], gamesPlayed=t["gamesPlayed"], wins=t["wins"], losses=t["losses"], otLosses=t["otLosses"],
                 points=t["points"], pointPct=t["pointPctg"], goalsFor=t["goalFor"], goalsAgainst=t["goalAgainst"], goalsForPerGame=t["goalFor"] / gp,
                 goalsAgainstPerGame=t["goalAgainst"] / gp, winsInRegulation=t.get("regulationWins"),
                 powerPlayPct=None, penaltyKillPct=None, shotsForPerGame=None, shotsAgainstPerGame=None, faceoffWinPct=None)
        if agg is not None and a in agg.index:
            g = agg.loc[a]
            r.update(powerPlayPct=float(g.ppg / g.ppo) if g.ppo else None, penaltyKillPct=float(1 - g.oppg / g.oppo) if g.oppo else None,
                     shotsForPerGame=float(g.sog / g.n), shotsAgainstPerGame=float(g.osog / g.n),
                     faceoffWinPct=float(g.fw / (g.fw + g.ofw)) if g.fw + g.ofw else None, penaltyMinutes=int(g.pim), penalties=int(g.pen),
                     drawn=int(g.drawn), hits=int(g.hit), blockedShots=int(g.blk), teamShutouts=int(g.sho))
        tm.append(r)
    return dict(sk=list(sk.values()), gl=list(gl.values()), tm=tm)
