"""Site check: is anything on the public AllThingsSports site broken, empty, stale or against the house rules?

    python site_check.py                       # check the live site
    python site_check.py --base http://localhost:8766/ --out output/site_check/latest.json

Runs on GitHub every 3 hours and after each publish (site-check workflow; a failure turns the run red and GitHub
emails the owner), and as the first step of the daily deep check on this computer. It only reads: it never
fixes or publishes anything. Standard library plus curl, so it runs anywhere.

Each finding is FAIL (broken, empty or badly stale: needs a fix), WARN (worth a look) or OK.
Exit code 1 when anything FAILs.
"""
import argparse
import json
import os
import random
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

try:
    from zoneinfo import ZoneInfo
    ET = ZoneInfo("America/New_York")
except Exception:  # noqa: BLE001
    ET = timezone(timedelta(hours=-5))

LIVE = "https://the-brogram.github.io/AllThingsSports/"
UA = "Mozilla/5.0 (site check)"
NOW = datetime.now(timezone.utc)
RES = []


def note(level, area, msg):
    RES.append((level, area, msg))


def curl(url, head=False, timeout=30):
    """(status, body text)."""
    cmd = ["curl", "-s", "-L", "--compressed", "-A", UA, "--max-time", str(timeout), "-w", "\n%{http_code}", url]
    if head:
        cmd[1:1] = ["-I", "-o", "/dev/null"]
        cmd[-2] = "%{http_code}"
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    out = r.stdout
    if head:
        return int(out.strip() or 0), ""
    body, _, code = out.rpartition("\n")
    return int(code or 0), body


def get_json(url):
    code, body = curl(url)
    if code != 200:
        return code, None
    try:
        return code, json.loads(body)
    except ValueError:
        return code, None


def season_on(sport, d=None):
    m = (d or NOW.astimezone(ET)).month
    return {"nfl": m in (9, 10, 11, 12, 1, 2), "cfb": m in (8, 9, 10, 11, 12, 1), "nba": m in (10, 11, 12, 1, 2, 3, 4, 5, 6),
            "nhl": m in (10, 11, 12, 1, 2, 3, 4, 5, 6), "ucl": m in (9, 10, 11, 12, 1, 2, 3, 4, 5), "mlb": m in (3, 4, 5, 6, 7, 8, 9, 10)}[sport]


def when(s):
    """Parse the hub's several time stamp styles; naive times are Eastern."""
    if not s:
        return None
    s = str(s).strip().replace(" ET", "")
    for f in ("%Y-%m-%dT%H:%MZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            d = datetime.strptime(s, f)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    for f in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%b %d, %Y %I:%M %p", "%a %b %d, %Y %I:%M %p"):
        try:
            return datetime.strptime(s, f).replace(tzinfo=ET)
        except ValueError:
            pass
    for f in ("%a %b %d, %I:%M %p", "%b %d, %I:%M %p"):  # no year: the most recent such date
        try:
            d = datetime.strptime(f"{s} {NOW.astimezone(ET).year}", f + " %Y").replace(tzinfo=ET)
            return d - timedelta(days=365) if d > NOW + timedelta(days=2) else d
        except ValueError:
            pass
    return None


def fresh(area, stamp, hours, sport=None):
    """WARN past `hours`, FAIL past twice that, only while the sport is in season."""
    if sport and not season_on(sport):
        return
    d = when(stamp)
    if d is None:
        note("WARN", area, f"could not read its time stamp ({stamp!r})")
        return
    age = (NOW - d).total_seconds() / 3600
    if age > 2 * hours:
        note("FAIL", area, f"last built {age:.0f} hours ago ({stamp}); expected within {hours}")
    elif age > hours:
        note("WARN", area, f"last built {age:.0f} hours ago ({stamp}); expected within {hours}")


def need(area, cond, msg, level="FAIL"):
    if not cond:
        note(level, area, msg)
    return bool(cond)


def walk(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from walk(v, f"{path}.{k}")
            yield path, k, v
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, f"{path}[{i}]")


PROB_KEYS = {"ph", "pa", "nv", "p_model", "pd"}


