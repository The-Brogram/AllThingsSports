"""NFL Teams -> Team lookup: python hub_nflteam.py -> output/hub/nflteam.json (season.py runs it on every rebuild).

One file for the team dashboard: each team's record and division standing (from nflst.json, built just before),
key injuries (the latest NFL injury report plus players on a reserve list who played this season), and every game
of the season with the score, team stats for both sides (from nflverse play-by-play) and both teams' passing,
rushing and receiving box score (from nflverse weekly player stats). Facts only: nothing here is a model estimate.
"""
import csv
import gzip
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(ROOT, "data")
SEASON = 2026
REPORT = {"Out", "Doubtful", "Questionable"}


def num(x):
    try:
        return float(x) if x not in ("", "NA") else 0.0
    except ValueError:
        return 0.0


def i(x):
    return int(round(num(x)))


def mmss(s):
    try:
        m, sec = s.split(":")
        return int(m) * 60 + int(sec)
    except (ValueError, AttributeError):
        return 0


def team_stats():
    """Per game and offense: plays, yards, first downs, third and fourth downs, turnovers, sacks, penalties, time of possession."""
    S = defaultdict(lambda: defaultdict(float))
    drives = defaultdict(dict)
    with gzip.open(os.path.join(D, f"play_by_play_{SEASON}.csv.gz"), "rt") as f:
        for r in csv.DictReader(f):
            g, t = r["game_id"], r["posteam"]
            if not t or t == "NA":
                continue
            s = S[(g, t)]
            pt = r["play_type"]
            if r["aborted_play"] == "1" and pt not in ("pass", "run"):
                continue
            if pt in ("pass", "run") and r["two_point_attempt"] != "1":
                y = num(r["yards_gained"])
                s["plays"] += 1
                s["yds"] += y
                if pt == "pass":
                    s["py"] += y
                    s["patt"] += 1 if r["sack"] != "1" else 0
                else:
                    s["ry"] += y
                    s["car"] += 1
            s["fd"] += num(r["first_down_rush"]) + num(r["first_down_pass"]) + num(r["first_down_penalty"])
            s["3c"] += num(r["third_down_converted"])
            s["3a"] += num(r["third_down_converted"]) + num(r["third_down_failed"])
            s["4c"] += num(r["fourth_down_converted"])
            s["4a"] += num(r["fourth_down_converted"]) + num(r["fourth_down_failed"])
            s["int"] += num(r["interception"])
            s["fl"] += num(r["fumble_lost"])
            s["sk"] += num(r["sack"])
            if r["penalty"] == "1" and r["penalty_team"] == t:
                s["pen"] += 1
                s["peny"] += num(r["penalty_yards"])
            if r["fixed_drive"] not in ("", "NA") and r["drive_time_of_possession"] not in ("", "NA"):
                drives[(g, t)][r["fixed_drive"]] = mmss(r["drive_time_of_possession"])
    for k, d in drives.items():
        S[k]["top"] = sum(d.values())
    return S


def box():
    """Passing, rushing and receiving lines per game and team, plus the players seen (name, position, id)."""
    B = defaultdict(lambda: {"pass": [], "rush": [], "rec": []})
    P = {}
    with open(os.path.join(D, f"stats_player_week_{SEASON}.csv")) as f:
        for r in csv.DictReader(f):
            g, t, pid = r["game_id"], r["team"], r["player_id"]
            b = B[(g, t)]
            used = False
            if num(r["attempts"]) > 0:
                b["pass"].append([pid, i(r["completions"]), i(r["attempts"]), i(r["passing_yards"]), i(r["passing_tds"]), i(r["passing_interceptions"]), i(r["sacks_suffered"])])
                used = True
            if num(r["carries"]) > 0:
                b["rush"].append([pid, i(r["carries"]), i(r["rushing_yards"]), i(r["rushing_tds"])])
                used = True
            if num(r["targets"]) > 0 or num(r["receptions"]) > 0:
                b["rec"].append([pid, i(r["receptions"]), i(r["targets"]), i(r["receiving_yards"]), i(r["receiving_tds"])])
                used = True
            if used:
                P[pid] = {"n": r["player_display_name"] or r["player_name"], "pos": r["position"]}
    for b in B.values():
        b["pass"].sort(key=lambda x: -x[2])
        b["rush"].sort(key=lambda x: -x[2])
        b["rec"].sort(key=lambda x: -x[3])
    return B, P


