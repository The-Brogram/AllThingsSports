"""Starting lineups for the hub's Soccer match pages (Lineups tab): Champions League, Premier League and La Liga.

Run: python3 cloud_lineups.py <site folder> [--event ID ...] [--force]

GitHub runs this every 5 minutes on match days (lineups.yml). A match is checked once it is within 55 minutes of kickoff and
again on each run until ESPN posts both starting XIs (clubs announce them about an hour before kickoff), then once more after
it ends so the substitutes and minutes are final. It writes ucll/<ESPN event id>.json in the site folder:
- each side's formation, starting XI (with ESPN's position label and formation slot) and bench
- changes from that club's previous match (who came in, who dropped out)
- for every starter: age, nationality, height, last 5 matches in all competitions, this season by competition, and every
  game against today's opponent since 2024-25 (Champions League, plus the domestic league when both clubs play in it;
  for a league match, that league)
Fixtures come from ucl.json, epl.json and lal.json in the site folder (Premier League and La Liga since Dec 31, 2026).

Source: ESPN's public JSON (the same feeds hub_ucl.py uses). FotMob was the first choice, but its data feed refuses outside
requests (checked Dec 8, 2026). Standard library and curl only, like cloud_scores.py.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

SITE = "https://site.api.espn.com/apis/site/v2/sports/soccer"
WEB = "https://site.web.api.espn.com/apis/common/v3/sports/soccer/athletes"
LEAD = timedelta(minutes=55)  # first look this long before kickoff
VS_SEASONS = (2026, 2025, 2024)  # 2026 = the 2026-27 season
COMPS = (("ucl.json", "uefa.champions"), ("epl.json", "eng.1"), ("lal.json", "esp.1"))


def get(url):
    for _ in range(2):
        r = subprocess.run(["curl", "-sf", "--max-time", "25", "-A", "Mozilla/5.0 lineups-refresh", url], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout:
            try:
                return json.loads(r.stdout)
            except ValueError:
                pass
    return None


def num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return None


def when(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def xi(roster):
    """Starters and bench from one side of an ESPN summary."""
    st, bn = [], []
    for p in roster.get("roster", []):
        a = p.get("athlete", {})
        stats = {s["name"]: s.get("value") for s in p.get("stats", [])}
        row = {"id": a.get("id"), "n": a.get("displayName"), "sn": a.get("shortName") or a.get("displayName"), "no": p.get("jersey"),
               "pos": (p.get("position") or {}).get("abbreviation"), "fp": p.get("formationPlace"),
               "on": bool(p.get("subbedIn")), "off": bool(p.get("subbedOut")),
               "g": num(stats.get("totalGoals")) or 0, "a": num(stats.get("goalAssists")) or 0,
               "yc": num(stats.get("yellowCards")) or 0, "rc": num(stats.get("redCards")) or 0}
        (st if p.get("starter") else bn).append(row)
    return st, bn


def summary(eid, league="uefa.champions"):
    return get(f"{SITE}/{league}/summary?event={eid}")


def gl_rows(j, oid=None):
    """Matches from an ESPN gamelog, optionally only those against team oid."""
    if not j:
        return []
    names, ev, out = j.get("names", []), j.get("events", {}), []
    for s in j.get("seasonTypes", []):
        for c in s.get("categories", []):
            for e in c.get("events", []):
                d = ev.get(e.get("eventId"))
                if not d or (oid and (d.get("opponent") or {}).get("id") != oid):
                    continue
                v = dict(zip(names, e.get("stats", [])))
                out.append({"eid": d["id"], "d": d.get("gameDate", "")[:10], "opp": (d.get("opponent") or {}).get("displayName"),
                            "ha": "vs" if d.get("atVs") == "vs" else "at", "sc": d.get("score"), "r": d.get("gameResult"),
                            "comp": d.get("leagueShortName") or d.get("leagueName"), "g": num(v.get("totalGoals")), "a": num(v.get("goalAssists")),
                            "sv": num(v.get("saves")), "ga": num(v.get("goalsConceded")), "cs": num(v.get("cleanSheet")),
                            "yc": num(v.get("yellowCards")), "rc": num(v.get("redCards"))})
    return out


def domestic(ov, tid):
    """The top-flight league slug a player's club plays in, from the overview's season splits (eng.1, esp.1, ...)."""
    for s in ((ov or {}).get("statistics") or {}).get("splits", []):
        if s.get("teamId") == tid and re.fullmatch(r"[a-z]{3}\.1", s.get("leagueSlug") or ""):
            return s["leagueSlug"]
    return None


def player(p, tid, oid, season_label):
    """Pop-up data for one starter."""
    pid = p["id"]
    ath = (get(f"{WEB}/{pid}") or {}).get("athlete") or {}
    ov = get(f"{WEB}/{pid}/overview") or {}
    out = {**p, "age": ath.get("age"), "nat": ath.get("citizenship"),
           "ht": ath.get("displayHeight"), "role": ((ath.get("position") or {}).get("displayName")), "form": [], "season": [], "vs": []}
    g = ov.get("gameLog") or {}
    ev = g.get("events") or {}
    for st in g.get("statistics", [])[:1]:
        names = st.get("names", [])
        for e in st.get("events", []):
            d = ev.get(e.get("eventId"))
            if not d:
                continue
            v = dict(zip(names, e.get("stats", [])))
            out["form"].append({"eid": d["id"], "d": d.get("gameDate", "")[:10], "opp": (d.get("opponent") or {}).get("displayName"),
                                "ha": "vs" if d.get("atVs") == "vs" else "at", "sc": d.get("score"), "r": d.get("gameResult"),
                                "comp": d.get("leagueShortName") or d.get("leagueName"), "app": v.get("appearances"),
                                "g": num(v.get("totalGoals")), "a": num(v.get("goalAssists")), "sv": num(v.get("saves")),
                                "ga": num(v.get("goalsConceded")), "cs": num(v.get("cleanSheet")), "yc": num(v.get("yellowCards")), "rc": num(v.get("redCards"))})
    out["form"].sort(key=lambda r: r["d"], reverse=True)
    S = ov.get("statistics") or {}
    for s in S.get("splits", []):
        if not (s.get("displayName") or "").startswith(season_label):
            continue
        v = dict(zip(S.get("names", []), s.get("stats", [])))
        if not any(num(v.get(n)) for n in ("starts", "totalGoals", "goalAssists", "totalShots", "saves")):
            continue
        out["season"].append({"comp": re.sub(r"^\d{4}(-\d{2})? ", "", s["displayName"]), "nat": s.get("teamId") != tid,
                              **{k: num(v.get(n)) for k, n in (("st", "starts"), ("g", "totalGoals"), ("a", "goalAssists"), ("sh", "totalShots"),
                                                               ("sot", "shotsOnTarget"), ("yc", "yellowCards"), ("rc", "redCards"),
                                                               ("cs", "cleanSheet"), ("sv", "saves"), ("ga", "goalsConceded"))}})
    out["_dom"] = domestic(ov, tid)
    return out


def vs_games(pid, oid, leagues):
    seen, rows = set(), []
    for lg in leagues:
        for yr in VS_SEASONS:
            for r in gl_rows(get(f"{WEB}/{pid}/gamelog?season={yr}&league={lg}"), oid):
                if r["eid"] not in seen:
                    seen.add(r["eid"])
                    rows.append(r)
    return sorted(rows, key=lambda r: r["d"], reverse=True)


def previous(side, ko):
    """The club's previous match (any competition), read from its starters' recent-form lists, and that match's starting XI."""
    best = None
    for p in side["xi"]:
        for r in p.get("form", []):
            if r["d"] < ko[:10] and (not best or r["d"] > best["d"]):
                best = r
    if not best:
        return None
    j = get(f"{SITE}/all/summary?event={best['eid']}")
    for ro in (j or {}).get("rosters", []):
        if ro.get("team", {}).get("id") == side["tid"]:
            st, _ = xi(ro)
            if len(st) == 11:
                return {"opp": best["opp"], "ha": best["ha"], "d": best["d"], "comp": best["comp"], "sc": best["sc"], "r": best["r"],
                        "xi": [{"id": p["id"], "n": p["n"]} for p in st]}
    return None


