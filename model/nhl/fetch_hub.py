"""History for the NHL hub's Teams and Players pages (facts for reading; the model does not use any of this).

Every finished NHL regular-season and playoff game from 2021-22 on, from ESPN's game summary:
Files are split by season (data/hub/<kind>_<season>.csv.gz, season = the year it ends) so a finished season's files never change
and each daily run rewrites only the current season's.
- players  one row per player per game: every box-score stat ESPN keeps (skaters: goals, assists, shots,
                           missed shots, blocks, hits, takeaways, giveaways, +/-, ice time by strength, shifts, faceoffs,
                           penalties; goalies: shots against, saves by strength, goals against, ice time)
- teams    one row per team per game: the team box score (shots, hits, blocks, faceoffs, power play, penalties)
- shots    one row per shot attempt (goal, shot on goal, missed, blocked) with the rink location, turned so
                           every team shoots at the same net: x 0 = centre ice, 89 = the goal line; y across the ice.
                           Blocked attempts are credited to the shooting team, at the spot where they were blocked.

Games already in the compiled files are never fetched again, so a run only adds new finals (GitHub keeps no other cache).
Run: ../venv/bin/python fetch_hub.py [--max N]
"""
import csv
import gzip
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import nhl_data as ND

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
FIRST = (2021, 10)
CLUBS = ND.CLUBS | {"ARI"}   # the Arizona Coyotes played through 2023-24
HUB = os.path.join(D, "hub")
GCOLS = ["gid", "date", "season", "stype", "home", "away", "hs", "as", "det"]
PCOLS = GCOLS + ["aid", "name", "tm", "pos", "start", "g", "a", "sog", "sm", "bs", "ht", "tk", "gv", "pm", "toi", "pptoi", "shtoi", "estoi",
                 "shft", "fw", "fl", "pn", "pim", "ga", "sa", "sv", "essv", "ppsv", "shsv"]
TCOLS = GCOLS + ["tm", "opp", "ha", "gf", "ga", "sog", "hit", "blk", "tk", "gv", "fw", "fo_pct", "ppg", "ppo", "shg", "pen", "pim"]
SCOLS = ["gid", "date", "season", "stype", "tm", "opp", "aid", "per", "kind", "str", "x", "y", "shot"]
KIND = {"Goal": "goal", "Shot": "sog", "Missed": "miss", "Blocked": "blk"}
STR = {"even-strength": "ev", "power-play": "pp", "short-handed": "sh", "shorthanded": "sh"}


def secs(t):
    try:
        m, s = str(t).split(":")
        return int(m) * 60 + int(s)
    except ValueError:
        return 0