def headshots(P):
    """The weekly roster rows. No player photos on the hub since Dec 23, 2026 (photo licensing): the pages show initials."""
    return list(csv.DictReader(open(os.path.join(D, f"roster_weekly_{SEASON}.csv"))))


def injuries(roster, played):
    """Latest injury report per team (Out, Doubtful, Questionable) and players now on a reserve list who played this season."""
    rep = defaultdict(list)
    wk = {}
    rows = list(csv.DictReader(open(os.path.join(D, f"injuries_{SEASON}.csv"))))
    for r in rows:
        if r["season_type"] == "REG" or r["game_type"] == "REG":
            wk[r["team"]] = max(wk.get(r["team"], 0), int(r["week"]))
    for r in rows:
        if int(r["week"]) == wk.get(r["team"]) and r["report_status"] in REPORT:
            inj = r["report_primary_injury"] or r["practice_primary_injury"]
            rep[r["team"]].append({"n": r["full_name"], "pos": r["position"], "st": r["report_status"], "inj": inj if inj != "NA" else "",
                                   "pr": r["practice_status"] if r["practice_status"] != "NA" else ""})
    order = {"Out": 0, "Doubtful": 1, "Questionable": 2}
    for t in rep:
        rep[t].sort(key=lambda x: order[x["st"]])
    lw = max(int(r["week"]) for r in roster)
    res = defaultdict(list)
    for r in roster:
        if int(r["week"]) == lw and r["status"] == "RES" and r["gsis_id"] in played:
            res[r["team"]].append({"id": r["gsis_id"], "n": r["full_name"], "pos": r["position"],
                                   "st": "Injured reserve" if r["status_description_abbr"] == "R01" else "Reserve list", "g": played[r["gsis_id"]]})
    for t in res:
        res[t].sort(key=lambda x: -x["g"])
    return {"week": wk, "report": rep, "res": res, "res_week": lw}


# team dashboard cards: (key, higher is better?) -- rank 1 is the best team either way, except blitz rate (1 = blitzes most)
DASH = [("ppg", True), ("ppp", True), ("epa", True), ("succ", True), ("prs", False), ("sk", False),
        ("papg", False), ("pappp", False), ("depa", False), ("blitz", True), ("dprs", True), ("dsk", True)]


def dash():
    """Season-to-date cards for the top of each team page (regular season, finished games only). Facts, not estimates:
    points from the schedule file, plays and dropbacks from nflverse play-by-play, pressures and blitzes from PFR's charting
    (nflverse advstats). Pressure and blitz rates use only games PFR has charted, over the same games' dropbacks."""
    import pandas as pd
    g = pd.read_csv(os.path.join(D, "games.csv"), low_memory=False)
    g = g[(g.season == SEASON) & (g.game_type == "REG") & g.home_score.notna()]
    sc = pd.concat([pd.DataFrame({"game_id": g.game_id, "t": g.home_team, "pf": g.home_score, "pa": g.away_score}),
                    pd.DataFrame({"game_id": g.game_id, "t": g.away_team, "pf": g.away_score, "pa": g.home_score})])
    p = pd.read_csv(os.path.join(D, f"play_by_play_{SEASON}.csv.gz"), low_memory=False,
                    usecols=["game_id", "season_type", "posteam", "defteam", "play_type", "two_point_attempt", "qb_dropback", "epa", "success", "sack"])
    p = p[(p.season_type == "REG") & p.game_id.isin(g.game_id) & (p.two_point_attempt != 1)]
    pl = p[p.play_type.isin(["pass", "run"])]
    db = p[(p.qb_dropback == 1) & p.epa.notna()]
    a = pd.read_csv(os.path.join(D, f"advstats_week_pass_{SEASON}.csv"))
    a = a[(a.season == SEASON) & (a.game_type == "REG")]
    charted = set(a.game_id)
    dbc = db[db.game_id.isin(charted)]
    T = sorted(set(sc.t))
    gp = sc.groupby("t").size()
    v = pd.DataFrame(index=T)
    v["ppg"] = sc.groupby("t").pf.sum() / gp
    v["papg"] = sc.groupby("t").pa.sum() / gp
    v["ppp"] = sc.groupby("t").pf.sum() / pl.groupby("posteam").size()
    v["pappp"] = sc.groupby("t").pa.sum() / pl.groupby("defteam").size()
    v["epa"] = db.groupby("posteam").epa.mean()
    v["depa"] = db.groupby("defteam").epa.mean()
    v["succ"] = db.groupby("posteam").success.mean()
    v["sk"] = db.groupby("posteam").sack.mean()
    v["dsk"] = db.groupby("defteam").sack.mean()
    v["prs"] = a.groupby("team").times_pressured.sum() / dbc.groupby("posteam").size()
    v["dprs"] = a.groupby("opponent").times_pressured.sum() / dbc.groupby("defteam").size()
    v["blitz"] = a.groupby("opponent").times_blitzed.sum() / dbc.groupby("defteam").size()
    teams = {}
    for k, hi in DASH:
        rk = v[k].rank(ascending=not hi, method="min")
        for t in T:
            if pd.notna(v.at[t, k]):
                teams.setdefault(t, {})[k] = [round(float(v.at[t, k]), 4), int(rk[t])]
    avg = {k: round(float(v[k].mean()), 4) for k, _ in DASH}
    return {"teams": teams, "avg": avg, "games": int(len(g)), "charted": len(charted)}


