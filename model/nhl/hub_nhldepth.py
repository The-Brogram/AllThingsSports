"""Data for the NHL hub's deeper Teams and Players pages, built from fetch_hub.py's history files (data/hub/, 2021-22 on).
Facts for reading only: the model does not use any of this.

Writes into the hub folder:
- nhlx.json         players index (everyone since 2021-22), this season's and last season's games, team box scores, goalie lines,
                    shot-zone totals per team, and today's injury report
- nhls.json         every skater game of this season and last (Stat leaders, rosters, game box scores, Team vs position)
- nhlp/<id>.json    one file per player: every game since 2021-22 (Player lookup and Goalie lookup)
- nhlsh/<TM>.json   one file per team: shot locations for and against on a grid, this season and last (Shot map);
                    nhlsh/NHL.json holds the league average per team game
"""
import csv
import gzip
import json
import os
import shutil
from collections import defaultdict

import nhl_data as ND

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
X0, CELL, NX, NY = 25, 4, 19, 22          # shot grid: x from 25 ft (inside the blue line) to 101 ft; y from -44 to 44, 4-ft cells
ZONES = ("slot", "high", "circles", "boards", "point", "behind", "long")
SKC = ["g", "a", "sog", "sm", "bs", "ht", "tk", "gv", "pm", "toi", "pptoi", "shtoi", "shft", "fw", "fl", "pim"]
GLC = ["start", "toi", "sa", "sv", "ga", "essv", "ppsv", "shsv"]


def zone(x, y):
    ay = abs(y)
    if x < 25:
        return "long"
    if x > 89:
        return "behind"
    if x < 54:
        return "point"
    if ay <= 9:
        return "slot" if x >= 69 else "high"
    return "circles" if ay <= 22 else "boards"


def rows(kind):
    """Every row of one kind (players, teams, shots) from fetch_hub.py's per-season files."""
    d, out = os.path.join(DATA, "hub"), []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.startswith(kind + "_") and f.endswith(".csv.gz"):
                out += list(csv.DictReader(gzip.open(os.path.join(d, f), "rt")))
    return out


def ext(det):
    return "SO" if "SO" in (det or "") else ("OT" if "OT" in (det or "") else "")