def probs(area, data, keys=PROB_KEYS):
    bad = [(p, k, v) for p, k, v in walk(data) if k in keys and isinstance(v, (int, float)) and not isinstance(v, bool) and not 0 <= v <= 1]
    need(area, not bad, f"{len(bad)} chances outside 0-100%, e.g. {bad[0][0]}.{bad[0][1]} = {bad[0][2]}" if bad else "")


# ---------------------------------------------------------------- pages
PAGES = {"Home": "", "NFL": "nfl/", "College football": "college-football/", "NBA": "nba/", "NHL": "nhl/",
         "Champions League": "champions-league/", "Fantasy": "fantasy/", "Investing": "investing/"}
NEG = re.compile(r"(not|no|never|nothing is|isn.t|aren.t|without)\W+(\w+\W+){0,2}$", re.I)


def pages(base):
    def one(item):
        name, path = item
        return name, curl(base + path)
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(one, PAGES.items()))
    for name, (code, body) in got:
        area = f"page · {name}"
        if not need(area, code == 200, f"HTTP {code}"):
            continue
        need(area, len(body) > 100_000, f"only {len(body):,} bytes: the page looks cut off")
        need(area, "const D=null" not in body.replace(" ", ""), "the page was published without its data")
        text = re.sub(r"<[^>]+>", " ", body)
        for m in re.finditer(r"guarantee", text, re.I):
            before = text[max(0, m.start() - 40):m.start()]
            if not NEG.search(before):
                note("FAIL", area, f"says \"guarantee\" without a negation: …{before[-40:]}{text[m.start():m.start() + 30]}…")
                break