def bench_roles(sides, league="uefa.champions"):
    """Goalkeeper / Defender / Midfielder / Forward for every bench player: ESPN lists them only as "SUB" in the match feed."""
    for s in sides.values():
        sq = (get(f"{SITE}/{league}/teams/{s['tid']}/roster") or {}).get("athletes") or []
        role = {a.get("id"): (a.get("position") or {}).get("displayName") for a in sq}
        for p in s["bench"]:
            p["role"] = role.get(p["id"]) or ((get(f"{WEB}/{p['id']}") or {}).get("athlete") or {}).get("position", {}).get("displayName")


def kit(ro):
    """The kit a side wears in this match (ESPN's uniform: home, away or third), falling back to the club colours."""
    u, t = ro.get("uniform") or {}, ro.get("team") or {}
    home = ro.get("homeAway") == "home"
    c = u.get("color") or (t.get("color") if home else t.get("alternateColor")) or ("ffffff" if not home else "333333")
    return {"type": u.get("type") or ("home" if home else "away"), "c": c.lower(), "c2": (u.get("alternateColor") or "").lower() or None}


def build(eid, ko, prev_file=None, league="uefa.champions"):
    j = summary(eid, league)
    R = (j or {}).get("rosters") or []
    if len(R) != 2:
        return None
    sides = {}
    for ro in R:
        st, bn = xi(ro)
        if len(st) != 11:
            return None
        t = ro.get("team", {})
        sides["H" if ro.get("homeAway") == "home" else "A"] = {"tid": t.get("id"), "team": t.get("displayName"), "ab": t.get("abbreviation"),
                                                                "col": t.get("color"), "alt": t.get("alternateColor"),
                                                                "form": ro.get("formation"), "xi": st, "bench": bn, "kit": kit(ro)}
    if set(sides) != {"H", "A"}:
        return None
    bench_roles(sides, league)
    state = ((j.get("header") or {}).get("competitions") or [{}])[0].get("status", {}).get("type", {}).get("state", "pre")
    k = when(ko)
    season_label = f"{k.year if k.month >= 7 else k.year - 1}-{str((k.year if k.month >= 7 else k.year - 1) + 1)[2:]}"
    old = {}  # player pop-ups already fetched on an earlier run of this match: reuse them
    if prev_file:
        for s in prev_file.get("sides", {}).values():
            for p in s.get("xi", []):
                if p.get("form") is not None:
                    old[p["id"]] = p
    jobs = []
    with ThreadPoolExecutor(10) as ex:
        for k2, s in sides.items():
            o = sides["A" if k2 == "H" else "H"]
            for i, p in enumerate(s["xi"]):
                if p["id"] in old:
                    keep = {x: old[p["id"]][x] for x in ("age", "nat", "ht", "role", "form", "season", "vs", "_dom") if x in old[p["id"]]}
                    s["xi"][i] = {**p, **keep}
                else:
                    jobs.append((s, i, ex.submit(player, p, s["tid"], o["tid"], season_label)))
        for s, i, f in jobs:
            s["xi"][i] = f.result()
    # leagues to search for past meetings: the Champions League, plus the domestic league if both clubs play in the same one
    dom = {k2: next((p.get("_dom") for p in s["xi"] if p.get("_dom")), None) for k2, s in sides.items()}
    if league == "uefa.champions":
        leagues = ["uefa.champions"] + ([dom["H"]] if dom["H"] and dom["H"] == dom["A"] else [])
    else:  # a league match: meetings in that league
        leagues = [league]
    with ThreadPoolExecutor(10) as ex:
        fut = []
        for k2, s in sides.items():
            oid = sides["A" if k2 == "H" else "H"]["tid"]
            for p in s["xi"]:
                if "vs" not in p or p["id"] not in old:
                    fut.append((p, ex.submit(vs_games, p["id"], oid, leagues)))
        for p, f in fut:
            p["vs"] = f.result()
    for s in sides.values():
        for p in s["xi"]:
            p.pop("_dom", None)
            p["form"] = [r for r in p.get("form", []) if r["eid"] != eid][:5]  # this match itself shows up in reruns after kickoff
            p["vs"] = [r for r in p.get("vs", []) if r["eid"] != eid]
        s["prev"] = (prev_file or {}).get("sides", {}).get("H" if s is sides["H"] else "A", {}).get("prev") or previous(s, ko)
    return {"id": eid, "ko": ko, "state": state, "got": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "leagues": leagues, "sides": sides}


