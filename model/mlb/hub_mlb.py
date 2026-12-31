"""MLB pages for the hub: mlb.json (seasons, standings, the date rail, game rows, leaders, track record) and mlbg/<id>.json (one game's
tabs: line score, box score, starting pitchers, head-to-head, the run simulation). Called from season.py inside a try.

Market-centred (briefs/mlb/decisions.md): the win and over chances shown are DraftKings' prices with the margin removed; the run
simulation (mlb_model.py) adds team totals, first five innings and extra innings, labelled as ours. The run line shown is DraftKings'.
ESPN only: no MLB Stats API, Baseball Savant or FanGraphs.
"""
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mlb_live as LV  # noqa: E402
import mlb_model as M  # noqa: E402
from mlb_people import Walk  # noqa: E402
from mlb_data import DATA, SITE, get, load, novig, save  # noqa: E402

ET = ZoneInfo("America/New_York")
DIVS = {"AL East": ["NYY", "BOS", "BAL", "TOR", "TB"], "AL Central": ["CHW", "CLE", "MIN", "DET", "KC"], "AL West": ["HOU", "TEX", "SEA", "ATH", "LAA"],
        "NL East": ["PHI", "ATL", "MIA", "WSH", "NYM"], "NL Central": ["CHC", "PIT", "STL", "CIN", "MIL"], "NL West": ["SD", "LAD", "ARI", "SF", "COL"]}
DIV_OF = {t: d for d, ts in DIVS.items() for t in ts}


def r4(x):
    return None if x is None else round(float(x), 4)


