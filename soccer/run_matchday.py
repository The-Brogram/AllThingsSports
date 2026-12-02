"""Run one Champions League matchday end to end, so a cloud run (or this computer) repeats the same steps every time.

  python run_matchday.py YYYY-MM-DD fetch   download everything for the date into data/<date>/ (ESPN scoreboard, standings,
                                            match summaries, Bet365 odds, DraftKings props, each club's season games,
                                            football-data.co.uk xG files, domestic ratings, confirmed XIs if posted)
  (write slates/<date>.py: MATCHES, team news, referees and the other judgment inputs; see PROMPT.md and the last slate)
  python run_matchday.py YYYY-MM-DD model   refresh confirmed XIs, run the model, write reports/UCL_<date>.md,
                                            web/matchups_<date>.json and web/matchups_<date>.html

Run from anywhere; paths are relative to this folder. Prints "no Champions League matches" and exits 3 when the date has none.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "code")
ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/uefa.champions"
CORE = "https://sports.core.api.espn.com/v2/sports/soccer/leagues/uefa.champions/events/{0}/competitions/{0}/odds/2000"
FD = "https://www.football-data.co.uk/mmz4281/2627/{}.csv"
LEAGUES = ["E0", "SP1", "D1", "I1", "F1", "N1", "P1", "T1", "B1", "G1", "SC0"]


def get(url, raw=False, tries=3):
    """curl, like the other scripts here (it works where Python's own certificate store does not)."""
    for _ in range(tries):
        r = subprocess.run(["curl", "-s", "-L", "--compressed", "-m", "40", "-A", "Mozilla/5.0 (research script)", url], capture_output=True)
        if r.returncode or not r.stdout:
            continue
        if raw:
            return r.stdout
        try:
            return json.loads(r.stdout)
        except ValueError:
            continue
    return None


def run(*args):
    print("$", " ".join(os.path.relpath(a, HERE) if os.path.isabs(a) else a for a in args), flush=True)
    r = subprocess.run([sys.executable, *args], cwd=HERE)
    if r.returncode:
        sys.exit(f"step failed: {args[0]}")


def fetch(day, D):
    sb = get(f"{ESPN}/scoreboard?dates={day.replace('-', '')}")
    if not sb or not sb.get("events"):
        print("no Champions League matches on", day)
        sys.exit(3)
    os.makedirs(os.path.join(D, "ev"), exist_ok=True)
    os.makedirs(os.path.join(D, "fd"), exist_ok=True)
    json.dump(sb, open(os.path.join(D, "sb.json"), "w"))
    st = get("https://site.api.espn.com/apis/v2/sports/soccer/uefa.champions/standings")
    if st:
        json.dump(st, open(os.path.join(D, "st.json"), "w"))
    ids = [e["id"] for e in sb["events"]]
    print(f"{len(ids)} matches:", "; ".join(e["name"] for e in sb["events"]))

    def one(eid):
        s = get(f"{ESPN}/summary?event={eid}")
        if s:
            json.dump(s, open(os.path.join(D, "ev", f"{eid}.summary.json"), "w"))
        b = get(CORE.format(eid))
        json.dump(b or {}, open(os.path.join(D, "ev", f"{eid}.b365.json"), "w"))
        return bool(s)

    with ThreadPoolExecutor(8) as ex:
        ok = list(ex.map(one, ids))
    print(f"summaries: {sum(ok)}/{len(ids)}")
    got = 0
    for L in LEAGUES:
        b = get(FD.format(L), raw=True)
        if b and b[:4] != b"<!DO":
            open(os.path.join(D, "fd", f"{L}.csv"), "wb").write(b)
            got += 1
    print(f"football-data files: {got}/{len(LEAGUES)}")
    run(os.path.join(CODE, "pull_props.py"), os.path.join(D, "dkprops.json"), os.path.join(D, "sb.json"))
    run(os.path.join(CODE, "pull_games.py"), D)
    run(os.path.join(CODE, "ratings.py"), os.path.join(D, "fd"), os.path.join(D, "ratings.json"))
    run(os.path.join(CODE, "pull_xi.py"), D, day)
    print("fetch done. Next: write slates/%s.py, then run: python run_matchday.py %s model" % (day, day))


def model(day, D):
    slate = os.path.join(HERE, "slates", f"{day}.py")
    if not os.path.exists(slate):
        sys.exit(f"missing {os.path.relpath(slate, HERE)}: write the slate first")
    run(os.path.join(CODE, "pull_xi.py"), D, day)
    res = os.path.join(D, "results.json")
    run(os.path.join(CODE, "model.py"), D, res, slate)
    os.makedirs(os.path.join(HERE, "reports"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "web"), exist_ok=True)
    st, rt = os.path.join(D, "st.json"), os.path.join(D, "ratings.json")
    run(os.path.join(CODE, "report.py"), res, os.path.join(HERE, "reports", f"UCL_{day}.md"), rt, slate, st)
    out = os.path.join(HERE, "web", f"matchups_{day}.json")
    run(os.path.join(CODE, "export_web.py"), res, rt, slate, st, out)
    run(os.path.join(CODE, "build_web.py"), os.path.join(HERE, "web", "template.html"), out,
        os.path.join(HERE, "web", f"matchups_{day}.html"), f"Champions League · {day}")
    print("model done:", os.path.relpath(out, HERE))


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in ("fetch", "model"):
        sys.exit(__doc__)
    day = sys.argv[1]
    D = os.path.join(HERE, "data", day)
    (fetch if sys.argv[2] == "fetch" else model)(day, D)


if __name__ == "__main__":
    main()
