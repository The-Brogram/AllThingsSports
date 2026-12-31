"""Box scores for every final MLB game of a season -> data/box/<year>.json (one compact record per game, keyed by ESPN id).

  python fetch_box.py            # the current season (or the last one in the off-season)
  python fetch_box.py 2026 2025  # these seasons

Per game: for each side (H, A) batting lines [id, name, pos, order, sub, AB, R, H, RBI, HR, BB, K, pitches] and pitching lines
[id, name, IP (outs), H, R, ER, BB, K, HR, pitches, decision, starter]; team H and E; home-plate umpire; attendance; duration;
bats/throws for everyone who played. A finished game is fetched once.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from mlb_data import DATA, SITE, get, load, save


def outs(ip):
    try:
        w, _, f = str(ip).partition(".")
        return int(w) * 3 + int(f or 0)
    except ValueError:
        return 0


def num(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def one(eid):
    d = get(f"{SITE}/summary?event={eid}")
    if not d or "boxscore" not in d:
        return eid, None
    hand = {}
    for r in d.get("rosters", []):
        for e in r.get("roster", []):
            a = e.get("athlete") or {}
            hand[a.get("id")] = [(a.get("bats") or {}).get("abbreviation", ""), (a.get("throws") or {}).get("abbreviation", "")]
    comp = {c["homeAway"]: c for c in d.get("header", {}).get("competitions", [{}])[0].get("competitors", [])}
    out = {}
    for p in d["boxscore"].get("players", []):
        side = "H" if comp.get("home", {}).get("team", {}).get("id") == p["team"]["id"] else "A"
        bat, pit = [], []
        for s in p.get("statistics", []):
            lab = s.get("labels") or []
            ix = {k: i for i, k in enumerate(lab)}
            for a in s.get("athletes", []):
                st, at = a.get("stats") or [], a.get("athlete") or {}
                g = lambda k: st[ix[k]] if k in ix and ix[k] < len(st) else None
                if s.get("type") == "batting":
                    bat.append([at.get("id"), at.get("displayName"), (a.get("position") or {}).get("abbreviation"), a.get("batOrder"),
                                int(not a.get("starter")), num(g("AB")), num(g("R")), num(g("H")), num(g("RBI")), num(g("HR")), num(g("BB")),
                                num(g("K")), num(g("#P"))])
                elif s.get("type") == "pitching":
                    dec = next((n["text"].split(",")[0] for n in a.get("notes", []) if n.get("type") == "pitchingDecision"), "")
                    pit.append([at.get("id"), at.get("displayName"), outs(g("IP")), num(g("H")), num(g("R")), num(g("ER")), num(g("BB")),
                                num(g("K")), num(g("HR")), num(g("PC")), dec, int(bool(a.get("starter")))])
        c = comp.get("home" if side == "H" else "away", {})
        out[side] = dict(team=p["team"]["abbreviation"], bat=bat, pit=pit, h=sum(b[7] for b in bat), e=num(c.get("errors")))
    gi = d.get("gameInfo") or {}
    ump = next((o["displayName"] for o in gi.get("officials", []) if "Home Plate" in (o.get("position") or {}).get("name", "")), None)
    ids = {b[0] for s in out.values() for b in s["bat"] + s["pit"]}
    out.update(ump=ump, att=gi.get("attendance"), dur=gi.get("gameDuration"), hand={k: v for k, v in hand.items() if k in ids})
    return eid, out


def main(years):
    games = load("games.json", [])
    for yr in years:
        f = os.path.join("box", f"{yr}.json")
        have = load(f, {})
        todo = [g["id"] for g in games if g["yr"] == yr and g["id"] not in have]
        with ThreadPoolExecutor(12) as ex:
            for n, (eid, box) in enumerate(ex.map(one, todo)):
                if box:
                    have[eid] = box
                if n and n % 300 == 0:
                    save(f, have)
                    print(yr, n, "of", len(todo), flush=True)
        save(f, have)
        print(f"box/{yr}.json: {len(have)} games ({len(todo)} fetched this run)")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    ys = [int(x) for x in sys.argv[1:]] or [max(g["yr"] for g in load("games.json", [{"yr": 2026}]))]
    main(ys)