def et_day(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- schedule (current season, from ESPN's scoreboard)
def schedule(year):
    """Every regular-season and postseason game ESPN lists for a season, with its state, score, probables and pre-game prices."""
    def month(m):
        d = get(f"{SITE}/scoreboard?dates={year}{m:02d}&limit=1000") or {}
        return d.get("events", []), (d.get("leagues") or [{}])[0].get("season")
    rows, season = [], {}
    with ThreadPoolExecutor(6) as ex:
        for evs, s in ex.map(month, range(2, 12)):
            for e in evs:
                if e["season"]["year"] == year and e["season"]["type"] == 1 and not season.get("spring"):
                    season["spring"] = et_day(e["date"])  # first spring-training game

                if e["season"]["type"] not in (2, 3) or e["season"]["year"] != year:
                    continue
                c = e["competitions"][0]
                H = next(x for x in c["competitors"] if x["homeAway"] == "home")
                A = next(x for x in c["competitors"] if x["homeAway"] == "away")
                if H["team"]["abbreviation"] in ("AL", "NL"):
                    continue
                st = c["status"]["type"]
                pr = lambda x: ((x.get("probables") or [{}])[0].get("athlete") or {})
                row = dict(id=e["id"], t=e["date"], d=et_day(e["date"]), st=e["season"]["type"], yr=year, h=H["team"]["abbreviation"],
                           a=A["team"]["abbreviation"], s={"pre": "pre", "in": "in", "post": "post"}.get(st["state"], "pre"),
                           det=st.get("shortDetail"), tbc=not c.get("timeValid", True), v=(c.get("venue") or {}).get("fullName"),
                           ind=bool((c.get("venue") or {}).get("indoor")), tv=", ".join(b for x in c.get("broadcasts") or [] for b in x.get("names", []))[:40],
                           hp=[pr(H).get("id"), pr(H).get("displayName")] if pr(H) else None, ap=[pr(A).get("id"), pr(A).get("displayName")] if pr(A) else None)
                if st["name"] in ("STATUS_POSTPONED", "STATUS_CANCELED", "STATUS_SUSPENDED"):
                    row["s"] = "ppd"
                if row["s"] != "pre":
                    row.update(hs=int(H.get("score") or 0), as_=int(A.get("score") or 0), hl=[int(l.get("value") or 0) for l in H.get("linescores", [])],
                               al=[int(l.get("value") or 0) for l in A.get("linescores", [])], inn=c["status"].get("period"))
                rows.append(row)
    return sorted(rows, key=lambda r: (r["t"], r["id"])), season


def pregame_prices(rows, days=2):
    """DraftKings prices from the game summary's pickcenter for games in the next `days` days (finished games keep closing prices)."""
    now = datetime.now(timezone.utc)
    near = [r for r in rows if r["s"] in ("pre", "in") and datetime.fromisoformat(r["t"].replace("Z", "+00:00")) - now < timedelta(days=days)]
    def one(r):
        j = get(f"{SITE}/summary?event={r['id']}") or {}
        for p in j.get("pickcenter") or []:
            if str((p.get("provider") or {}).get("id")) not in ("100", "58") or "Live" in (p.get("provider") or {}).get("name", ""):
                continue
            h, a = p.get("homeTeamOdds") or {}, p.get("awayTeamOdds") or {}
            ph = novig(h.get("moneyLine"), a.get("moneyLine"))
            if ph is None:
                continue
            out = dict(ml=[h.get("moneyLine"), a.get("moneyLine")], ph=round(ph, 4), bk=p["provider"].get("name"))
            if p.get("overUnder"):
                po = novig(p.get("overOdds"), p.get("underOdds"))
                out.update(ou=p["overUnder"], po=r4(po))
            hp, ap = (h.get("spreadOdds"), a.get("spreadOdds"))
            prl = novig(hp, ap)
            if prl is not None and abs(prl - ph) > 0.02:
                out["rl"] = [-1.5 if prl < ph else 1.5, hp, ap]
            return r["id"], out
        return r["id"], None
    with ThreadPoolExecutor(8) as ex:
        for eid, o in ex.map(one, near):
            if o:
                next(r for r in rows if r["id"] == eid).update(o)


# ---------------------------------------------------------------- the simulation, cached by game and prices
def sims(rows):
    cache = load("sim.json", {})
    out = {}
    todo = []
    for r in rows:
        if not r.get("ph") or not r.get("ou") or r.get("po") is None:
            continue
        key = f"{r['ph']}|{r['ou']}|{r['po']}|{r['st']}"
        c = cache.get(r["id"])
        if c and c.get("k") == key:
            out[r["id"]] = c["m"]
        else:
            todo.append((r, key))
    if todo:
        from multiprocessing import Pool
        with Pool(8) as pool:
            for eid, key, m in pool.imap_unordered(_sim_one, todo, chunksize=20):
                cache[eid] = dict(k=key, m=m)
                out[eid] = m
        save("sim.json", cache)
    return out


def _sim_one(x):
        r, key = x
        lh, la, s = M.fit(r["ph"], r["po"], r["ou"], post=r["st"] == 3, n=8000, seed=int(r["id"]) % 100000)
        m = M.markets(s, r["ou"], (r.get("rl") or [-1.5])[0])
        return r["id"], key, dict(rl=r4(m["rl_home"]), x=r4(m["xinn"]), eh=round(m["exp_h"], 2), ea=round(m["exp_a"], 2),
                                  f5=[r4(m["f5"]["h"]), r4(m["f5"]["tie"]), r4(m["f5"]["a"]), round(m["f5"]["exp"], 2), r4(m["f5"]["o45"])],
                                  tth={str(k): r4(v) for k, v in m["tt_h"].items()}, tta={str(k): r4(v) for k, v in m["tt_a"].items()}, sc=m["scores"])


# ---------------------------------------------------------------- season stats from box scores
def season_stats(year, games):
    """Walk the season's box scores in date order: pitcher lines before each game (for the Pitchers tab), season totals (leaders),
    team records before each game."""
    box = load(os.path.join("box", f"{year}.json"), {})
    order = sorted((g for g in games if g["yr"] == year and g["id"] in box), key=lambda g: (g["t"], g["id"]))
    pit = defaultdict(lambda: dict(g=0, gs=0, outs=0, h=0, er=0, bb=0, k=0, hr=0, w=0, l=0, sv=0, last=[]))
    bat = defaultdict(lambda: dict(g=0, ab=0, r=0, h=0, rbi=0, hr=0, bb=0, k=0))
    rec = defaultdict(lambda: [0, 0])
    names, team_of, hand = {}, {}, {}
    pre = {}
    for g in order:
        b = box[g["id"]]
        hand.update(b.get("hand", {}))
        snap = {}
        for side in ("H", "A"):
            sp = next((p for p in b.get(side, {}).get("pit", []) if p[11]), None)
            if sp:
                P = pit[sp[0]]
                snap[side] = dict(id=sp[0], n=sp[1], **{k: P[k] for k in ("g", "gs", "outs", "h", "er", "bb", "k", "hr", "w", "l")}, last=P["last"][-3:])
        pre[g["id"]] = dict(sp=snap, rec={"H": list(rec[g["h"]]), "A": list(rec[g["a"]])})
        for side in ("H", "A"):
            S = b.get(side) or {}
            for p in S.get("pit", []):
                P = pit[p[0]]
                names[p[0]], team_of[p[0]] = p[1], S.get("team")
                P["g"] += 1
                P["gs"] += p[11]
                for k, i in (("outs", 2), ("h", 3), ("er", 5), ("bb", 6), ("k", 7), ("hr", 8)):
                    P[k] += p[i]
                P["w"] += p[10] == "W"
                P["l"] += p[10] == "L"
                P["sv"] += p[10] == "S"
                if p[11]:
                    P["last"].append([g["d"], g["a"] if side == "H" else g["h"], side, p[2], p[5], p[7]])
            for x in S.get("bat", []):
                B = bat[x[0]]
                names[x[0]], team_of[x[0]] = x[1], S.get("team")
                B["g"] += 1
                for k, i in (("ab", 5), ("r", 6), ("h", 7), ("rbi", 8), ("hr", 9), ("bb", 10), ("k", 11)):
                    B[k] += x[i]
        w = "H" if g["hs"] > g["as_"] else "A"
        if g["st"] == 2:  # records are regular-season only (a postseason game shows the final regular-season record)
            rec[g["h"]][0 if w == "H" else 1] += 1
            rec[g["a"]][0 if w == "A" else 1] += 1
    return box, pit, bat, names, team_of, hand, pre


def leaders(pit, bat, names, team_of, team_games):
    """Season leaders with the qualifying minimums stated (3.1 plate appearances and 1 inning per team game; plate appearances are
    counted as AB + BB here, since ESPN's box score has no HBP or sacrifice column)."""
    tg = max(team_games.values() or [162])
    minpa, minout = round(3.1 * tg), 3 * tg
    q = lambda B: B["ab"] + B["bb"] >= minpa
    row = lambda i, v: [i, names.get(i), team_of.get(i), v]
    bl = {
        "avg": sorted([row(i, round(B["h"] / B["ab"], 3)) for i, B in bat.items() if q(B) and B["ab"]], key=lambda x: -x[3])[:15],
        "hr": sorted([row(i, B["hr"]) for i, B in bat.items()], key=lambda x: -x[3])[:15],
        "rbi": sorted([row(i, B["rbi"]) for i, B in bat.items()], key=lambda x: -x[3])[:15],
        "h": sorted([row(i, B["h"]) for i, B in bat.items()], key=lambda x: -x[3])[:15],
        "r": sorted([row(i, B["r"]) for i, B in bat.items()], key=lambda x: -x[3])[:15],
        "bb": sorted([row(i, B["bb"]) for i, B in bat.items()], key=lambda x: -x[3])[:15]}
    qp = lambda P: P["outs"] >= minout
    pl = {
        "era": sorted([row(i, round(P["er"] * 27 / P["outs"], 2)) for i, P in pit.items() if qp(P)], key=lambda x: x[3])[:15],
        "k": sorted([row(i, P["k"]) for i, P in pit.items()], key=lambda x: -x[3])[:15],
        "whip": sorted([row(i, round((P["h"] + P["bb"]) * 3 / P["outs"], 2)) for i, P in pit.items() if qp(P)], key=lambda x: x[3])[:15],
        "w": sorted([row(i, P["w"]) for i, P in pit.items()], key=lambda x: -x[3])[:15],
        "sv": sorted([row(i, P["sv"]) for i, P in pit.items()], key=lambda x: -x[3])[:15],
        "ip": sorted([row(i, f"{P['outs'] // 3}.{P['outs'] % 3}") for i, P in pit.items()], key=lambda x: -float(x[3]))[:15]}
    return dict(bat=bl, pit=pl, minpa=minpa, minip=minout // 3, tg=tg)


# ---------------------------------------------------------------- standings
def standings(year):
    d = get(f"https://site.api.espn.com/apis/v2/sports/baseball/mlb/standings?season={year}&level=3") or {}
    out = []
    for lg in d.get("children", []):
        for dv in lg.get("children", []):
            rows = []
            for e in dv["standings"]["entries"]:
                s = {x["name"]: x.get("displayValue") for x in e["stats"]}
                v = {x["name"]: x.get("value") for x in e["stats"]}
                rows.append(dict(t=e["team"]["abbreviation"], w=int(v.get("wins") or 0), l=int(v.get("losses") or 0), pct=s.get("winPercent"),
                                 gb=s.get("divisionGamesBehind") or s.get("gamesBehind"), l10=s.get("Last Ten Games"), strk=s.get("streak"),
                                 diff=s.get("pointDifferential"), home=s.get("Home"), road=s.get("Road"), seed=int(v.get("playoffSeed") or 0),
                                 clin=s.get("clincher") or "", rs=int(v.get("pointsFor") or 0), ra=int(v.get("pointsAgainst") or 0)))
            rows.sort(key=lambda r: (-(r["w"] / max(1, r["w"] + r["l"])), -r["w"]))
            out.append(dict(n=dv["name"].replace("American League", "AL").replace("National League", "NL"), lg=lg.get("abbreviation"), rows=rows))
    return out


# ---------------------------------------------------------------- track record: the market's chances as shown, and the simulation
def record(games):
    P = [g for g in games if g.get("ph")]
    fav = [g for g in P if g["ph"] != 0.5]
    fw = sum((g["ph"] > 0.5) == (g["hs"] > g["as_"]) for g in fav)
    O = [g for g in P if g.get("ou") and g.get("po") is not None and g["hs"] + g["as_"] != g["ou"]]
    bands = []
    for lo in range(50, 80, 5):
        b = [g for g in fav if lo / 100 <= max(g["ph"], 1 - g["ph"]) < (lo + 5) / 100]
        if b:
            bands.append(dict(b=f"{lo}-{lo + 5}%", n=len(b), exp=round(sum(max(g["ph"], 1 - g["ph"]) for g in b) / len(b), 4),
                              act=round(sum((g["ph"] > 0.5) == (g["hs"] > g["as_"]) for g in b) / len(b), 4)))
    by = {}
    for y in sorted({g["yr"] for g in P}):
        Y = [g for g in fav if g["yr"] == y]
        by[y] = dict(n=len(Y), fw=sum((g["ph"] > 0.5) == (g["hs"] > g["as_"]) for g in Y),
                     exp=round(sum(max(g["ph"], 1 - g["ph"]) for g in Y) / max(1, len(Y)), 4))
    home = sum(g["hs"] > g["as_"] for g in games) / len(games)
    xin = sum((g.get("inn") or 9) > 9 for g in games) / len(games)
    one = sum(abs(g["hs"] - g["as_"]) == 1 for g in games) / len(games)
    f = os.path.join(HERE, "output", "backtest.json")
    bt = json.load(open(f)) if os.path.exists(f) else None
    sim = None
    if bt:
        sim = dict(test=bt["test"], fit=bt["fit"], n=bt["rl"]["n"], dk_ll=r4(bt["rl"]["dk_ll"]), sim_ll=r4(bt["rl"]["sim_ll"]),
                   xp=r4(bt["xinn"]["pred"]), xa=r4(bt["xinn"]["actual"]), f5=[r4(bt["f5"]["pred_h"]), r4(bt["f5"]["act_h"]), r4(bt["f5"]["pred_tie"]), r4(bt["f5"]["act_tie"])],
                   tt=[r4(bt["tt"]["pred_h"]), r4(bt["tt"]["act_h"]), r4(bt["tt"]["pred_a"]), r4(bt["tt"]["act_a"])])
    return dict(n=len(fav), fw=fw, exp=round(sum(max(g["ph"], 1 - g["ph"]) for g in fav) / len(fav), 4), on=len(O),
                ow=sum(g["hs"] + g["as_"] > g["ou"] for g in O), oexp=round(sum(g["po"] for g in O) / len(O), 4), bands=bands, by=by,
                base=dict(home=round(home, 4), xinn=round(xin, 4), one=round(one, 4), n=len(games)), sim=sim)


# ---------------------------------------------------------------- lineups, props, teams, players, player charts
def lineup_stats(W, y, pid, opp_hand):
    B = W.B[y][pid]
    sp = W.split(pid, y, opp_hand)
    return [round(B["h"] / B["ab"], 3) if B["ab"] else None, B["hr"], B["ab"], sp[0], sp[1]]


BAT_I = {"h": 7, "r": 6, "rbi": 8, "bb": 10, "hr": 9}           # batting log columns
PIT_I = {"pk": 10, "pouts": 5, "pha": 6, "per": 8, "pbb": 9}     # pitching log columns


def stat_of(W, pid, k, y):
    """The player's game values for a prop market this season (starts only for pitchers), oldest first; None if ESPN's box lacks it."""
    if k in PIT_I:
        return [r[PIT_I[k]] for r in W.plog[pid] if r[0][:4] == str(y) and r[14]]
    if k == "hrr":
        return [r[7] + r[6] + r[8] for r in W.blog[pid] if r[0][:4] == str(y)]
    if k in BAT_I:
        return [r[BAT_I[k]] for r in W.blog[pid] if r[0][:4] == str(y)]
    return None


def prop_rows(W, rows, y):
    """Props as shown: DraftKings' no-vig over chance (none for one-way ladders) plus how often the player went over that line in his
    last 10 games and this season (past results, not a forecast). No model blend: that needs a props backtest and Josh's OK first."""
    out = []
    for r in rows:
        v = stat_of(W, r["aid"], r["k"], y)
        if not v:
            v = stat_of(W, r["aid"], r["k"], y - 1) if v is not None else None
        hit = None
        if v and r.get("line") is not None:
            ok = (lambda x: x >= r["line"]) if r.get("lad") else (lambda x: x > r["line"])   # ladders read "1+", over/unders "over 0.5"
            hit = [sum(map(ok, v[-10:])), len(v[-10:]), sum(map(ok, v)), len(v)]
        out.append(dict(r, n=W.names.get(r["aid"]), tm=W.team_of.get(r["aid"]), hit=hit))
    return out


def write_people(hub, W, last, tm, inj, data):
    """mlbt/<AB>.json per team, mlbp/<id>.json per player and the lookup index mlbpl.json."""
    import shutil
    ros = LV.rosters(tm) if tm else {}
    stand = {r["t"]: dict(r, div=d["n"], place=i + 1) for d in data["stand"]["divs"] for i, r in enumerate(d["rows"])}
    td = os.path.join(hub, "mlbt")
    os.makedirs(td, exist_ok=True)
    for t in W.T[last]:
        o = W.team(last, t)
        o.update(n=(tm.get(t) or [None, t])[1], st=stand.get(t), roster=ros.get(t, []), inj=inj.get(t, []),
                 prev=W.team(last - 1, t) if t in W.T[last - 1] else None)
        o["prev"] = o["prev"] and {k: o["prev"][k] for k in ("yr", "w", "l", "rs", "ra", "bat", "pit")}
        json.dump(o, open(os.path.join(td, f"{t}.json"), "w"), separators=(",", ":"))
    pd = os.path.join(hub, "mlbp")
    if os.path.isdir(pd):
        shutil.rmtree(pd)
    os.makedirs(pd)
    idx = []
    for pid in W.names:
        p = W.player(pid)
        if not p.get("bat") and not p.get("pit"):
            continue
        json.dump(p, open(os.path.join(pd, f"{pid}.json"), "w"), separators=(",", ":"))
        typ = ("b" if p.get("bat") else "") + ("p" if p.get("pit") else "")
        idx.append([pid, p["n"], p["tm"], p["pos"], typ, p["cur"]])
    idx.sort(key=lambda x: (-x[5], x[1]))
    json.dump(dict(yrs=W.yrs, p=idx, fipc={y: round(W.fip_c(y), 2) for y in W.yrs}), open(os.path.join(hub, "mlbpl.json"), "w"), separators=(",", ":"))
    print(f"MLB teams: {len(W.T[last])}; players: {len(idx)}")
    return {"mlbt": "mlbt", "mlbp": "mlbp", "mlbpl.json": "mlbpl.json"}


MLBK = ["h", "r", "rbi", "hrr", "hr", "bb", "so", "ab", "pk", "pouts", "pha", "per", "pbb", "ppc"]


def write_charts(hub, W, pcache, cur_rows):
    """Player charts (hub_pcharts format): every game of the last two seasons; the line starts at DraftKings' prop for the next game."""
    sys.path.insert(0, os.path.join(HERE, ".."))
    import hub_pcharts
    rows, players = defaultdict(list), {}
    post = {g["id"] for g in W.order if g["st"] == 3}
    for pid, L in W.blog.items():
        for r in L:
            rows[pid].append([r[0], int(r[0][:4]), W.team_of.get(pid), r[2], r[3], r[4], int(r[1] in post), r[7], r[6], r[8], r[7] + r[6] + r[8], r[9], r[10], r[11], r[5],
                              None, None, None, None, None, None])
    for pid, L in W.plog.items():
        bd = {x[0]: x for x in rows.get(pid, [])}
        for r in L:
            if r[0] in bd and bd[r[0]][15] is None:   # two-way player: same date row gets the pitching columns
                bd[r[0]][15:] = [r[10], r[5], r[6], r[8], r[9], r[12]]
            else:
                rows[pid].append([r[0], int(r[0][:4]), W.team_of.get(pid), r[2], r[3], r[4], int(r[1] in post)] + [None] * 8 + [r[10], r[5], r[6], r[8], r[9], r[12]])
    for pid in rows:
        p = W.pos[pid].most_common(1)
        players[pid] = [W.names.get(pid), W.team_of.get(pid), p[0][0] if p else ""]
    lines = {}
    for g in cur_rows:
        for pr in pcache.get(g["id"], []):
            if pr["k"] in MLBK and pr.get("line") is not None and not pr.get("lad"):
                lines.setdefault(pr["aid"], {}).setdefault(pr["k"], pr["line"])
    return hub_pcharts.write(hub, "mlb", W.yrs, MLBK, players, dict(rows), lines)


# ---------------------------------------------------------------- per-game files
def h2h(g, hist):
    ms = [x for x in hist if {x["h"], x["a"]} == {g["h"], g["a"]} and x["t"] < g["t"]]
    return [[x["d"], x["h"], x["a"], x["hs"], x["as_"], x.get("ph")] for x in ms[-12:]][::-1]


def build(hub):
    os.chdir(HERE)
    games = load("games.json", [])          # 2021 onward, final, with closing prices (fetch_history.py)
    now = datetime.now(timezone.utc)
    last = max(g["yr"] for g in games)
    cur = last + 1 if now.month >= 11 or (now.month < 3 and now.year > last) else now.year
    rows, season = schedule(cur)
    if rows:
        pregame_prices(rows)
    done_ids = {g["id"] for g in games}
    # finished games of the current season come from games.json once fetch_history has them; the schedule fills in the rest
    past = [dict(g, s="post", det="Final" + (f"/{g['inn']}" if (g.get("inn") or 9) != 9 else "")) for g in games if g["yr"] == last]
    cur_rows = [r for r in rows if r["id"] not in done_ids]
    G = past + cur_rows if cur != last else [g for g in past] + cur_rows
    sm = sims([g for g in G])
    boxes = {y: load(os.path.join("box", f"{y}.json"), {}) for y in (last - 1, last)}
    ids = {p[0] for B in boxes.values() for b in B.values() for s in ("H", "A") for p in (b.get(s) or {}).get("pit", []) + (b.get(s) or {}).get("bat", [])}
    ids |= {g[k][0] for g in cur_rows for k in ("hp", "ap") if g.get(k)}
    W = Walk(games, boxes, LV.hands(sorted(ids)))
    box, pre = W.box, W.pre
    tgames = defaultdict(int)
    for g in games:
        if g["yr"] == last and g["st"] == 2:
            tgames[g["h"]] += 1
            tgames[g["a"]] += 1
    # slim rows for the rail and wheel
    out_g = []
    for g in G:
        r = dict(id=g["id"], d=g["d"], t=g["t"], h=g["h"], a=g["a"], s=g.get("s", "post"), yr=g["yr"], st=g["st"])
        keep = ("hs", "as_", "ph", "ou", "po", "rl", "ml", "inn", "det") if r["s"] == "post" else \
            ("hs", "as_", "ph", "ou", "po", "rl", "ml", "inn", "det", "tbc", "v", "ind", "tv", "hp", "ap")
        for k in keep:
            if g.get(k) not in (None, "", False):
                r["as" if k == "as_" else k] = g[k]
        if r["s"] == "post" and r.get("det") == "Final":
            del r["det"]
        if r["s"] == "pre":
            r.pop("det", None)
        if r["st"] == 2:
            del r["st"]
        if g["id"] in sm:
            r["sim"] = {"x": sm[g["id"]]["x"], "rl": sm[g["id"]]["rl"]}
        out_g.append(r)
    days = defaultdict(lambda: [0, 0])
    for r in out_g:
        days[r["d"]][0] += 1
    for d in days:
        pairs = defaultdict(int)
        for r in out_g:
            if r["d"] == d:
                pairs[(r["h"], r["a"])] += 1
        days[d][1] = int(any(v > 1 for v in pairs.values()))
    reg = [r for r in rows if r["st"] == 2]
    nxt = next((r for r in rows if r["s"] == "pre"), None)
    off = not nxt or datetime.fromisoformat(nxt["t"].replace("Z", "+00:00")) - now > timedelta(days=7)
    f = os.path.join(HERE, "status.json")
    stat = json.load(open(f)) if os.path.exists(f) else {}
    data = dict(cur=cur, last=last, built=datetime.now(ET).strftime("%a %b %-d, %-I:%M %p"), off=off, note=stat.get("note"),
                dates=dict(open=reg[0]["t"] if reg else None, end=reg[-1]["d"] if reg else None,
                           post=[r["d"] for r in rows if r["st"] == 3][:1] + [r["d"] for r in rows if r["st"] == 3][-1:],
                           spring=season.get("spring")),
                next=nxt and dict(id=nxt["id"], t=nxt["t"], h=nxt["h"], a=nxt["a"]),
                div=DIVS, days=sorted([[d, n, dh] for d, (n, dh) in days.items()]), g=out_g,
                stand=dict(yr=last if off else cur, divs=standings(last if off else cur)),
                lead=leaders(W.P[last], W.B[last], W.names, W.team_of, tgames), rec=record(games), credit="Retrosheet")
    tm = LV.teams() or {}
    data["nm"] = {k: v[1] for k, v in tm.items()}
    # ---------- before-game extras for games in the next two days: posted lineups, props, injuries
    inj = LV.injuries(tm) if tm else {}
    near = [g for g in cur_rows if g.get("s") in ("pre", "in") and datetime.fromisoformat(g["t"].replace("Z", "+00:00")) - now < timedelta(days=2)]
    pcache = load("props.json", {})
    with ThreadPoolExecutor(6) as ex:
        lus = dict(zip([g["id"] for g in near], ex.map(LV.lineup, [g["id"] for g in near])))
        for g, pr in zip(near, ex.map(LV.props, [g["id"] for g in near])):
            if pr:
                pcache[g["id"]] = pr
    save("props.json", pcache)
    os.makedirs(os.path.join(hub, "mlbg"), exist_ok=True)
    n = 0
    for g in G:
        b = box.get(g["id"])
        p = pre.get(g["id"], {})
        o = dict(id=g["id"], h2h=h2h(g, games), sim=sm.get(g["id"]))
        if b:
            o["box"] = {s: dict(bat=b[s]["bat"], pit=b[s]["pit"], h=b[s]["h"], e=b[s]["e"]) for s in ("H", "A") if s in b}
            o.update(ump=b.get("ump"), att=b.get("att"), dur=b.get("dur"), hand={k: v for k, v in b.get("hand", {}).items()})
        if g.get("hl"):
            o["ls"] = [g["hl"], g["al"]]
        if p:
            o.update(sp=p["sp"], rec=p["rec"], sbs=p["sbs"])
            if b:
                o["lu"] = p["lu"]
        elif g.get("s") != "post":   # scheduled: probables' and teams' lines so far (last season's in the off-season)
            hh, ah = [(W.hand.get((g.get(k) or [None])[0]) or ["", ""])[1] for k in ("hp", "ap")]
            sp = {s: W.sp_line(next((y for y in (last, last - 1) if W.P[y][g[k][0]]["g"]), last), g[k][0], g[k][1]) for s, k in (("H", "hp"), ("A", "ap")) if g.get(k)}
            o.update(sp=sp, sbs={"H": W.team_snap(last, g["h"], ah), "A": W.team_snap(last, g["a"], hh)}, rec={"H": [W.T[last][g["h"]]["w"], W.T[last][g["h"]]["l"]],
                     "A": [W.T[last][g["a"]]["w"], W.T[last][g["a"]]["l"]]} if cur == last else None, pre_yr=last)
            if lus.get(g["id"]):
                o["lu"] = {s: [[x[0], x[1], x[2], x[3], x[4] or (W.hand.get(x[0]) or [""])[0], *lineup_stats(W, last, x[0], ah if s == "H" else hh)] for x in lus[g["id"]][s]]
                           for s in ("H", "A")}
            if g["id"] in pcache:
                o["props"] = prop_rows(W, pcache[g["id"]], last)
            if g in near:
                o["inj"] = {s: inj.get(g["h"] if s == "H" else g["a"], []) for s in ("H", "A")}
        json.dump(o, open(os.path.join(hub, "mlbg", f"{g['id']}.json"), "w"), separators=(",", ":"))
        n += 1
    json.dump(data, open(os.path.join(hub, "mlb.json"), "w"), separators=(",", ":"))
    files = {"mlb.json": "mlb.json"}
    files.update(write_people(hub, W, last, tm, inj, data))
    files.update(write_charts(hub, W, pcache, cur_rows))
    print(f"MLB: {len(out_g)} games ({sum(r['s'] == 'post' for r in out_g)} final), {n} game files, season {cur} {'off-season' if off else 'in season'}")
    return files


if __name__ == "__main__":
    print(build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "output", "hub")))
