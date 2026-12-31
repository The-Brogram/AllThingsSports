"""Every MLB game 2021 onward with its line score, probable starters and closing prices -> data/games.json.

  python fetch_history.py              # fill in what is missing (seasons 2021 to the current one)
  python fetch_history.py --seed DIR   # first fill: reuse the research study's odds download (odds_2021_2026.json) from DIR

One row per final regular-season or postseason game (spring training and the All-Star game left out):
  id, d (local date), t (UTC start), st (2 regular, 3 post), yr, h/a (ESPN abbreviations), hs/as, hl/al (runs by inning),
  inn (innings played), hp/ap (probable starter ESPN ids), v (venue), in (indoor), ml (home, away closing American prices),
  ph (home no-vig win chance), ou (total), po (no-vig over chance), rl (home run-line point, home price, away price), bk (book)
Finished games never change, so a game is fetched once; months of the current season are re-read each run.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from mlb_data import BOOKS, CORE, SITE, get, load, novig, save


def month_games(ym):
    d = get(f"{SITE}/scoreboard?dates={ym}&limit=1000") or {}
    out = []
    for e in d.get("events", []):
        c = e["competitions"][0]
        if e["season"]["type"] not in (2, 3) or c["status"]["type"]["name"] != "STATUS_FINAL":
            continue
        H = next(x for x in c["competitors"] if x["homeAway"] == "home")
        A = next(x for x in c["competitors"] if x["homeAway"] == "away")
        if H["team"]["abbreviation"] in ("AL", "NL"):
            continue
        pr = lambda x: ((x.get("probables") or [{}])[0].get("athlete") or {}).get("id")
        ls = lambda x: [int(l.get("value") or 0) for l in x.get("linescores", [])]
        out.append(dict(id=e["id"], t=e["date"], st=e["season"]["type"], yr=e["season"]["year"], h=H["team"]["abbreviation"],
                        a=A["team"]["abbreviation"], hs=int(H.get("score") or 0), as_=int(A.get("score") or 0), hl=ls(H), al=ls(A),
                        inn=c["status"].get("period"), hp=pr(H), ap=pr(A), v=(c.get("venue") or {}).get("fullName"),
                        vid=(c.get("venue") or {}).get("id"), ind=bool((c.get("venue") or {}).get("indoor")), neu=bool(c.get("neutralSite"))))
    return out


def odds_rows(eid):
    o = get(f"{CORE}/events/{eid}/competitions/{eid}/odds")
    if o is None:
        return None
    rows = []
    for i in o.get("items", []):
        a, h = i.get("awayTeamOdds") or {}, i.get("homeTeamOdds") or {}
        cur = lambda t, k: ((t.get("current") or {}).get(k) or {}).get("american")
        rows.append(dict(pid=i["provider"]["id"], pname=i["provider"]["name"], aml=a.get("moneyLine"), hml=h.get("moneyLine"), ou=i.get("overUnder"),
                         oo=i.get("overOdds"), uo=i.get("underOdds"), h_rl_px=cur(h, "spread"), a_rl_px=cur(a, "spread")))
    return rows


def pick(g, rows):
    """The closing price from the season's book order. Run line: ESPN's ±1.5 signs are on the wrong team in 2021-23 (research.md,
    data traps), and a favourite is sometimes listed at +1.5, so the side comes from the prices: the team at -1.5 has a lower chance
    of covering than of winning."""
    by = {r["pid"]: r for r in rows or []}
    for pid in BOOKS.get(g["yr"], ["100"]):
        r = by.get(pid)
        if not r:
            continue
        ph = novig(r["hml"], r["aml"])
        if ph is None:
            continue
        g.update(ml=[r["hml"], r["aml"]], ph=round(ph, 4), bk=r["pname"])
        if r.get("ou"):
            po = novig(r.get("oo"), r.get("uo"))
            g.update(ou=r["ou"], po=round(po, 4) if po is not None else None)
        prl = novig(r.get("h_rl_px"), r.get("a_rl_px"))
        if prl is not None and abs(prl - ph) > 0.02:
            # the side at -1.5 must be less likely to cover than to win; that fixes the side whatever ESPN's ±1.5 signs say
            g["rl"] = [-1.5 if prl < ph else 1.5, r["h_rl_px"], r["a_rl_px"]]
        return g
    return g


def main():
    seed = sys.argv[sys.argv.index("--seed") + 1] if "--seed" in sys.argv else None
    now = datetime.now(timezone.utc)
    have = {g["id"]: g for g in load("games.json", [])}
    months = [f"{y}{m:02d}" for y in range(2021, now.year + 1) for m in range(3, 12) if (y, m) <= (now.year, now.month)]
    todo = [m for m in months if int(m[:4]) >= now.year or not any(g["t"][:7].replace("-", "") == m for g in have.values())]
    with ThreadPoolExecutor(8) as ex:
        found = [g for gs in ex.map(month_games, todo) for g in gs]
    new = [g for g in found if g["id"] not in have or "ph" not in have[g["id"]]]
    print(f"months read: {len(todo)}, finals found: {len(found)}, new or unpriced: {len(new)}")
    seeded = json.load(open(os.path.join(seed, "odds_2021_2026.json"))) if seed else {}
    need = [g for g in new if g["id"] not in seeded]
    with ThreadPoolExecutor(16) as ex:
        fetched = dict(zip([g["id"] for g in need], ex.map(odds_rows, [g["id"] for g in need])))
    for g in new:
        rows = seeded.get(g["id"]) if g["id"] in seeded else fetched.get(g["id"])
        # local date: ESPN gives UTC; late West Coast games cross midnight UTC, so use the US Eastern date
        t = datetime.fromisoformat(g["t"].replace("Z", "+00:00"))
        g["d"] = t.astimezone(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")
        have[g["id"]] = pick(g, rows)
    G = sorted(have.values(), key=lambda g: (g["t"], g["id"]))
    save("games.json", G)
    by = {}
    for g in G:
        s = by.setdefault(g["yr"], [0, 0])
        s[0] += 1
        s[1] += "ph" in g
    print("games.json:", len(G), "games;", " ".join(f"{y}: {n} ({p} priced)" for y, (n, p) in sorted(by.items())))


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
