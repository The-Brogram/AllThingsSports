import json, subprocess, sys, os, gzip, urllib.request, concurrent.futures as cf
OUT, SB = sys.argv[1], sys.argv[2]   # output file, ESPN scoreboard json for the slate
IDS = [e["id"] for e in json.load(open(SB))["events"]]
def get(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-s", "--compressed", "-m", "30", url], capture_output=True)
        try: return json.loads(r.stdout)
        except ValueError: pass
    return {}
base = "https://sports.core.api.espn.com/v2/sports/soccer/leagues/uefa.champions/events/{0}/competitions/{0}/odds/100/propBets?limit=100&page={1}"
jobs = [(i, p) for i in IDS for p in range(1, 21)]
with cf.ThreadPoolExecutor(16) as ex:
    res = dict(zip(jobs, ex.map(lambda j: get(base.format(*j)), jobs)))
allp = {i: [] for i in IDS}
for (i, p), d in res.items():
    allp[i] += d.get("items", [])
refs = {it["athlete"]["$ref"] for v in allp.values() for it in v if "athlete" in it}
refs |= {it["team"]["$ref"] for v in allp.values() for it in v if "team" in it}
with cf.ThreadPoolExecutor(24) as ex:
    names = dict(zip(refs, ex.map(lambda u: get(u), refs)))
rows = []
for i, items in allp.items():
    for it in items:
        a = names.get(it.get("athlete", {}).get("$ref")); t = names.get(it.get("team", {}).get("$ref"))
        cur = it.get("current", {})
        rows.append(dict(event=i, type=it["type"]["name"],
            player=a.get("displayName") if a else None,
            team=t.get("displayName") if t else None,
            target=cur.get("target", {}).get("value"),
            over=cur.get("over", {}).get("decimal"), under=cur.get("under", {}).get("decimal"),
            updated=it.get("lastUpdated")))
json.dump(rows, open(OUT, "w"))
print(len(rows), {i: len(v) for i, v in allp.items()})