def i(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def injuries():
    """Today's ESPN injury report by team: [[name, position, status, date, note]]."""
    teams = (ND.get(f"{ND.SITE}/teams") or {}).get("sports", [{}])[0].get("leagues", [{}])[0].get("teams", [])
    tid = {str(t["team"]["id"]): ND.ab(t["team"]["abbreviation"]) for t in teams}
    out = {}
    for t in (ND.get(f"{ND.SITE}/injuries") or {}).get("injuries", []):
        ab = tid.get(str(t.get("id")))
        if not ab:
            continue
        out[ab] = [[x["athlete"].get("displayName", ""), ((x["athlete"].get("position") or {}).get("abbreviation") or ""), x.get("status", ""),
                    (x.get("date") or "")[:10], x.get("shortComment") or ""] for x in t.get("injuries", [])]
    return out


def build(hub):
    P, T, S = rows("players"), rows("teams"), rows("shots")
    if not T:
        print("NHL depth: no history files (run fetch_hub.py)")
        return {}
    seasons = sorted({int(r["season"]) for r in T})
    cur = seasons[-1]
    keep = {cur, cur - 1}
    # games of this season and last, oldest first
    gm = {}
    for r in T:
        if int(r["season"]) in keep and r["gid"] not in gm:
            gm[r["gid"]] = [r["gid"], r["date"], int(r["season"]), 1 if r["stype"] == "3" else 0, r["home"], r["away"], i(r["hs"]), i(r["as"]), ext(r["det"])]
    G = sorted(gm.values(), key=lambda g: (g[1], g[0]))
    gi = {g[0]: k for k, g in enumerate(G)}
    TR = [[gi[r["gid"]], r["tm"], i(r["sog"]), i(r["hit"]), i(r["blk"]), i(r["tk"]), i(r["gv"]), i(r["fw"]),
           float(r["fo_pct"]) if r["fo_pct"] else None, i(r["ppg"]), i(r["ppo"]), i(r["shg"]), i(r["pen"]), i(r["pim"])] for r in T if r["gid"] in gi]
    # players
    ply, games_of = {}, defaultdict(list)
    for r in P:
        a = r["aid"]
        p = ply.setdefault(a, {"n": r["name"], "tm": r["tm"], "pos": r["pos"], "s0": int(r["season"]), "s1": int(r["season"]), "gp": 0, "last": ""})
        p["gp"] += 1
        if r["date"] >= p["last"]:
            p.update(last=r["date"], tm=r["tm"], n=r["name"], s1=int(r["season"]))
            if r["pos"] not in ("F", ""):
                p["pos"] = r["pos"]
        games_of[a].append(r)
    pid = {a: k for k, a in enumerate(sorted(ply, key=lambda a: ply[a]["n"]))}
    PI = [[a, ply[a]["n"], ply[a]["tm"], ply[a]["pos"], ply[a]["s0"], ply[a]["s1"], ply[a]["gp"]] for a in sorted(pid, key=pid.get)]
    SK, GL = [], []
    for r in P:
        if r["gid"] not in gi:
            continue
        if r["pos"] == "G":
            GL.append([gi[r["gid"]], pid[r["aid"]], r["tm"]] + [i(r[k]) for k in GLC])
        else:
            SK.append([gi[r["gid"]], pid[r["aid"]], r["tm"], r["pos"][:1] if r["pos"] in ("C", "LW", "RW", "D") else "F"] + [i(r[k]) for k in SKC])
    SK.sort(key=lambda x: (x[0], x[1]))
    GL.sort(key=lambda x: (x[0], x[1]))
    # one file per player, every game since 2021-22
    pdir = os.path.join(hub, "nhlp")
    if os.path.isdir(pdir):
        shutil.rmtree(pdir)
    os.makedirs(pdir)
    for a, L in games_of.items():
        L.sort(key=lambda r: (r["date"], r["gid"]))
        out = []
        for r in L:
            home = r["tm"] == r["home"]
            gf, ga = (i(r["hs"]), i(r["as"])) if home else (i(r["as"]), i(r["hs"]))
            base = [r["date"], int(r["season"]), 1 if r["stype"] == "3" else 0, r["tm"], r["away"] if home else r["home"], 1 if home else 0, gf, ga, ext(r["det"])]
            out.append(base + [i(r[k]) for k in (GLC if r["pos"] == "G" else SKC)])
        p = ply[a]
        json.dump({"id": a, "n": p["n"], "tm": p["tm"], "pos": p["pos"], "g": out}, open(os.path.join(pdir, f"{a}.json"), "w"), separators=(",", ":"))
    # shots: zone totals per team and season (all seasons), grids for this season and last
    Z = {}
    grid = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))   # (team, season, side, strength) -> cell -> [attempts, on goal, goals]
    goals = defaultdict(list)
    tgames = defaultdict(set)
    for r in T:
        tgames[(r["tm"], int(r["season"]))].add(r["gid"])
    for r in S:
        s, x, y, k = int(r["season"]), float(r["x"]), float(r["y"]), r["kind"]
        z = zone(x, y)
        on, gl = k in ("sog", "goal"), k == "goal"
        for tm, side in ((r["tm"], "f"), (r["opp"], "a")) if r["stype"] == "2" else ():
            e = Z.setdefault(str(s), {}).setdefault(tm, {"f": {}, "a": {}, "gp": 0})[side].setdefault(z, [0, 0, 0])
            e[0] += 1
            e[1] += on
            e[2] += gl
            if s in keep and x >= X0 and r["stype"] == "2":
                c = min(NX - 1, int((x - X0) // CELL)) * NY + min(NY - 1, max(0, int((y + 44) // CELL)))
                for st in ("all", r["str"]):
                    v = grid[(tm, s, side, st)][c]
                    v[0] += 1
                    v[1] += on
                    v[2] += gl
        if gl and s == cur and r["stype"] == "2":
            goals[(r["tm"], "f")].append([round(x), round(y), r["str"]])
            goals[(r["opp"], "a")].append([round(x), round(y), r["str"]])
    for s, tms in Z.items():
        for tm, v in tms.items():
            v["gp"] = sum(1 for r in T if r["tm"] == tm and r["season"] == s and r["stype"] == "2")
    sdir = os.path.join(hub, "nhlsh")
    if os.path.isdir(sdir):
        shutil.rmtree(sdir)
    os.makedirs(sdir)
    rgp = defaultdict(int)   # regular-season games per team and season
    for r in T:
        if r["stype"] == "2":
            rgp[(r["tm"], int(r["season"]))] += 1
    league = {}
    for tm in sorted({k[0] for k in grid}):
        out = {"tm": tm, "x0": X0, "cell": CELL, "nx": NX, "ny": NY, "gp": {}, "g": {}, "goals": {"f": goals[(tm, "f")], "a": goals[(tm, "a")]}}
        for s in sorted(keep):
            out["gp"][s] = rgp[(tm, s)]
            for side in ("f", "a"):
                for st in ("all", "ev", "pp", "sh"):
                    cells = grid.get((tm, s, side, st))
                    if not cells:
                        continue
                    out["g"][f"{s}{side}{st}"] = {str(c): v for c, v in cells.items()}
                    L = league.setdefault(f"{s}{side}{st}", defaultdict(lambda: [0, 0, 0]))
                    for c, v in cells.items():
                        for k in range(3):
                            L[c][k] += v[k]
        json.dump(out, open(os.path.join(sdir, f"{tm}.json"), "w"), separators=(",", ":"))
    tot = {s: sum(rgp[(tm, s)] for tm in {k[0] for k in grid}) for s in keep}
    json.dump({"tm": "NHL", "x0": X0, "cell": CELL, "nx": NX, "ny": NY, "gp": tot,
               "g": {k: {str(c): [round(x / tot[int(k[:4])], 4) for x in v] for c, v in L.items()} for k, L in league.items()}},
              open(os.path.join(sdir, "NHL.json"), "w"), separators=(",", ":"))
    try:
        inj = injuries()
    except Exception as ex:  # noqa: BLE001
        print("NHL injuries skipped:", repr(ex))
        inj = {}
    last = G[-1][1] if G else ""
    meta = {"built": f"{ND.et_now():%b %-d, %Y %-I:%M %p} ET", "cur": cur, "seasons": seasons, "through": last, "zones": ZONES,
            "skc": SKC, "glc": GLC}
    json.dump(dict(meta, P=PI, G=G, T=TR, GL=GL, Z=Z, inj=inj), open(os.path.join(hub, "nhlx.json"), "w"), separators=(",", ":"))
    json.dump({"through": last, "S": SK}, open(os.path.join(hub, "nhls.json"), "w"), separators=(",", ":"))
    print(f"NHL depth: {len(PI)} players, {len(G)} games this season and last, {len(SK)} skater games, {len(S)} shot attempts")
    return {"nhlx.json": os.path.abspath(os.path.join(hub, "nhlx.json")), "nhls.json": os.path.abspath(os.path.join(hub, "nhls.json"))}


if __name__ == "__main__":
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "output", "hub"))
