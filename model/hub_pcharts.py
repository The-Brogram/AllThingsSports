"""Player charts (every sport's Players tab): one game-by-game file per player for this season and last, plus an index per sport.

  pc_<sport>.json        {sport, seasons: [last, this], keys: stat columns, players: [[id, name, team, pos, games this season, games last season]],
                          lines: {player id: {stat: DraftKings line or [milestone rungs]}} for the player's next game where one is posted}
  pc_<sport>/<id>.json   {g: [[date, season, team, opp, home (1 home, 0 away, 2 neutral), result, playoffs, ...stats in `keys` order]]}

Sports: nfl (nflverse weekly stats + PFR contact stats, via nflleaders.json), cfb (ESPN box scores), nba (ESPN box scores),
nhl (ESPN box scores, via nhlp/). Facts only; the lines are DraftKings' (ESPN feed), never ours.
A rookie simply has no rows last season, so his chart shows this season only.
"""
import csv
import glob
import gzip
import json
import os
import shutil
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))


def r2(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    if x != x:
        return None
    x = round(x, 2)
    return int(x) if x == int(x) else x


def write(hub, sp, seasons, keys, players, rows, lines=None, logos=None):
    """players: {id: [name, team, pos]}; rows: {id: [row, ...]} sorted by date."""
    d = os.path.join(hub, f"pc_{sp}")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    idx = []
    for pid, g in rows.items():
        if not g or pid not in players:
            continue
        g.sort(key=lambda r: r[0])
        n, tm, pos = players[pid]
        cur = sum(r[1] == seasons[1] for r in g)
        idx.append([pid, n, g[-1][2] or tm, pos, cur, len(g) - cur])
        json.dump({"g": g}, open(os.path.join(d, f"{pid}.json"), "w"), separators=(",", ":"), allow_nan=False)
    idx.sort(key=lambda x: (-x[4], x[1]))
    f = os.path.join(hub, f"pc_{sp}.json")
    json.dump(dict(sport=sp, seasons=seasons, keys=keys, players=idx, lines=lines or {}, logos=logos, built=datetime.now().strftime("%Y-%m-%d %H:%M")),
              open(f, "w"), separators=(",", ":"), allow_nan=False)
    print(f"Player charts {sp}: {len(idx)} players, seasons {seasons}")
    return {f"pc_{sp}.json": f, f"pc_{sp}": d}


# ---------- NFL ----------
NFLK = ["cmp", "att", "py", "ptd", "int", "sk", "car", "ry", "rtd", "rec", "tgt", "ryd", "rctd", "yac", "air", "fp", "ryac", "rybc", "btk"]
NFL_MK = {"Passing Yards Milestones": "py", "Passing Attempts Milestones": "att", "Passing Completions Milestones": "cmp", "Passing Touchdown Milestones": "ptd",
          "Interceptions Thrown Milestones": "int", "Rushing Yards Milestones": "ry", "Rushing Attempts Milestones": "car", "Receiving Yards Milestones": "ryd",
          "Receptions Milestones": "rec", "Passing + Rushing Yards Milestones": "pry", "Rushing + Receiving Yards Milestones": "rry"}


def nfl_lines():
    """DraftKings milestone rungs (ESPN feed, no prices) for each player's next game, from the latest snapshot in odds_log.csv."""
    f = os.path.join(ROOT, "output", "odds_log.csv")
    if not os.path.exists(f):
        return {}
    ids = {}
    for s in (2025, 2026):
        rf = os.path.join(ROOT, "data", f"roster_{s}.csv")
        if os.path.exists(rf):
            for r in csv.DictReader(open(rf)):
                if r.get("espn_id") not in (None, "", "NA") and r.get("gsis_id") not in (None, "", "NA"):
                    ids[str(int(float(r["espn_id"])))] = r["gsis_id"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    last, rungs = {}, {}
    for r in csv.DictReader(open(f)):
        mk = NFL_MK.get(r["market"])
        if not mk or not r["athlete"] or r["kick"] <= now:
            continue
        k = (r["event"], r["athlete"], mk)
        if r["snap"] > last.get(k, ""):
            last[k], rungs[k] = r["snap"], set()
        if r["snap"] == last[k]:
            rungs[k].add(float(r["line"]))
    out = {}
    for (ev, ath, mk), v in rungs.items():
        pid = ids.get(str(int(float(ath))))
        if pid and v:
            out.setdefault(pid, {})[mk] = sorted(int(x) if x == int(x) else x for x in v)
    return out


def nfl(hub):
    f = os.path.join(hub, "nflleaders.json")
    if not os.path.exists(f):
        return {}
    L = json.load(open(f))
    off = L["cols"]["off"]
    ix = {c: i for i, c in enumerate(off)}
    seasons = sorted(L["seasons"])
    score = {}
    for g in csv.DictReader(open(os.path.join(ROOT, "data", "games.csv"))):
        if g["home_score"] not in ("", "NA"):
            h, a = int(float(g["home_score"])), int(float(g["away_score"]))
            score[f"{g['season']}-{g['week']}-{g['home_team']}"] = (h, a)
            score[f"{g['season']}-{g['week']}-{g['away_team']}"] = (a, h)
    players, rows = {}, {}
    for s in seasons:
        for r in L["rows"][str(s)]:
            pid, wk, tm, opp, home, grp = r[:6]
            if grp not in ("QB", "RB", "WR", "TE"):
                continue
            v = r[6:]
            adv = L.get("adv", {}).get(pid, {}).get(f"{s}-{wk}", [None, None, None])
            vals = [v[ix[c]] if c in ix else None for c in NFLK[:16]] + adv
            day = L.get("day", {}).get(f"{s}-{wk}-{tm}", "")
            us, th = score.get(f"{s}-{wk}-{tm}", (None, None))
            res = f"{'W' if us > th else 'L' if us < th else 'T'} {us}-{th}" if us is not None else ""
            rows.setdefault(pid, []).append([day, s, tm, opp, home, res, 0] + vals)
            meta = L["players"].get(pid, {})
            players[pid] = [meta.get("n", pid), tm, grp]
    return write(hub, "nfl", seasons, NFLK, players, rows, nfl_lines())


# ---------- college ----------
CFBK = ["cmp", "att", "py", "ptd", "int", "car", "ry", "rtd", "tgt", "rec", "ryd", "rctd"]


def cfb(hub):
    sys.path.insert(0, os.path.join(ROOT, "cfb"))
    import pandas as pd
    import cfb_model as C
    d = C.load()
    p, g = d["players"].copy(), d["games"]
    seasons = sorted(p.season.unique())[-2:]
    p = p[p.season.isin(seasons)]
    tot = p.groupby("pid")[["att", "car", "targets"]].sum()
    keep = tot[(tot.att >= 20) | (tot.car >= 20) | (tot.targets >= 12)].index
    p = p[p.pid.isin(keep)]
    gi = g.set_index("game_id")
    et = lambda s: pd.Timestamp(s).tz_convert("America/New_York").strftime("%Y-%m-%d") if s else ""
    rows, players = {}, {}
    cols = ["comp", "att", "pass_y", "pass_td", "ints", "car", "rush_y", "rush_td", "targets", "rec", "rec_y", "rec_td"]
    for r in p.sort_values("date").itertuples():
        if r.game_id not in gi.index:
            continue
        x = gi.loc[r.game_id]
        home = 2 if x.neutral else (1 if r.team == x.home else 0)
        us, th = (x.hs, x.aw) if r.team == x.home else (x.aw, x.hs)
        res = "" if pd.isna(us) or pd.isna(th) else f"{'W' if us > th else 'L' if us < th else 'T'} {int(us)}-{int(th)}"
        pid = str(r.pid)
        rows.setdefault(pid, []).append([et(x.date), int(r.season), r.team, r.opp, home, res, int(x.stype == 3)] + [r2(getattr(r, c)) for c in cols])
        players[pid] = [r.name if isinstance(r.name, str) else pid, r.team, d["pos"].get(r.pid, "WR")]
    lg = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(hub, "logos", "cfb"))) if os.path.isdir(os.path.join(hub, "logos", "cfb")) else []
    return write(hub, "cfb", [int(s) for s in seasons], CFBK, players, rows, logos=lg)  # logos: teams that have one (FCS opponents mostly don't)


