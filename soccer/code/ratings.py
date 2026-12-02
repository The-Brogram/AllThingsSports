# Opponent-adjusted domestic xG ratings, recency weighted, from football-data.co.uk 2026-27.
import csv, sys, math, json, datetime as dt
FD = sys.argv[1]
LEAGUES = ["E0","SP1","D1","I1","F1","N1","P1","T1","B1","G1"]
def date(s):
    return dt.datetime.strptime(s, "%d/%m/%Y")
out = {}
for L in LEAGUES:
    rows = [r for r in csv.DictReader(open(f"{FD}/{L}.csv", encoding="utf-8-sig")) if r.get("HxG")]
    last = max(date(r["Date"]) for r in rows)
    teams = sorted({r["HomeTeam"] for r in rows} | {r["AwayTeam"] for r in rows})
    w = lambda r: 0.5 ** ((last - date(r["Date"])).days / 60)   # 60-day half-life
    lg_h = sum(float(r["HxG"]) for r in rows) / len(rows)
    lg_a = sum(float(r["AxG"]) for r in rows) / len(rows)
    lg = (lg_h + lg_a) / 2
    att = {t: 1.0 for t in teams}; de = {t: 1.0 for t in teams}
    for _ in range(30):   # iterate: att_i = sum xGF / sum(expected given opp defence)
        na, nd = {}, {}
        for t in teams:
            num = den = num2 = den2 = 0
            for r in rows:
                if r["HomeTeam"] == t:
                    o = r["AwayTeam"]; f, a, bf, ba = float(r["HxG"]), float(r["AxG"]), lg_h, lg_a
                elif r["AwayTeam"] == t:
                    o = r["HomeTeam"]; f, a, bf, ba = float(r["AxG"]), float(r["HxG"]), lg_a, lg_h
                else: continue
                ww = w(r)
                num += ww * f; den += ww * bf * de[o]
                num2 += ww * a; den2 += ww * ba * att[o]
            na[t] = num / den; nd[t] = num2 / den2
        att, de = na, nd
    for t in teams:
        g = [r for r in rows if t in (r["HomeTeam"], r["AwayTeam"])]
        def s(k_h, k_a, mine=True):
            return sum(float(r[k_h] if (r["HomeTeam"] == t) == mine else r[k_a]) for r in g) / len(g)
        out[t] = dict(league=L, n=len(g), att=round(att[t], 3), de=round(de[t], 3), lg_xg=round(lg, 3),
                      xgf=round(s("HxG","AxG"), 2), xga=round(s("HxG","AxG", False), 2),
                      gf=round(s("FTHG","FTAG"), 2), ga=round(s("FTHG","FTAG", False), 2),
                      sh=round(s("HS","AS"), 1), sha=round(s("HS","AS", False), 1),
                      sot=round(s("HST","AST"), 1), sota=round(s("HST","AST", False), 1),
                      cor=round(s("HC","AC"), 1), cora=round(s("HC","AC", False), 1),
                      fouls=round(s("HF","AF"), 1), yc=round(s("HY","AY"), 2), yca=round(s("HY","AY", False), 2),
                      lg_cor=round(sum(float(r["HC"])+float(r["AC"]) for r in rows)/len(rows), 1),
                      lg_yc=round(sum(float(r["HY"])+float(r["AY"]) for r in rows)/len(rows), 2),
                      lg_sot=round(sum(float(r["HST"])+float(r["AST"]) for r in rows)/len(rows), 1))
json.dump(out, open(sys.argv[2], "w"), indent=1)
