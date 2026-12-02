# Compact per-match data for the comparison page (web/matchups.html).
import json, sys
res, ratings, slate, standings, out = sys.argv[1:6]
R = json.load(open(res)); RT = json.load(open(ratings))
exec(open(slate).read())                 # MATCHES, NOTES, UNDERDOG_PICK, DATE_LABEL ...
FD = {m[1]: m[3] for m in MATCHES} | {m[2]: m[4] for m in MATCHES}
_st = json.load(open(standings))
ST = {}
for _en in (_st["children"][0] if "children" in _st else _st)["standings"]["entries"]:
    _v = {x["name"]: x.get("displayValue") for x in _en["stats"]}
    ST[_en["team"]["displayName"]] = (int(_v["rank"]), int(_v["points"]), _v["pointDifferential"])
r2 = lambda x, n=2: None if x is None else round(float(x), n)
matches = []
for r in R:
    f = r["final"]; N = NOTES[r["eid"]]
    def side(s):
        t = r["teams"][s]; p = t["profile"]; name = t["team"]; dom = RT.get(FD.get(name, ""), {})
        pos, pts, gd = ST[name]
        players = []
        for pl in t["props"][:8]:
            players.append(dict(n=pl["name"], pos=pl["pos"], st=r2(pl["p_start"]), min=round(pl["exp_min"]), sh=r2(pl["exp_sh"], 1),
                sot=r2(pl["exp_sot"], 1), g=r2(pl["goal"]), sh2=r2(pl["sh"]["1.5"]), sot1=r2(pl["sot"]["0.5"]), card=r2(pl["card"]),
                pen=pl.get("pen", False), av=pl["av"], hit_sot1=pl["hits"]["sot1"]["season"], hit_sh2=pl["hits"]["sh2"]["season"],
                hit_g=pl["hits"]["g1"]["season"], dk_any=pl["dk_any"]))
        return dict(name=name, rank=pos, pts=pts, gd=gd, lam=r2(r["lam"][0 if s == "home" else 1]),
            lam_model=r2(r["lam_model"][0 if s == "home" else 1]), lam_mkt=r2(r["lam_mkt"][0 if s == "home" else 1]),
            dom=dict(xgf=dom.get("xgf"), xga=dom.get("xga"), gf=dom.get("gf"), ga=dom.get("ga"), att=dom.get("att"), de=dom.get("de"), league=dom.get("league")),
            sh=r2(p["sh"], 1), sha=r2(p["sha"], 1), sot=r2(p["sot"], 1), sota=r2(p["sota"], 1), pxg=r2(p["pxg"]), pxga=r2(p["pxga"]),
            poss=r2(p["poss"], 0), cor=r2(p["cor"], 1), cora=r2(p["cora"], 1), yc=r2(p["yc"]), fouls=r2(p["fouls"], 1),
            form_ucl=p["form_ucl"], form_dom=p["form_dom"], form5=p["form5"], form10=p["form10"], rest=p["rest"],
            ucl=[dict(opp=u[1], ha=u[2], gf=u[3], ga=u[4], xg=u[9], xga=u[10], sh=u[5], sha=u[7]) for u in p["ucl"]],
            exp_sh=r2(t["exp_sh"], 1), exp_sot=r2(t["exp_sot"], 1), exp_cor=r2(t["exp_cor"], 1), exp_yc=r2(t["exp_yc"], 1),
            gk=t["gk"]["name"] if t["gk"] else None, exp_saves=r2(t["exp_saves"], 1), pen=t.get("pen_taker"),
            to05=r2(f["H_O0.5" if s == "home" else "A_O0.5"]), to15=r2(f["H_O1.5" if s == "home" else "A_O1.5"]),
            players=players, src=r["src_home" if s == "home" else "src_away"])
    matches.append(dict(id=r["eid"], ko=r["ko"], venue=r["venue"], neutral=r["neutral"], ref=r["ref"],
        home=side("home"), away=side("away"),
        p=dict(H=r2(f["H"]), D=r2(f["D"]), A=r2(f["A"]), mH=r2(r["model"]["H"]), mD=r2(r["model"]["D"]), mA=r2(r["model"]["A"]),
               kH=r2(r["mkt_nv"][0]), kD=r2(r["mkt_nv"][1]), kA=r2(r["mkt_nv"][2]),
               o15=r2(f["O1.5"]), o25=r2(f["O2.5"]), o35=r2(f["O3.5"]), btts=r2(f["BTTS"]),
               cor85=r2(r["corners"]["8.5"]), cor95=r2(r["corners"]["9.5"]), yc35=r2(r["cards"]["3.5"])),
        cs=[[s, r2(p)] for p, s in f["cs"][:6]],
        dog=(lambda d: dict(side=d, win=r2(f[d]), model=r2(r["model"][d]), mkt=r2(r["mkt_nv"][0 if d == "H" else 2]),
                            dc=r2(f[d] + f["D"]), dnb=r2(f[d] / (f["H"] + f["A"])), price=r["dk"]["ml"][0 if d == "H" else 2]))(
            "A" if r["mkt_nv"][0] > r["mkt_nv"][2] else "H"),
        dk=dict(ml=r["dk"]["ml"], total=r["dk"]["total"][:3]),
        notes=dict(news=N["news"], tactics=N["tactics"], gap=N["gap"], traps=N["traps"], ext=N["ext"])))
pick = globals().get("UNDERDOG_PICK")
json.dump(dict(date=globals().get("DATE_LABEL", ""), pick=pick, matches=matches), open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(matches), "matches", len(open(out).read()) // 1024, "KB")
