# Pull every competitive 2026-27 match for today's 18 UCL teams, with player box-score stats.
import json, sys, glob, subprocess, concurrent.futures as cf
D = sys.argv[1]
def get(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "--compressed", "-m", "40", url], capture_output=True)
        try: return json.loads(r.stdout)
        except ValueError: pass
    return {}
teams = {}
for f in glob.glob(f"{D}/ev/*.summary.json"):
    s = json.load(open(f))
    for c in s["header"]["competitions"][0]["competitors"]:
        teams[c["team"]["id"]] = c["team"]["displayName"]
scheds = {}
with cf.ThreadPoolExecutor(18) as ex:
    for tid, d in zip(teams, ex.map(lambda t: get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams/{t}/schedule?season=2026"), teams)):
        scheds[tid] = d.get("events", [])
evs = {}
for tid, es in scheds.items():
    for e in es:
        comp = e.get("league", {}).get("abbreviation") or ""
        st = e["competitions"][0]["status"]["type"]["name"]
        if st != "STATUS_FULL_TIME" or "Friendly" in (e.get("league", {}).get("name") or "") or e["date"] < "2026-07-01": continue
        evs[e["id"]] = dict(date=e["date"], name=e["name"], league=e.get("league", {}).get("name"), slug=e.get("league", {}).get("slug"))
print(len(teams), "teams", len(evs), "events")
def summ(eid):
    slug = evs[eid]["slug"] or "all"
    s = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{slug}/summary?event={eid}")
    if not s.get("rosters"):
        s = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/all/summary?event={eid}")
    return s
with cf.ThreadPoolExecutor(20) as ex:
    sums = dict(zip(evs, ex.map(summ, evs)))
rows, teamrows = [], []
for eid, s in sums.items():
    meta = evs[eid]
    comp = s.get("header", {}).get("competitions", [{}])[0]
    score = {c["team"]["id"]: c.get("score") for c in comp.get("competitors", [])}
    ha = {c["team"]["id"]: c["homeAway"] for c in comp.get("competitors", [])}
    for bt in s.get("boxscore", {}).get("teams", []):
        st = {x["name"]: x.get("displayValue") for x in bt.get("statistics", [])}
        tid = bt["team"]["id"]
        opp = [k for k in score if k != tid]
        teamrows.append(dict(event=eid, date=meta["date"][:10], league=meta["league"], team=bt["team"]["displayName"], tid=tid,
                             ha=ha.get(tid), gf=score.get(tid), ga=score.get(opp[0]) if opp else None, **st))
    for ro in s.get("rosters", []):
        tid = ro["team"]["id"]
        for p in ro.get("roster", []):
            st = {x["name"]: x.get("value") for x in p.get("stats", [])}
            subin = p.get("subbedIn"); subout = p.get("subbedOut")
            rows.append(dict(event=eid, date=meta["date"][:10], league=meta["league"], team=ro["team"]["displayName"], tid=tid,
                             player=p["athlete"]["displayName"], pos=p.get("position", {}).get("abbreviation"),
                             starter=p.get("starter"), subin=bool(subin), subout=bool(subout),
                             subin_min=(p.get("subbedInFor") or {}).get("clock") if isinstance(p.get("subbedInFor"), dict) else None,
                             plays=[(pl.get("substitution"), pl.get("clock", {}).get("displayValue")) for pl in p.get("plays", [])] if p.get("plays") else [],
                             **st))
json.dump(rows, open(f"{D}/players.json", "w")); json.dump(teamrows, open(f"{D}/teamgames.json", "w"))
print(len(rows), "player rows", len(teamrows), "team rows")