def num(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return ""


def months():
    y, m = FIRST
    now = ND.et_now()
    while (y, m) <= (now.year, now.month):
        if m not in (7, 8):
            yield f"{y}{m:02d}"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def games():
    out = {}
    for mo in months():
        d = ND.get(f"{ND.SITE}/scoreboard?dates={mo}&limit=1000") or {}
        for e in d.get("events", []):
            c = e["competitions"][0]
            teams = [ND.ab(x["team"]["abbreviation"]) for x in c["competitors"]]
            if e["season"]["type"] not in (2, 3) or not e["status"]["type"].get("completed") or not all(t in CLUBS for t in teams):
                continue
            h = next(x for x in c["competitors"] if x["homeAway"] == "home")
            a = next(x for x in c["competitors"] if x["homeAway"] == "away")
            out[e["id"]] = dict(gid=e["id"], date=f"{ND.to_et(e['date'][:16]):%Y-%m-%d}", season=e["season"]["year"], stype=e["season"]["type"],
                                home=ND.ab(h["team"]["abbreviation"]), away=ND.ab(a["team"]["abbreviation"]), hs=int(h["score"]),
                                **{"as": int(a["score"])}, det=e["status"]["type"].get("shortDetail", ""))
    return out


def one(g):
    """(player rows, team rows, shot rows) for one finished game, or None when ESPN has no box score."""
    s = ND.get(f"{ND.SITE}/summary?event={g['gid']}")
    b = (s or {}).get("boxscore") or {}
    if not b.get("players"):
        return None
    base = [g[k] for k in GCOLS]
    P, T, S = [], [], []
    for t in b["players"]:
        tm = ND.ab(t["team"]["abbreviation"])
        for grp in t["statistics"]:
            nm = grp.get("name")
            if nm not in ("forwards", "defenses", "goalies"):
                continue
            for i, a in enumerate(grp.get("athletes", [])):
                r = dict(zip(grp["labels"], a["stats"]))
                ath = a["athlete"]
                pos = (ath.get("position") or {}).get("abbreviation") or ("D" if nm == "defenses" else "G" if nm == "goalies" else "F")
                if nm == "goalies":
                    if not secs(r.get("TOI")):
                        continue
                    P.append(base + [ath["id"], ath["displayName"], tm, "G", 1 if i == 0 else 0] + [""] * 4 + [""] * 4 + ["", secs(r.get("TOI"))]
                             + [""] * 7 + [num(r.get("PIM")), num(r.get("GA")), num(r.get("SA")), num(r.get("SV")), num(r.get("ESSV")),
                                           num(r.get("PPSV")), num(r.get("SHSV"))])
                else:
                    P.append(base + [ath["id"], ath["displayName"], tm, pos, "", num(r.get("G")), num(r.get("A")), num(r.get("S")), num(r.get("SM")),
                                     num(r.get("BS")), num(r.get("HT")), num(r.get("TK")), num(r.get("GV")), num(r.get("+/-")), secs(r.get("TOI")),
                                     secs(r.get("PPTOI")), secs(r.get("SHTOI")), secs(r.get("ESTOI")), num(r.get("SHFT")), num(r.get("FW")),
                                     num(r.get("FL")), num(r.get("PN")), num(r.get("PIM"))] + [""] * 6)
    ids = {}
    for t in b.get("teams") or []:
        tm = ND.ab(t["team"]["abbreviation"])
        ids[str(t["team"]["id"])] = tm
    for t in b.get("teams") or []:
        tm = ND.ab(t["team"]["abbreviation"])
        st = {x["name"]: x.get("displayValue") for x in t.get("statistics", [])}
        home = tm == g["home"]
        opp = g["away"] if home else g["home"]
        T.append(base + [tm, opp, "H" if home else "A", g["hs"] if home else g["as"], g["as"] if home else g["hs"], num(st.get("shotsTotal")),
                         num(st.get("hits")), num(st.get("blockedShots")), num(st.get("takeaways")), num(st.get("giveaways")), num(st.get("faceoffsWon")),
                         st.get("faceoffPercent") or "", num(st.get("powerPlayGoals")), num(st.get("powerPlayOpportunities")),
                         num(st.get("shortHandedGoals")), num(st.get("penalties")), num(st.get("penaltyMinutes"))])
    # shot locations: ESPN's x runs -100..100 along the rink; each team's attempts are turned to shoot at the +x net. A team
    # changes ends each period, so the side it attacks is taken per team and period from where most of its attempts were.
    plays = [p for p in s.get("plays") or [] if (p.get("type") or {}).get("text") in KIND and p.get("coordinate") and (p.get("team") or {}).get("id")]
    side = {}
    for p in plays:
        k = (str(p["team"]["id"]), (p.get("period") or {}).get("number"))
        x = p["coordinate"].get("x")
        if x is not None and (p["type"]["text"] != "Blocked"):
            side[k] = side.get(k, 0) + (1 if x > 0 else -1)
    for p in plays:
        tid, per = str(p["team"]["id"]), (p.get("period") or {}).get("number")
        tm = ids.get(tid)
        if not tm or per is None or per > 4:
            continue
        x, y = p["coordinate"].get("x"), p["coordinate"].get("y")
        if x is None or y is None:
            continue
        sg = 1 if side.get((tid, per), 0) >= 0 else -1
        x, y = x * sg, y * sg
        kind = KIND[p["type"]["text"]]
        if kind == "blk":   # ESPN credits a blocked shot to the blocking team and places it where it was blocked
            tm = g["away"] if tm == g["home"] else g["home"]
            x, y = -x, -y
        parts = p.get("participants") or []
        shooter = next((q["athlete"]["id"] for q in parts if q.get("type") in ("scorer", "shooter")), parts[0]["athlete"]["id"] if parts else "")
        if kind == "blk":
            shooter = next((q["athlete"]["id"] for q in parts if q.get("type") == "shooter"), "")
        txt = p.get("text") or ""
        shot = next((w for w in ("Wrist", "Slap", "Snap", "Backhand", "Tip-In", "Deflected", "Wrap-around", "Poke", "Bat", "Between Legs", "Cradle")
                     if w in txt), "")
        S.append([g["gid"], g["date"], g["season"], g["stype"], tm, g["away"] if tm == g["home"] else g["home"], shooter, per, kind,
                  STR.get(((p.get("strength") or {}).get("abbreviation") or ""), "ev"), x, y, shot])
    return P, T, S


def load(kind):
    """Every row of one kind (players, teams, shots), all seasons."""
    out = []
    if os.path.isdir(HUB):
        for f in sorted(os.listdir(HUB)):
            if f.startswith(kind + "_") and f.endswith(".csv.gz"):
                out += list(csv.reader(gzip.open(os.path.join(HUB, f), "rt")))[1:]
    return out


def main():
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 10 ** 6
    gs = games()
    P, T, S = load("players"), load("teams"), load("shots")
    have = {r[0] for r in T}
    todo = [g for k, g in sorted(gs.items(), key=lambda kv: kv[1]["date"]) if k not in have][:mx]
    print(len(gs), "finished games since 2021-22;", len(have), "on file;", len(todo), "to fetch")
    done = 0
    with ThreadPoolExecutor(8) as ex:
        for res in ex.map(one, todo):
            if res:
                P += res[0]
                T += res[1]
                S += res[2]
                done += 1
                if done % 250 == 0:
                    print(done, "fetched", flush=True)
    if not done:
        print("nothing new")
        return
    new_seasons = {str(g["season"]) for g in todo}
    os.makedirs(HUB, exist_ok=True)
    for kind, cols, rows in (("players", PCOLS, P), ("teams", TCOLS, T), ("shots", SCOLS, S)):
        si = cols.index("season")
        for season in sorted(new_seasons):   # rewrite only the seasons that got new games
            part = sorted((r for r in rows if str(r[si]) == season), key=lambda r: (r[1], r[0]))
            with gzip.open(os.path.join(HUB, f"{kind}_{season}.csv.gz"), "wt") as fh:
                w = csv.writer(fh)
                w.writerow(cols)
                w.writerows(part)
    print(done, "new games;", len({r[0] for r in T}), "games on file;", len(P), "player rows;", len(S), "shot attempts")


if __name__ == "__main__":
    main()