def main():
    site = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "."
    force = "--force" in sys.argv
    want = [a for a in sys.argv[2:] if a.isdigit()]
    out = os.path.join(site, "ucll")
    os.makedirs(out, exist_ok=True)
    fx = []
    for name, league in COMPS:
        try:
            fx += [dict(f, lg=league) for f in json.load(open(os.path.join(site, name)))["fx"]]
        except (OSError, ValueError, KeyError):
            pass
    now = datetime.now(timezone.utc)
    todo = []
    for f in fx:
        path = os.path.join(out, f"{f['id']}.json")
        have = json.load(open(path)) if os.path.exists(path) else None
        if want:
            if f["id"] in want:
                todo.append((f, have if not force else None))
            continue
        k = when(f["date"])
        if not (k - LEAD <= now <= k + timedelta(hours=4)):
            continue
        if have and (have.get("state") == "post" or (have.get("state") == "pre" and now < k)):
            continue  # posted before kickoff: nothing changes until the match is under way; finished: done
        todo.append((f, have))
    if not todo:
        print("lineups: nothing due")
        return
    for f, have in todo:
        r = build(f["id"], f["date"], have, f["lg"])
        if not r:
            print(f"lineups: {f['h']['name']} v {f['a']['name']}: not posted yet")
            continue
        json.dump(r, open(os.path.join(out, f"{f['id']}.json"), "w"), separators=(",", ":"), ensure_ascii=False)
        print(f"lineups: {f['h']['name']} v {f['a']['name']}: {r['sides']['H']['form']} / {r['sides']['A']['form']} ({r['state']})")


if __name__ == "__main__":
    main()