def build(dst):
    TS = team_stats()
    B, P = box()
    roster = headshots(P)
    seen = defaultdict(set)
    for (g, t), b in B.items():
        for k in ("pass", "rush", "rec"):
            for x in b[k]:
                seen[x[0]].add(g)
    played = {p: len(s) for p, s in seen.items()}
    # defenders and others who played also count for the reserve list: snap counts carry names, not ids
    snaps = defaultdict(int)
    for r in csv.DictReader(open(os.path.join(D, f"snap_counts_{SEASON}.csv"))):
        if num(r["offense_snaps"]) + num(r["defense_snaps"]) > 0:
            snaps[(r["team"], r["player"])] += 1
    for r in roster:
        k = (r["team"], r["full_name"])
        if k in snaps:
            played[r["gsis_id"]] = max(played.get(r["gsis_id"], 0), snaps[k])
    INJ = injuries(roster, played)

    games, sched = {}, defaultdict(list)
    for r in csv.DictReader(open(os.path.join(D, "games.csv"))):
        if r["season"] != str(SEASON):
            continue
        g, a, h = r["game_id"], r["away_team"], r["home_team"]
        fin = r["home_score"] not in ("", "NA")
        rec = {"wk": int(r["week"]), "type": r["game_type"], "date": r["gameday"], "time": r["gametime"], "a": a, "h": h, "fin": fin}
        if fin:
            rec.update(as_=int(r["away_score"]), hs=int(r["home_score"]), ot=r["overtime"] == "1")
            st = {}
            for t in (a, h):
                s = TS.get((g, t))
                if s:
                    st[t] = {k: int(round(v)) for k, v in s.items()}
            rec["st"] = st
            rec["box"] = {t: B[(g, t)] for t in (a, h) if (g, t) in B}
        games[g] = rec
        sched[a].append(g)
        sched[h].append(g)
    for t in sched:
        sched[t].sort(key=lambda g: (games[g]["date"], games[g]["time"]))

    st = json.load(open(os.path.join(ROOT, "output", "hub", "nflst.json")))
    used = {x[0] for gm in games.values() for b in gm.get("box", {}).values() for k in ("pass", "rush", "rec") for x in b[k]}
    used |= {x["id"] for L in INJ["res"].values() for x in L}
    out = {"season": SEASON, "through": st.get("through"), "last": st.get("last"),
           "standings": {"teams": st["teams"], "divs": st["divs"]},
           "inj_week": INJ["week"], "res_week": INJ["res_week"], "report": INJ["report"], "res": INJ["res"],
           "games": games, "sched": sched, "dash": dash(), "players": {p: P[p] for p in used if p in P}}
    with open(dst, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    fin = sum(1 for g in games.values() if g["fin"])
    print(f"NFL team lookup: {len(sched)} teams, {fin} finished games with box scores, {len(out['players'])} players, {os.path.getsize(dst) // 1024} KB -> {dst}")
    return dst


if __name__ == "__main__":
    build(os.path.join(ROOT, "output", "hub", "nflteam.json"))
