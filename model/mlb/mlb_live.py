"""ESPN reads for the MLB pages that change before a game: player props, posted lineups, rosters, injuries, team names.

Props are DraftKings' (ESPN core feed, provider 100). Over/under pairs come over first in feed order (checked on a 2026 game:
the over is listed before the under for every "Total ..." market); "... Milestones" are one-way ladders with no paired price,
so they get no no-vig chance. Lineups are posted only when ESPN lists a batting order for both teams: no projected lineups.
"""
import re
from concurrent.futures import ThreadPoolExecutor

from mlb_data import CORE, SITE, get, novig

# player prop markets shown on the game page (ESPN market name -> short key); team and game markets are left out
PAIRED = {"Total Hits": "h", "Total Runs Scored": "r", "Total RBIs": "rbi", "Total Hits + Runs + RBIs": "hrr", "Total Bases": "tb",
          "Total Walks (Batter)": "bb", "Total Singles Hit": "1b", "Total Doubles Hit": "2b",
          "Total Strikeouts": "pk", "Total Outs Recorded": "pouts", "Total Hits Allowed": "pha", "Earned Runs Allowed": "per",
          "Total Walks Allowed": "pbb"}
LADDER = {"Home Runs Milestones": "hr", "Hits Milestones": "h", "Total Bases Milestones": "tb", "RBIs Milestones": "rbi",
          "Runs Milestones": "r", "Stolen Bases Milestones": "sb", "Strikeouts Thrown Milestones": "pk", "Hits + Runs + RBIs Milestones": "hrr"}


def props(eid):
    """[{aid, k (market key), mk (market name), line, o (over price), u (under price), p (no-vig over chance or None), lad (1 = one-way)}]."""
    items, page, pages = [], 1, 1
    while page <= pages:
        d = get(f"{CORE}/events/{eid}/competitions/{eid}/odds/100/propBets?limit=1000&page={page}")
        if not d:
            break
        pages = d.get("pageCount", 1)
        items += d.get("items", [])
        page += 1
    out, pend = [], {}
    for it in items:
        mk = (it.get("type") or {}).get("name")
        m = re.search(r"athletes/(\d+)", (it.get("athlete") or {}).get("$ref", ""))
        if not m or (mk not in PAIRED and mk not in LADDER):
            continue
        aid = m.group(1)
        am = ((it.get("odds") or {}).get("american") or {}).get("value")
        line = ((it.get("current") or {}).get("target") or {}).get("value")
        try:
            price = int(str(am).replace("+", ""))
        except (TypeError, ValueError):
            continue
        if mk in LADDER:
            out.append(dict(aid=aid, k=LADDER[mk], mk=mk, line=line, o=price, lad=1))
            continue
        key = (aid, mk, line)
        if key in pend:  # second of the pair is the under
            o = pend.pop(key)
            p = novig(o, price)
            out.append(dict(aid=aid, k=PAIRED[mk], mk=mk, line=line, o=o, u=price, p=None if p is None else round(p, 4)))
        else:
            pend[key] = price
    return out


def lineup(eid):
    """Posted batting orders from the game summary: {H|A: [[id, name, pos, order]]} or None until both teams show nine."""
    d = get(f"{SITE}/summary?event={eid}") or {}
    comp = {c["homeAway"]: c["team"]["id"] for c in (d.get("header", {}).get("competitions") or [{}])[0].get("competitors", [])}
    out = {}
    for r in d.get("rosters", []):
        side = "H" if r.get("team", {}).get("id") == comp.get("home") else "A"
        rows = []
        for e in r.get("roster", []):
            o = e.get("batOrder")
            if o and e.get("starter"):
                a = e.get("athlete") or {}
                rows.append([a.get("id"), a.get("displayName"), (e.get("position") or {}).get("abbreviation"), int(o),
                             (a.get("bats") or {}).get("abbreviation", "")])
        rows.sort(key=lambda x: x[3])
        out[side] = rows
    return out if len(out.get("H", [])) >= 9 and len(out.get("A", [])) >= 9 else None


def teams():
    """{abbr: [espn id, display name]}"""
    d = get(f"{SITE}/teams") or {}
    out = {}
    for t in ((d.get("sports") or [{}])[0].get("leagues") or [{}])[0].get("teams", []):
        t = t["team"]
        out[t["abbreviation"]] = [t["id"], t["displayName"]]
    return out


def rosters(tm):
    """{abbr: [[id, name, jersey, pos, bats, throws, age, group]]} from ESPN's team rosters."""
    def one(ab):
        r = get(f"{SITE}/teams/{tm[ab][0]}/roster") or {}
        rows = []
        for g in r.get("athletes", []):
            for a in g.get("items", []):
                rows.append([a.get("id"), a.get("displayName"), a.get("jersey"), (a.get("position") or {}).get("abbreviation"),
                             (a.get("bats") or {}).get("abbreviation", ""), (a.get("throws") or {}).get("abbreviation", ""), a.get("age"), g.get("position")])
        return ab, rows
    with ThreadPoolExecutor(8) as ex:
        return dict(ex.map(one, tm))


def _aid(a):
    m = re.search(r"/id/(\d+)", " ".join(l.get("href", "") for l in a.get("links", [])))
    return m.group(1) if m else None


def injuries(tm):
    """{abbr: [[name, id, status, date, short comment]]}: ESPN's injury report (its blurbs can be months old; the date says when)."""
    d = get(f"{SITE}/injuries") or {}
    byid = {v[0]: k for k, v in tm.items()}
    out = {}
    for t in d.get("injuries", []):
        ab = byid.get(str(t.get("id")))
        if not ab:
            continue
        out[ab] = [[(i.get("athlete") or {}).get("displayName"), _aid(i.get("athlete") or {}), i.get("status"), (i.get("date") or "")[:10],
                    (i.get("shortComment") or "")[:220]] for i in t.get("injuries", [])]
    return out


def hands(ids):
    """{id: [bats, throws]} from ESPN's athlete records, cached in data/hand.json (handedness doesn't change; misses retry next run)."""
    from mlb_data import load, save
    have = load("hand.json", {})
    todo = [i for i in ids if i and i not in have]
    def one(i):
        a = get(f"{CORE}/athletes/{i}") or {}
        b, t = (a.get("bats") or {}).get("abbreviation", ""), (a.get("throws") or {}).get("abbreviation", "")
        return i, [b, t] if (b or t) else None
    if todo:
        with ThreadPoolExecutor(12) as ex:
            for i, h in ex.map(one, todo):
                if h:
                    have[i] = h
        save("hand.json", have)
    return have