# ---------------------------------------------------------------- data files
def data(base):
    urls = ["nba.json", "nhl.json", "cfb.json", "nflleaders.json", "nflst.json", "nflteam.json", "players.json", "tonight.json",
            "scores.json", "ucl.json", "epl.json", "lal.json", "mlb.json", "investing.json", "fantasy.json", "picks.json", "teampos.json", "wrcb.json", "cfbl.json",
            "nbl.json", "nhlx.json", "nhls.json", "nhlw.json", "nbw.json"] + [f"pc_{s}.json" for s in ("nfl", "cfb", "nba", "nhl")]
    with ThreadPoolExecutor(8) as ex:
        got = dict(zip(urls, ex.map(lambda u: get_json(base + u), urls)))
    J = {}
    for u, (code, d) in got.items():
        if need(f"data · {u}", code == 200 and d is not None, f"HTTP {code}" if code != 200 else "not valid JSON"):
            J[u] = d

    if (d := J.get("nba.json")):
        a = "data · NBA"
        need(a, len(d.get("teams") or {}) == 30, f"{len(d.get('teams') or {})} teams, expected 30")
        need(a, len(d.get("players") or []) >= 300, f"player lookup has {len(d.get('players') or [])} players")
        t = d.get("tonight") or {}
        fresh("data · NBA tonight", t.get("built"), 30, "nba")
        probs(a, d)
    if (d := J.get("nhl.json")):
        a = "data · NHL"
        need(a, len(d.get("teams") or {}) == 32, f"{len(d.get('teams') or {})} teams, expected 32")
        need(a, len(d.get("sk") or []) >= 400, f"skater leaders list has {len(d.get('sk') or [])} players (NHL.com feed?)")
        need(a, len(d.get("gl") or []) >= 40, f"goalie leaders list has {len(d.get('gl') or [])} goalies")
        need(a, len(d.get("tl") or []) == 32, f"team leaders list has {len(d.get('tl') or [])} teams")
        need(a, bool(d.get("stand")), "standings are empty")
        fresh(a, d.get("built"), 30, "nhl")
        probs(a, d)
    if (d := J.get("cfb.json")):
        a = "data · College"
        need(a, len(d.get("teams") or {}) >= 100, f"{len(d.get('teams') or {})} teams")
        need(a, bool(d.get("games")), "no games", "WARN")
        fresh(a, d.get("built"), 24 * 8, "cfb")
        probs(a, d, {"pw", "nv", "p_model"})  # college ph/pa are projected points
    if (d := J.get("nflleaders.json")):
        s = str(max(d.get("seasons") or [0]))
        need("data · NFL stat leaders", len((d.get("rows") or {}).get(s) or []) > 1000 or not season_on("nfl"),
             f"only {len((d.get('rows') or {}).get(s) or [])} player games for {s}")
    if (d := J.get("nflst.json")):
        need("data · NFL standings", len(d.get("teams") or {}) == 32, f"{len(d.get('teams') or {})} teams, expected 32")
    if (d := J.get("nflteam.json")):
        need("data · NFL team lookup", bool(d.get("games")), "no games")
    if (d := J.get("players.json")):
        need("data · NFL player lookup", len(d.get("players") or {}) > 500, f"{len(d.get('players') or {})} players")
        fresh("data · NFL player lookup", d.get("built"), 24 * 8, "nfl")
    if (d := J.get("tonight.json")):
        fresh("data · home page board", d.get("built"), 30)
        probs("data · home page board", d)
        need("data · home page board", bool(d.get("games")), "no games listed", "WARN")
    if (d := J.get("scores.json")):
        fresh("data · live scores", d.get("updated"), 36)
        stuck = [g for k, v in d.items() if isinstance(v, list) for g in v
                 if isinstance(g, dict) and not g.get("final") and g.get("state") != "post" and when(g.get("date")) and (NOW - when(g.get("date"))).total_seconds() > 4 * 3600]
        need("data · live scores", not stuck, f"{len(stuck)} game(s) started over 4 hours ago still not final (scores run stalled?): "
             + ", ".join(f"{g.get('away')}@{g.get('home')}" for g in stuck[:5]), "WARN")
    if (d := J.get("ucl.json")):
        need("data · Champions League", len(d.get("table") or []) == 36, f"table has {len(d.get('table') or [])} teams, expected 36")
        fresh("data · Champions League", d.get("built"), 24 * 8, "ucl")
    for key, name in (("epl.json", "Premier League"), ("lal.json", "La Liga")):
        if (d := J.get(key)):
            need(f"data · {name}", len(d.get("table") or []) == 20, f"table has {len(d.get('table') or [])} teams, expected 20")
            need(f"data · {name}", len(d.get("fx") or []) == 380, f"{len(d.get('fx') or [])} fixtures, expected 380", "WARN")
            fresh(f"data · {name}", d.get("built"), 24 * 2, "ucl")
    if (d := J.get("mlb.json")):
        divs = (d.get("stand") or {}).get("divs") or []
        need("data · MLB", len(divs) == 6 and all(len(x.get("rows") or []) == 5 for x in divs), f"{len(divs)} divisions in the standings, expected 6 of 5")
        need("data · MLB", len(d.get("g") or []) >= 2400, f"{len(d.get('g') or [])} games, expected a full season or more")
        fin = [g for g in d.get("g") or [] if g.get("s") == "post"]
        if fin:
            g = random.choice(fin)
            code, f = get_json(f"{base}mlbg/{g['id']}.json")
            need("data · MLB game files", code == 200 and f is not None and "h2h" in f, f"mlbg/{g['id']}.json: HTTP {code}")
        if not d.get("off"):  # in season the GitHub run rebuilds it daily; off-season nothing changes
            fresh("data · MLB", d.get("built"), 30, "mlb")
    if (d := J.get("investing.json")):
        need("data · Investing", len(d.get("companies") or []) >= 400, f"{len(d.get('companies') or [])} companies")
        fresh("data · Investing", d.get("built"), 24 * 4)
    if (d := J.get("fantasy.json")):
        fresh("data · Fantasy", d.get("built"), 24 * 8, "nfl")
    for s, lo in (("nfl", 300), ("cfb", 1000), ("nba", 300), ("nhl", 500)):
        d = J.get(f"pc_{s}.json")
        if not d:
            continue
        a = f"data · {s.upper()} player charts"
        if need(a, len(d.get("players") or []) >= lo, f"{len(d.get('players') or [])} players"):
            for p in random.sample(d["players"][:200], 3):
                code, f = get_json(f"{base}pc_{s}/{p[0]}.json")
                need(a, code == 200 and f and f.get("g"), f"{p[1]}'s game file is missing or empty (HTTP {code})")
    return J