# ---------- NBA ----------
NBAK = ["min", "pts", "reb", "ast", "fg3", "stl", "blk", "tov", "oreb", "dreb", "fgm", "fga", "fg3a", "ftm", "fta", "pm"]


def nba(hub):
    import pandas as pd
    D = os.path.join(ROOT, "nba", "data")
    p = pd.read_csv(f"{D}/players.csv.gz", dtype={"pid": str, "game_id": str})
    g = pd.read_csv(f"{D}/games.csv", dtype={"game_id": str})
    g = g[g.completed.astype(bool)]
    seasons = sorted(g.season.unique())[-2:]
    g = g[g.season.isin(seasons)]
    p = p[(p.dnp != 1) & (p["min"] > 0)].merge(g[["game_id", "date_et", "season", "stype", "neutral", "hs", "as"]].rename(columns={"as": "aws"}), on="game_id")
    rows, players, lines = {}, {}, {}
    for r in p.sort_values("date_et").itertuples():
        us, th = (r.hs, r.aws) if r.home == 1 else (r.aws, r.hs)
        res = f"{'W' if us > th else 'L'} {int(us)}-{int(th)}"
        home = 2 if r.neutral else int(r.home)
        rows.setdefault(r.pid, []).append([r.date_et, int(r.season), r.team, r.opp, home, res, int(r.stype == 3)] + [r2(getattr(r, c)) for c in NBAK])
        players[r.pid] = [r.name, r.team, r.pos if isinstance(r.pos, str) else ""]
    t = os.path.join(hub, "nba.json")
    if os.path.exists(t):  # tonight's DraftKings main lines (kind 0 in nba.json)
        for x in json.load(open(t)).get("tonight", {}).get("players", []):
            for ln in x.get("l") or []:
                if ln[2] == 0:
                    lines.setdefault(x["id"], {})[ln[0]] = ln[1]
    return write(hub, "nba", [int(s) for s in seasons], NBAK, players, rows, lines)


