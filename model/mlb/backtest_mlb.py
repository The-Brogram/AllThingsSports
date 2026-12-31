"""Backtest the MLB simulation against what happened and against DraftKings' own run-line price.

  python backtest_mlb.py tune    # grid over the shape settings on 2022-23 (regular season, 9+ innings) -> prints the best
  python backtest_mlb.py         # test on 2024-26 with mlb_model.P -> output/backtest.json

What it checks (the win chance and over chance equal the market's by construction, so they are not tested here):
- Run line: the simulation's cover chance against DraftKings' no-vig run-line price, both scored on what happened (log loss, Brier).
  The page shows DraftKings' price unless the simulation beats it here.
- Extra innings, first five innings (home lead / tie / away lead) and team totals: predicted against actual, by band.
2021 is left out: its seven-inning doubleheaders are not marked in the feed.
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

import mlb_model as M
from mlb_data import load, novig

ROOT = os.path.dirname(os.path.abspath(__file__))


def rows(years):
    out = []
    for g in load("games.json", []):
        if g["yr"] in years and g.get("ph") and g.get("ou") and g.get("po") is not None and (g.get("inn") or 9) >= 9:
            out.append(g)
    return out


def one(args):
    g, p = args
    lh, la, s = M.fit(g["ph"], g["po"], g["ou"], post=g["st"] == 3, n=4000, seed=int(g["id"]) % 100000, p=p)
    pt = g["rl"][0] if g.get("rl") else -1.5
    m = M.markets(s, g["ou"], pt)
    return dict(id=g["id"], yr=g["yr"], st=g["st"], ph=g["ph"], hm=g["hs"] - g["as_"], hs=g["hs"], as_=g["as_"], inn=g["inn"],
                f5h=sum(g["hl"][:5]), f5a=sum(g["al"][:5]), pt=pt,
                dk_rl=novig(g["rl"][1], g["rl"][2]) if g.get("rl") else None, sim_rl=m["rl_home"], xinn=m["xinn"], f5=m["f5"],
                tt_h=m["tt_h"][3.5], tt_a=m["tt_a"][3.5])


def run(G, p, procs=8):
    with Pool(procs) as pool:
        return pool.map(one, [(g, p) for g in G], chunksize=40)


def ll(p, y):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def score(R):
    rl = [r for r in R if r["dk_rl"] is not None]
    cov = [int(r["hm"] > -r["pt"]) for r in rl]
    out = dict(n=len(R))
    out["rl"] = dict(n=len(rl), dk_ll=sum(ll(r["dk_rl"], y) for r, y in zip(rl, cov)) / len(rl),
                     sim_ll=sum(ll(r["sim_rl"], y) for r, y in zip(rl, cov)) / len(rl),
                     dk_brier=sum((r["dk_rl"] - y) ** 2 for r, y in zip(rl, cov)) / len(rl),
                     sim_brier=sum((r["sim_rl"] - y) ** 2 for r, y in zip(rl, cov)) / len(rl),
                     actual=sum(cov) / len(rl), dk_mean=sum(r["dk_rl"] for r in rl) / len(rl), sim_mean=sum(r["sim_rl"] for r in rl) / len(rl))
    for side in (-1.5, 1.5):
        s = [(r, y) for r, y in zip(rl, cov) if r["pt"] == side]
        out["rl"][f"home{side:+}"] = dict(n=len(s), actual=sum(y for _, y in s) / len(s), dk=sum(r["dk_rl"] for r, _ in s) / len(s),
                                         sim=sum(r["sim_rl"] for r, _ in s) / len(s))
    reg = [r for r in R if r["st"] == 2]
    out["xinn"] = dict(pred=sum(r["xinn"] for r in reg) / len(reg), actual=sum(r["inn"] > 9 for r in reg) / len(reg))
    out["f5"] = dict(pred_h=sum(r["f5"]["h"] for r in R) / len(R), pred_tie=sum(r["f5"]["tie"] for r in R) / len(R),
                     act_h=sum(r["f5h"] > r["f5a"] for r in R) / len(R), act_tie=sum(r["f5h"] == r["f5a"] for r in R) / len(R),
                     ll_3way=sum(-math.log(max(1e-6, r["f5"]["h"] if r["f5h"] > r["f5a"] else r["f5"]["tie"] if r["f5h"] == r["f5a"] else r["f5"]["a"])) for r in R) / len(R))
    out["tt"] = dict(pred_h=sum(r["tt_h"] for r in R) / len(R), act_h=sum(r["hs"] > 3.5 for r in R) / len(R),
                     pred_a=sum(r["tt_a"] for r in R) / len(R), act_a=sum(r["as_"] > 3.5 for r in R) / len(R))
    # bands: simulation run-line chance vs actual
    bands = []
    for lo in np.arange(0.2, 0.8, 0.1):
        b = [(r, y) for r, y in zip(rl, cov) if lo <= r["sim_rl"] < lo + 0.1]
        if b:
            bands.append(dict(band=f"{lo:.0%}-{lo + 0.1:.0%}", n=len(b), sim=sum(r["sim_rl"] for r, _ in b) / len(b),
                              dk=sum(r["dk_rl"] for r, _ in b) / len(b), actual=sum(y for _, y in b) / len(b)))
    out["rl_bands"] = bands
    return out


def tune():
    G = rows({2022, 2023})
    rng = np.random.default_rng(1)
    G = [G[i] for i in rng.choice(len(G), 1500, replace=False)]
    best = []
    for k in (0.40, 0.45, 0.52):
        for wo in (0.08, 0.13, 0.20):
            for xm in (2.0, 2.3, 2.6):
                p = dict(M.P, k=k, wo_extra=wo, xmult=xm)
                S = score(run(G, p))
                cost = S["rl"]["sim_ll"] + abs(S["xinn"]["pred"] - S["xinn"]["actual"]) + abs(S["f5"]["pred_tie"] - S["f5"]["act_tie"])
                best.append((cost, k, wo, xm, round(S["rl"]["sim_ll"], 4), round(S["xinn"]["pred"], 3), round(S["xinn"]["actual"], 3),
                             round(S["f5"]["pred_tie"], 3), round(S["f5"]["act_tie"], 3)))
                print(best[-1], flush=True)
    best.sort()
    print("best (cost, k, wo_extra, xmult, rl log loss, xinn pred/act, f5 tie pred/act):", best[0])


def main():
    G = rows({2024, 2025, 2026})
    R = run(G, M.P)
    out = dict(params=M.P, test="2024-26", fit="2022-23", **score(R))
    for y in (2024, 2025, 2026):
        out[str(y)] = {k: v for k, v in score([r for r in R if r["yr"] == y]).items() if k in ("n", "rl", "xinn", "f5")}
    os.makedirs(os.path.join(ROOT, "output"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "output", "backtest.json"), "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("n", "rl", "xinn", "f5", "tt")}, indent=1, default=lambda x: round(float(x), 4)))
    print("run-line bands:", json.dumps(out["rl_bands"], default=lambda x: round(float(x), 4)))


if __name__ == "__main__":
    os.chdir(ROOT)
    tune() if sys.argv[1:] == ["tune"] else main()
