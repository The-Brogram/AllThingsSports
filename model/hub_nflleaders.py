"""NFL Players -> Stat leaders: python hub_nflleaders.py -> output/hub/nflleaders.json (season.py runs it on every rebuild).

One row per player per regular-season game (this season and last) so the page can filter by position, span of weeks,
team, home/away and opponent defense, and show totals or per-game numbers. Columns differ by position group:
offense (QB, RB, WR, TE), defense (DL, LB, DB) and kickers (K).

Facts only: nothing here is a model estimate.
"""
import csv
import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(ROOT, "data")
SEASONS = [2026, 2025]
GROUP = {"QB": "QB", "RB": "RB", "FB": "RB", "WR": "WR", "TE": "TE", "K": "K",
         "DE": "DL", "DT": "DL", "NT": "DL", "DL": "DL", "OLB": "LB", "ILB": "LB", "MLB": "LB", "LB": "LB",
         "CB": "DB", "S": "DB", "SAF": "DB", "FS": "DB", "SS": "DB", "DB": "DB"}
COLS = {
    "off": ["cmp", "att", "py", "ptd", "int", "sk", "pepa", "car", "ry", "rtd", "repa", "rec", "tgt", "ryd", "rctd", "yac", "air", "rfd", "ts", "fl", "fp"],
    "def": ["tkl", "solo", "tfl", "sk", "qbh", "dint", "pd", "ff", "dtd"],
    "k": ["fgm", "fga", "fg50", "lng", "xpm", "xpa"],
}
KIND = {"QB": "off", "RB": "off", "WR": "off", "TE": "off", "DL": "def", "LB": "def", "DB": "def", "K": "k"}


def num(x):
    try:
        return float(x) if x not in ("", "NA") else 0.0
    except ValueError:
        return 0.0


def r1(x):
    x = round(x, 2)
    return int(x) if x == int(x) else x


def vals(r, kind):
    n = lambda c: num(r.get(c, ""))
    if kind == "off":
        return [n("completions"), n("attempts"), n("passing_yards"), n("passing_tds"), n("passing_interceptions"), n("sacks_suffered"), n("passing_epa"),
                n("carries"), n("rushing_yards"), n("rushing_tds"), n("rushing_epa"), n("receptions"), n("targets"), n("receiving_yards"), n("receiving_tds"),
                n("receiving_yards_after_catch"), n("receiving_air_yards"), n("receiving_first_downs"), n("target_share"),
                n("rushing_fumbles_lost") + n("receiving_fumbles_lost") + n("sack_fumbles_lost"), n("fantasy_points_ppr")]
    if kind == "def":
        return [n("def_tackles_solo") + n("def_tackle_assists"), n("def_tackles_solo"), n("def_tackles_for_loss"), n("def_sacks"),
                n("def_qb_hits"), n("def_interceptions"), n("def_pass_defended"), n("def_fumbles_forced"), n("def_tds")]
    return [n("fg_made"), n("fg_att"), n("fg_made_50_59") + n("fg_made_60_"), n("fg_long"), n("pat_made"), n("pat_att")]


def adv():
    """Player charts: rushing yards after and before contact and broken tackles per game (PFR via nflverse), keyed by player id then "season-week"."""
    ids = {}
    for s in SEASONS:
        f = os.path.join(D, f"roster_{s}.csv")
        if os.path.exists(f):
            for r in csv.DictReader(open(f)):
                if r.get("pfr_id") not in (None, "", "NA") and r.get("gsis_id") not in (None, "", "NA"):
                    ids[r["pfr_id"]] = r["gsis_id"]
    out = defaultdict(dict)
    for s in SEASONS:
        for kind in ("rush", "rec"):
            f = os.path.join(D, f"advstats_week_{kind}_{s}.csv")
            if not os.path.exists(f):
                continue
            for r in csv.DictReader(open(f)):
                pid = ids.get(r["pfr_player_id"])
                if not pid or r.get("game_type", "REG") != "REG":
                    continue
                k = f"{s}-{int(r['week'])}"
                v = out[pid].setdefault(k, [0, 0, 0])
                if kind == "rush":
                    v[0], v[1] = r1(num(r["rushing_yards_after_contact"])), r1(num(r["rushing_yards_before_contact"]))
                    v[2] += int(num(r["rushing_broken_tackles"]))
                else:
                    v[2] += int(num(r["receiving_broken_tackles"]))
    return out


def build(dst):
    games, day = {}, {}
    for r in csv.DictReader(open(os.path.join(D, "games.csv"))):
        if r["season"] in map(str, SEASONS) and r["game_type"] == "REG":
            games[r["game_id"]] = (r["home_team"], r["away_team"])
            for t in (r["home_team"], r["away_team"]):
                day[f"{r['season']}-{r['week']}-{t}"] = r["gameday"]
    players, rows, through = {}, {}, {}
    hs = {}
    for s in SEASONS:
        R = []
        for r in csv.DictReader(open(os.path.join(D, f"stats_player_week_{s}.csv"))):
            if r["season_type"] != "REG" or r["game_id"] not in games:
                continue
            grp = GROUP.get(r["position"]) or GROUP.get(r["position_group"])
            if not grp:
                continue
            kind = KIND[grp]
            v = vals(r, kind)
            if not any(v):
                continue
            pid, tm = r["player_id"], r["team"]
            h, a = games[r["game_id"]]
            row = [pid, int(r["week"]), tm, a if tm == h else h, 1 if tm == h else 0, grp] + [r1(x) for x in v]
            R.append(row)
            through[s] = max(through.get(s, 0), int(r["week"]))
            if pid not in players or s == SEASONS[0]:
                players[pid] = {"n": r["player_display_name"] or r["player_name"], "pos": r["position"]}
            if r.get("headshot_url") not in (None, "", "NA"):
                hs.setdefault(pid, r["headshot_url"])
        rows[s] = R
    # no player photos on the hub (photo licensing, Dec 23, 2026): the pages show initials
    out = {"seasons": SEASONS, "through": through, "cols": COLS, "players": players, "rows": rows, "day": day, "adv": adv(), "advk": ["ryac", "rybc", "btk"]}
    with open(dst, "w") as f:
        json.dump(out, f, separators=(",", ":"))
    n = sum(len(v) for v in rows.values())
    print(f"NFL stat leaders: {n} player games ({', '.join(f'{s} through week {through.get(s)}' for s in SEASONS)}), {os.path.getsize(dst) // 1024} KB -> {dst}")
    return dst


if __name__ == "__main__":
    build(os.path.join(ROOT, "output", "hub", "nflleaders.json"))