# ---------- NHL ----------
NHLK = ["g", "a", "sog", "sm", "bs", "ht", "tk", "gv", "pm", "toi", "pptoi", "fw", "fl", "pim", "sa", "sv", "ga", "start"]
NHL_MK = {"pts": "pts", "sog": "sog", "goal": "g", "ast": "a", "saves": "sv"}  # nhl.json props markets -> chart stat


def nhl(hub):
    x = os.path.join(hub, "nhlx.json")
    if not os.path.exists(x):
        return {}
    X = json.load(open(x))
    seasons = sorted(X["seasons"])[-2:]
    skc, glc = X["skc"], X["glc"]
    rows, players = {}, {}
    for f in glob.glob(os.path.join(hub, "nhlp", "*.json")):
        P = json.load(open(f))
        gk = P.get("pos") == "G"
        cols = glc if gk else skc
        out = []
        for r in P["g"]:
            date, season, post, tm, opp, home, gf, ga, ext = r[:9]
            if season not in seasons:
                continue
            v = dict(zip(cols, r[9:]))
            res = f"{'W' if gf > ga else 'L'} {gf}-{ga}{' ' + ext if ext else ''}"
            out.append([date, season, tm, opp, int(home), res, int(post)] + [v.get(k) for k in NHLK])
        if out:
            rows[P["id"]] = out
            players[P["id"]] = [P["n"], P["tm"], P.get("pos", "")]
    lines = {}
    n = os.path.join(hub, "nhl.json")
    if os.path.exists(n):  # DraftKings lines posted for today's and upcoming games
        N = json.load(open(n))
        today = datetime.now().strftime("%Y-%m-%d")
        for day, gs in sorted(N.get("days", {}).items()):
            if day < today:
                continue
            for gm in gs:
                if gm.get("st") == "post":
                    continue
                for pr in gm.get("props") or []:
                    k = NHL_MK.get(pr.get("mk"))
                    if k and pr.get("line") is not None and pr.get("side") in ("over", "yes"):
                        lines.setdefault(pr["aid"], {}).setdefault(k, pr["line"])
    return write(hub, "nhl", seasons, NHLK, players, rows, lines)


def build(hub):
    files = {}
    for sp, fn in (("nfl", nfl), ("cfb", cfb), ("nba", nba), ("nhl", nhl)):
        try:
            files.update(fn(hub))
        except Exception as e:  # noqa: BLE001  one sport's data problem must not stop the others
            print(f"Player charts {sp} skipped:", repr(e))
    return files


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "output", "hub"))