# ---------------------------------------------------------------- team badges (no logos or player photos since Dec 23, 2026)
def logos(base, J):
    """The pages draw team-colour badges from the colour table in the page; logo files and player photos must stay gone."""
    code, html = curl(base)
    need("badges", code == 200 and 'const TCOL={"nfl":' in html, "the team colour table is missing from the home page (badges would be blank)")
    need("badges", "logos/" not in html and "espncdn.com/i/headshots" not in html, "the home page still points at logo files or ESPN headshots")
    gone = ["logos/KC.png", "logos/nba/BOS.png", "heads.json", "nblh.json"]
    with ThreadPoolExecutor(4) as ex:
        codes = dict(zip(gone, ex.map(lambda p: curl(base + p, head=True)[0], gone)))
    left = [p for p, c in codes.items() if c == 200]
    need("badges", not left, f"retired logo or photo files are still served: {', '.join(left)}")
    hs = [f for f in ("nflleaders.json", "nflteam.json") if '"hs":"http' in json.dumps(J.get(f) or {})]
    need("badges", not hs, f"player photo links still in {', '.join(hs)}")


# ---------------------------------------------------------------- outside sources the programs depend on
def sources():
    espn = {"NFL": "football/nfl", "College football": "football/college-football", "NBA": "basketball/nba", "NHL": "hockey/nhl",
            "Champions League": "soccer/uefa.champions"}
    for n, p in espn.items():
        code, d = get_json(f"https://site.api.espn.com/apis/site/v2/sports/{p}/scoreboard")
        need(f"source · ESPN {n} scoreboard", code == 200 and isinstance((d or {}).get("events"), list), f"HTTP {code} or no events list")
    code, d = get_json("https://api-web.nhle.com/v1/standings/now")
    need("source · NHL.com standings", code == 200 and len((d or {}).get("standings") or []) == 32 or not season_on("nhl"),
         f"HTTP {code}, {len((d or {}).get('standings') or [])} teams")
    code, d = get_json("https://api-web.nhle.com/v1/club-stats/EDM/now")
    need("source · NHL.com club stats", code == 200 and (d or {}).get("skaters") or not season_on("nhl"), f"HTTP {code} or no skaters")
    y = NOW.astimezone(ET).year if NOW.astimezone(ET).month >= 8 else NOW.astimezone(ET).year - 1
    code, _ = curl(f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{y}.csv", head=True)
    need("source · nflverse player stats", code == 200 or not season_on("nfl"), f"HTTP {code} for the {y} weekly file", "WARN")


def report(base):
    order = {"FAIL": 0, "WARN": 1}
    rows = sorted(RES, key=lambda r: (order.get(r[0], 2), r[1]))
    nf, nw = sum(r[0] == "FAIL" for r in rows), sum(r[0] == "WARN" for r in rows)
    head = f"Site check {NOW.astimezone(ET):%a %b %-d, %-I:%M %p} ET · {base} · {nf} fail, {nw} warn"
    lines = [head, ""] + [f"{lv:4}  {a}: {m}" for lv, a, m in rows] + ([] if rows else ["OK    everything checked passed"])
    return nf, nw, head, rows, "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=LIVE)
    ap.add_argument("--out", help="also write the findings as JSON here")
    ap.add_argument("--no-sources", action="store_true", help="skip the outside-source checks")
    a = ap.parse_args()
    base = a.base if a.base.endswith("/") else a.base + "/"
    pages(base)
    J = data(base)
    logos(base, J)
    if not a.no_sources:
        sources()
    nf, nw, head, rows, text = report(base)
    print(text)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        json.dump(dict(at=NOW.isoformat(), base=base, fail=nf, warn=nw, findings=[dict(level=l, area=ar, msg=m) for l, ar, m in rows]),
                  open(a.out, "w"), indent=1)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(f"### {head}\n\n" + ("| | Where | What |\n|---|---|---|\n" + "".join(f"| {l} | {ar} | {m.replace('|', '/')} |\n" for l, ar, m in rows)
                                         if rows else "Everything checked passed.\n"))
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
