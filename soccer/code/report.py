# Build the markdown report from results.json.
import json, sys, math
R = json.load(open(sys.argv[1])); OUT = sys.argv[2]
RT = json.load(open(sys.argv[3]))
exec(open(sys.argv[4]).read())          # slate: MATCHES, NOTES, DATE_LABEL, MARKET_SIDE, DATA_SUSPECT ...
FD = {m[1]: m[3] for m in MATCHES} | {m[2]: m[4] for m in MATCHES}
_st = json.load(open(sys.argv[5]))       # ESPN standings before the matchday
ST = {}
for _en in (_st["children"][0] if "children" in _st else _st)["standings"]["entries"]:
    _v = {x["name"]: x.get("displayValue") for x in _en["stats"]}
    ST[_en["team"]["displayName"]] = (int(_v["rank"]), int(_v["points"]), _v["pointDifferential"])

def pct(x): return f"{100*x:.0f}%"
def fo(p): return f"{1/p:.2f}" if p > 0 else "-"
def worst(p): return f"{1.02/p:.2f}" if p > 0 else "-"   # +2% EV floor
def am(dec):
    return f"+{(dec-1)*100:.0f}" if dec >= 2 else f"-{100/(dec-1):.0f}"
def dec_am(a):
    a = float(str(a).replace("+", "")); return 1 + (a/100 if a > 0 else 100/abs(a))

def calibrate_any(t, lam_mkt):
    """De-vig DK anytime scorer prices: scale so implied team goals match the market's team expectation."""
    ps = [1/p["dk_any"] for p in t["props"] if p["dk_any"]]
    if len(ps) < 3: return None
    lo, hi = 1.0, 3.0
    for _ in range(40):
        c = (lo+hi)/2
        s = sum(-math.log(max(1e-6, 1 - min(.98, q/c))) for q in ps)
        if s > .9 * lam_mkt: lo = c
        else: hi = c
    return c

md = []
W = md.append
W(f"# UEFA Champions League, Matchday {globals().get('MATCHDAY', 4)}: {DATE_LABEL}\n")
W(f"**All {len(R)} matches today:** {SLATE_LINE}  ")
W("**Sportsbook:** no book was specified, so I used DraftKings (closing lines via ESPN) and Bet365 (via ESPN) and cite them.\n")
W("## How this was built (read once)\n")
W("""- **Simulation actually run:** yes. For each match, 100,000 scorelines were drawn from a Dixon-Coles score matrix (ρ = −0.10, which corrects plain Poisson's under-counting of 0-0 and 1-1). Player shots, shots on target, goals, cards and keeper saves were simulated inside each scoreline, so player outcomes depend on the score. Python code ran locally.
- **Independent estimate (built before looking at prices):** opponent-adjusted, recency-weighted (60-day half-life) domestic **xG** for and against from football-data.co.uk 2026-27 (EPL, LaLiga, Bundesliga, Serie A, Ligue 1, Eredivisie, Primeira, Süper Lig). Clubs without an xG feed (Bodø/Glimt, LASK) use a **shots-based xG proxy** (xG ≈ 0.062 × off-target shots + 0.200 × shots on target, fitted on 1,902 team-games, r = 0.75). Shakhtar and Slovan have **no domestic data** in any free source I could reach. This season's UCL games enter at 24% weight (proxy xG). Each league gets a **strength adjustment (judgment):** EPL +0.30, LaLiga +0.24, Bundesliga and Serie A +0.20, Ligue 1 +0.12, Portugal 0, Netherlands −0.03, Turkey −0.08, Ukraine and Austria −0.15, Norway −0.18, Slovakia −0.30 (log-goals relative to an average UCL side). The base rate is 1.45 goals per team at a neutral venue, with home ×1.11 and away ×0.90 (judgment, from recent UCL seasons). Shakhtar's London game is neutral.
- **Market:** DraftKings closing 1X2 and total plus Bet365 1X2, de-vigged and averaged, then fitted to a Dixon-Coles pair of expected goals.
- **Final = 60% market / 40% model** (log-space blend). Every match shows all three. Gaps over 5 points are explained.
- **Player data:** ESPN box scores from **219 competitive matches** this season for all 18 clubs, giving shots, shots on target, goals, assists, fouls, cards and saves. Minutes are reconstructed from substitution times. Hit-rate tables count only **starts with 60+ minutes**.
- **Not available from free sources (said once here, not invented anywhere):** player xG and xA (FBref blocked), PPDA, field tilt, set-piece xG, box touches, big chances, keeper post-shot xG, and player tackles. Player chance quality uses the shots proxy above.
- **Labels:** *verified fact* means straight from a cited source. *Model estimate* means my simulation. *Judgment call* is marked "(judgment)".
- **One-way DK props** (anytime scorer, shots, cards) don't show the other side's price. For anytime scorer, I de-vigged by scaling each team's prices so their implied goals equal 90% of the market's team goal expectation. For shots and cards, I assumed an 8% margin (judgment), so treat those value calls as rougher.
- All markets settle on **90 minutes plus stoppage time**. These are league-phase games, so there's no extra time.
""")

slate_t1, slate_val, slate_final = [], [], []

for r in R:
    eid = r["eid"]; N_ = NOTES[eid]; h, a = r["home"], r["away"]
    th, ta = r["teams"]["home"], r["teams"]["away"]
    lh, la = r["lam"]; f = r["final"]; mk = r["market"]; mo = r["model"]
    W(f"\n---\n\n# {h} vs {a}\n")
    # Phase 1
    W("## Phase 1: Verification\n")
    sh_, sa_ = ST[h], ST[a]
    W(f"- **Kickoff:** {r['ko']} ET, {DATE_SHORT} · **Venue:** {r['venue']}{NEUTRAL_NOTE if r['neutral'] else ''} · **Referee:** {r['ref']} · League phase, Matchday {globals().get('MATCHDAY', 4)} of 8.")
    W(f"- **Table (verified, ESPN):** {h} {sh_[0]}th, {sh_[1]} pts, GD {sh_[2]} · {a} {sa_[0]}th, {sa_[1]} pts, GD {sa_[2]}. Cut lines: top 8 go straight to the round of 16, 9th–24th go to the playoff, 25th–36th are out. Four matchdays remain after this one, so neither side can afford to rotate heavily. {'For ' + h + ' and ' + a + ', the playoff line (24th) is the live issue.' if min(sh_[0], sa_[0]) > 16 else ''}")
    W(f"- **Team news** (sources: {N_['src']}): {N_['news']}")
    W(f"- **Lineup confidence:** projected, not official. Official XIs come about 60 minutes before kickoff.\n")
    # Phase 2
    W("## Phase 2: Side-by-side comparison\n")
    ph, pa = th["profile"], ta["profile"]
    def dom(t, k):
        n = FD.get(t); return RT[n][k] if n else "n/a"
    rows = [
     ("Domestic xG for / match (verified, football-data)", dom(h, "xgf"), dom(a, "xgf")),
     ("Domestic xG against / match", dom(h, "xga"), dom(a, "xga")),
     ("Domestic goals for / against", f"{dom(h,'gf')} / {dom(h,'ga')}", f"{dom(a,'gf')} / {dom(a,'ga')}"),
     ("Opp-adjusted attack / defence vs own league (1.00 = avg)", f"{dom(h,'att')} / {dom(h,'de')}", f"{dom(a,'att')} / {dom(a,'de')}"),
     ("Shots / shots against per match (all comps, ESPN, recency-weighted)", f"{ph['sh']:.1f} / {ph['sha']:.1f}", f"{pa['sh']:.1f} / {pa['sha']:.1f}"),
     ("Shots on target / against", f"{ph['sot']:.1f} / {ph['sota']:.1f}", f"{pa['sot']:.1f} / {pa['sota']:.1f}"),
     ("Proxy xG / proxy xG against (all comps)", f"{ph['pxg']:.2f} / {ph['pxga']:.2f}", f"{pa['pxg']:.2f} / {pa['pxga']:.2f}"),
     ("Chance quality: proxy xG per shot", f"{ph['pxg']/max(ph['sh'],1):.3f}", f"{pa['pxg']/max(pa['sh'],1):.3f}"),
     ("Possession % (ESPN)", f"{ph['poss']:.0f}", f"{pa['poss']:.0f}"),
     ("Corners won / conceded", f"{ph['cor']:.1f} / {ph['cora']:.1f}", f"{pa['cor']:.1f} / {pa['cora']:.1f}"),
     ("Yellows for / opp yellows", f"{ph['yc']:.2f} / {ph['yca']:.2f}", f"{pa['yc']:.2f} / {pa['yca']:.2f}"),
     ("Fouls committed / match", f"{ph['fouls']:.1f}", f"{pa['fouls']:.1f}"),
     ("UCL this season W-D-L (GF-GA)", ph["form_ucl"], pa["form_ucl"]),
     ("Domestic league W-D-L", ph["form_dom"], pa["form_dom"]),
     ("Last 5 all comps / last 10", f"{ph['form5']} / {ph['form10']}", f"{pa['form5']} / {pa['form10']}"),
     ("Home / away split (all comps)", f"H {ph['form_home']} · A {ph['form_away']}", f"H {pa['form_home']} · A {pa['form_away']}"),
     ("Rating source", r["src_home"], r["src_away"]),
    ]
    W(f"| Metric | {h} | {a} |\n|---|---|---|")
    for x in rows: W(f"| {x[0]} | {x[1]} | {x[2]} |")
    W("\n**UCL game log (proxy xG for–against, shots, shots on target):**\n")
    for t, p in ((h, ph), (a, pa)):
        W(f"- {t}: " + "; ".join(f"{u[2][0].upper()} vs {u[1]} {u[3]}-{u[4]} (xG {u[9]}-{u[10]}, sh {u[5]}-{u[7]}, SoT {u[6]}-{u[8]})" for u in p["ucl"]))
    W("\n**Not available:** PPDA, field tilt, set-piece xG, big chances, box touches, keeper goals prevented (no free source).  ")
    W(f"**Strength of schedule:** handled by the opponent-adjusted domestic ratings plus the league strength values listed in the method notes.\n")
    W(f"**Strengths, weaknesses, exploitable tendencies:** {N_['tactics']}\n")
    # Phase 3
    L = lh + la; p0 = math.exp(-L/3)
    A_ = lh/L*(1-p0); B_ = la/L*(1-p0)
    W("## Phase 3: Game state and script\n")
    W(f"- **Expected goals (final, model estimate):** {h} **{lh:.2f}**, {a} **{la:.2f}**. P(any goal in the first 30') = **{pct(1-p0)}**.")
    W(f"- **Scenario A, {h} lead before 30':** {pct(A_)}. {h} tend to drop deeper. {a}'s shots and corners rise by roughly 10–20% (game-state term in the sim), and their attackers' shot props go up while {h}'s forwards see fewer late shots.")
    W(f"- **Scenario B, {a} lead before 30':** {pct(B_)}. The reverse: {h} push, which raises {h}'s corner count and their attackers' shot props. Cards rise slightly for the chasing side.")
    W(f"- **Scenario C, level at 30' (cagey):** {pct(p0)}. This is the most likely single state. Unders on the first half and totals gain value, and player shot props depend on volume rather than game state.")
    W(f"- Teams at {pct(1-p0)} for a first-30' goal: this {'is a fast-starting game; early-goal props are live' if 1-p0 > .55 else 'is a slower-starting game'} (model).\n")
    # Phase 4
    W("## Phase 4: Tactical matchup\n")
    W(f"{N_['tactics']}  \n*Data numbers above are verified or modelled. Shape and style statements are tactical opinion (judgment).*\n")
    # Phase 5 + 6
    W("## Phase 5: Lineups, minutes, rotation\n")
    W(f"Start probability comes from the last 6 league and UCL games (cup rotation excluded), overridden by reported predicted XIs where available (in the XI = 90%). Each player's start chance is multiplied by their availability from team news. **Penalty takers (judgment, not verified for 2026-27):** {th.get('pen_taker') or 'unknown'} / {ta.get('pen_taker') or 'unknown'}. **Goalkeepers:** {th['gk']['name'] if th['gk'] else 'backup (unconfirmed)'} / {ta['gk']['name'] if ta['gk'] else 'backup (unconfirmed)'}.\n")
    W(f"| Player | Team | Pos | Start % | Exp. min | Availability note |\n|---|---|---|---|---|---|")
    for t in (th, ta):
        for p in t["props"][:8]:
            note = "doubt" if 0 < p["av"] < 1 else ("" if p["av"] == 1 else "OUT")
            W(f"| {p['name']} | {t['team']} | {p['pos']} | {pct(p['p_start'])} | {p['exp_min']:.0f} | {note}{' · pens' if p.get('pen') else ''} |")
    W("\nPlayers with under 75% start probability get their props reduced in proportion to expected minutes, which the simulation applies automatically.\n")
    W("## Phase 6: Player profiles and hit rates (starts with 60+ minutes only)\n")
    for t in (th, ta):
        key = t["props"][:3] + sorted(t["props"][3:], key=lambda p: -p["card"])[:1]
        for p in key:
            s = p["season"]; hz = p["hits"]
            W(f"**{p['name']}** ({t['team']}, {p['pos']}): {s['apps']} apps / {s['starts']} starts, {s['mins']} min, {s['goals']} G, {s['ast']} A, {s['shots']} shots. Per 90 (shrunk): {s['sh90']} shots, {s['sot90']} on target, {s['xg90']} proxy xG, {s['fo90']} fouls, {s['yc']} yellows.\n")
            W("| Line | Season | Last 10 | Last 5 | UCL |\n|---|---|---|---|---|")
            for lab, k in (("1+ shots", "sh1"), ("2+ shots", "sh2"), ("3+ shots", "sh3"), ("1+ on target", "sot1"), ("2+ on target", "sot2"), ("Goal", "g1"), ("Booked", "yc")):
                x = hz[k]; W(f"| {lab} | {x['season']} | {x['l10']} | {x['l5']} | {x['ucl']} |")
            W("")
        if t["gk"] and t["gk"]["hits"]:
            W(f"**{t['gk']['name']}** (GK, {t['team']}) saves, starts with 60+ minutes:\n\n| Saves | Season | Last 10 | Last 5 | UCL |\n|---|---|---|---|---|")
            for n in ("1", "2", "3", "4"):
                x = t["gk"]["hits"][n]; W(f"| {n}+ | {x['season']} | {x['l10']} | {x['l5']} | {x['ucl']} |")
            W("")
    # Phase 7
    W("## Phase 7: Goals model and simulation\n")
    W(f"| | {h} xG | {a} xG | {h} win | Draw | {a} win | Over 2.5 | BTTS |\n|---|---|---|---|---|---|---|---|")
    lm, lk = r["lam_model"], r["lam_mkt"]
    W(f"| Independent model | {lm[0]:.2f} | {lm[1]:.2f} | {pct(mo['H'])} | {pct(mo['D'])} | {pct(mo['A'])} | {pct(mo['O2.5'])} | {pct(mo['BTTS'])} |")
    W(f"| Market, no-vig (DK + B365) | {lk[0]:.2f} | {lk[1]:.2f} | {pct(r['mkt_nv'][0])} | {pct(r['mkt_nv'][1])} | {pct(r['mkt_nv'][2])} | {pct(mk['O2.5'])} | {pct(mk['BTTS'])} |")
    W(f"| **Final blend** | **{lh:.2f}** | **{la:.2f}** | **{pct(f['H'])}** | **{pct(f['D'])}** | **{pct(f['A'])}** | **{pct(f['O2.5'])}** | **{pct(f['BTTS'])}** |")
    W(f"| 100k simulation check | | | {pct(r['sim']['H'])} | {pct(r['sim']['D'])} | {pct(r['sim']['A'])} | {pct(r['sim']['O25'])} | {pct(r['sim']['BTTS'])} |")
    W(f"\n**Model vs market gap:** {N_['gap']}\n")
    W(f"- **Double chance:** 1X {pct(f['H']+f['D'])} · X2 {pct(f['A']+f['D'])} · 12 {pct(f['H']+f['A'])}. **Draw no bet:** {h} {pct(f['H']/(f['H']+f['A']))}, {a} {pct(f['A']/(f['H']+f['A']))}.")
    W("- **Totals (over):** " + " · ".join(f"{l}: {pct(f[f'O{l}'])}" for l in (0.5, 1.5, 2.5, 3.5, 4.5)))
    W(f"- **Team totals (over):** {h} 0.5 {pct(f['H_O0.5'])}, 1.5 {pct(f['H_O1.5'])}, 2.5 {pct(f['H_O2.5'])} · {a} 0.5 {pct(f['A_O0.5'])}, 1.5 {pct(f['A_O1.5'])}, 2.5 {pct(f['A_O2.5'])}")
    W(f"- **Asian handicap ({h} line → win / push / loss, quarter lines split):** " + " · ".join(f"{float(l):+g}: {pct(v[0])}/{pct(v[1])}/{pct(v[2])}" for l, v in r["ah"].items()))
    W("- **Top 8 correct scores:** " + ", ".join(f"{s} {pct(p)}" for p, s in r["final"]["cs"]))
    W("- **Winning margin (home minus away):** " + ", ".join(f"{int(k):+d}: {pct(v)}" for k, v in r["final"]["margin"].items() if abs(int(k)) <= 3))
    W(f"- **1st half:** {h} {pct(r['h1']['H'])}, draw {pct(r['h1']['D'])}, {a} {pct(r['h1']['A'])}, over 0.5 {pct(r['h1']['O0.5'])}, over 1.5 {pct(r['h1']['O1.5'])}. **2nd half:** over 0.5 {pct(r['h2']['O0.5'])}, over 1.5 {pct(r['h2']['O1.5'])}.")
    W(f"- **Uncertainty and sensitivity:** {h} win moves to {pct(r['sens']['home+10%'])} if {h}'s xG is 10% higher, {pct(r['sens']['away+10%'])} if {a}'s is 10% higher. Over 2.5 ranges {pct(r['sens_tot']['both-10%'])}–{pct(r['sens_tot']['both+10%'])} for ±10% on both. The **most sensitive assumptions** are the league strength adjustment and the lineup cuts listed in the team news.\n")
    # Phase 8
    W("## Phase 8: Corners and cards\n")
    dc = r["dk_corners"]
    W(f"- **Expected corners:** {h} {th['exp_cor']:.1f}, {a} {ta['exp_cor']:.1f} (model). Total over: " + " · ".join(f"{l}: {pct(v)}" for l, v in r["corners"].items()))
    if dc: W("- **DK total corners (de-vigged, sides inferred from price order):** " + " · ".join(f"o{t}: {pct(v['nv_over'])} ({am(v['over'])}/{am(v['under'])})" for t, v in sorted(dc.items(), key=lambda x: float(x[0]))))
    W(f"- *Caveat:* my corner model runs about 1 corner below DK on 8 of 9 games. That's likely a bias from ESPN corner counts and a high-scoring UCL environment, so **I only use corner overs where both agree, and I don't back corner unders.*")
    W(f"- **Team corners over:** {h} " + ", ".join(f"{l}: {pct(v)}" for l, v in r["team_cor"]["home"].items()) + f" · {a} " + ", ".join(f"{l}: {pct(v)}" for l, v in r["team_cor"]["away"].items()))
    W(f"- **Cards:** referee **{r['ref']}**, factor ×{r['ref_factor']:.2f} (judgment; I couldn't verify his card rate except Kavanagh, who has 5.3 yellows per game in 6 EPL games this season, a small sample). Expected yellows: {h} {th['exp_yc']:.1f}, {a} {ta['exp_yc']:.1f}. Total yellows over: " + " · ".join(f"{l}: {pct(v)}" for l, v in r["cards"].items()))
    bk = sorted([(p["card"], p["name"], t["team"], p["dk_card"]) for t in (th, ta) for p in t["props"] if p["p_start"] > .5], reverse=True)[:5]
    W("- **Most likely to be booked (model):** " + ", ".join(f"{n} ({tm}) {pct(c)}" + (f" [DK {am(d)}]" if d else "") for c, n, tm, d in bk) + "\n")
    # Phase 9
    W("## Phase 9: Player prop model\n")
    cal = {s: calibrate_any(r["teams"][s], r["lam_mkt"][0 if s == "home" else 1]) for s in ("home", "away")}
    W("| Player | Team | Exp min | Exp shots | Exp on target | Exp goals | Anytime % (fair) | DK anytime (no-vig) | 1+ shots | 2+ shots | 3+ shots | 4+ shots | 1+ on target | 2+ on target | Assist % | Card % |")
    W("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ("home", "away"):
        t = r["teams"][s]
        for p in t["props"][:7]:
            dka = f"{am(p['dk_any'])} ({pct(1/p['dk_any']/cal[s])})" if p["dk_any"] and cal[s] else "-"
            W(f"| {p['name']} | {t['team'][:12]} | {p['exp_min']:.0f} | {p['exp_sh']:.1f} | {p['exp_sot']:.1f} | {p['exp_xg']:.2f} | {pct(p['goal'])} ({fo(p['goal'])}) | {dka} | {pct(p['sh']['0.5'])} | {pct(p['sh']['1.5'])} | {pct(p['sh']['2.5'])} | {pct(p['sh']['3.5'])} | {pct(p['sot']['0.5'])} | {pct(p['sot']['1.5'])} | {pct(p['ast'])} | {pct(p['card'])} |")
    for s in ("home", "away"):
        t = r["teams"][s]
        W(f"\n**GK saves, {t['gk']['name'] if t['gk'] else t['team'] + ' backup keeper'}:** expected {t['exp_saves']:.1f}. Over: " + " · ".join(f"{l}: {pct(v)}" for l, v in t["gk_saves"].items()))
    W("\nPlayer fouls and tackles: the fouls model is in the code, but player tackles aren't in any free data source, so no tackle props are given.\n")
    # Phase 10
    W(f"## Phase 10: External factors\n\n{N_['ext']} Rest days (verified from fixture dates): {h} {ph['rest']}, {a} {pa['rest']}.\n")
    # Phase 11: value scan
    W("## Phase 11: Market and value\n")
    cands = []
    dkml = [dec_am(x) for x in r["dk"]["ml"]]
    for lab, p, d in ((f"{h} win (DK)", f["H"], dkml[0]), ("Draw (DK)", f["D"], dkml[1]), (f"{a} win (DK)", f["A"], dkml[2])):
        cands.append((lab, p, d, r["mkt_nv"][["H","D","A"].index("H" if h in lab else ("D" if lab.startswith("Draw") else "A"))]))
    tl, to_, tu_ = r["dk"]["total"]
    po = f.get(f"O{tl}");
    if po is not None:
        cands.append((f"Over {tl} (DK {to_})", po, dec_am(to_), r["dk"]["nv_over"] if False else (1/dec_am(to_))/((1/dec_am(to_))+(1/dec_am(tu_)))))
        cands.append((f"Under {tl} (DK {tu_})", 1-po, dec_am(tu_), (1/dec_am(tu_))/((1/dec_am(to_))+(1/dec_am(tu_)))))
    sp = r["dk"]["spread"]; hl = float(sp[0]); ahv = r["ah"].get(str(hl)) or r["ah"].get(f"{hl:g}")
    if ahv:  # the model prices handicaps from -1.5 to +1.5; a wider DK line (e.g. +3.5) is left out
        w_, pu_, l_ = ahv
        dsh, dsa = dec_am(sp[1]), dec_am(sp[3]); nvh = (1/dsh)/((1/dsh)+(1/dsa))
        cands.append((f"{h} {sp[0]} (DK {sp[1]})", w_/(w_+l_) if abs(hl) % 1 == 0 else w_, dsh, nvh))
        cands.append((f"{a} {sp[2]} (DK {sp[3]})", l_/(w_+l_) if abs(hl) % 1 == 0 else l_, dsa, 1-nvh))
    for t_, v in (dc or {}).items():
        t_ = float(t_); pm = r["corners"].get(str(t_))
        if pm is not None: cands.append((f"Corners over {t_} (DK {am(v['over'])})", pm, v["over"], v["nv_over"]))
    for s in ("home", "away"):
        t = r["teams"][s]
        for p in t["props"][:6]:
            if p["p_start"] < .6: continue
            if p["dk_any"] and cal[s]: cands.append((f"{p['name']} anytime (DK {am(p['dk_any'])})", p["goal"], p["dk_any"], 1/p["dk_any"]/cal[s]))
            for k, lab in (("1.0", "1+"), ("2.0", "2+"), ("3.0", "3+")):
                d = p["dk_sh"].get(k)
                if d: cands.append((f"{p['name']} {lab} shots (DK {am(d)})", p["sh"][str(float(k)-.5)], d, 1/d/1.08))
            for k, lab in (("1.0", "1+"), ("2.0", "2+")):
                d = p["dk_sot"].get(k)
                if d: cands.append((f"{p['name']} {lab} on target (DK {am(d)})", p["sot"][str(float(k)-.5)], d, 1/d/1.08))
            if p["dk_card"]: cands.append((f"{p['name']} to be booked (DK {am(p['dk_card'])})", p["card"], p["dk_card"], 1/p["dk_card"]/1.08))
    W("| Selection | Price (dec) | Implied | No-vig | Model | EV per 1u | Value-tier status |\n|---|---|---|---|---|---|---|")
    val = []
    allp = {pp["name"]: pp for t in (th, ta) for pp in t["props"]}
    def hit_ok(lab):
        nm = next((n for n in allp if lab.startswith(n)), None)
        if not nm: return True, ""
        hz = allp[nm]["hits"]
        k = ("sh1" if " 1+ shots" in lab else "sh2" if " 2+ shots" in lab else "sh3" if " 3+ shots" in lab else
             "sot1" if " 1+ on target" in lab else "sot2" if " 2+ on target" in lab else "yc" if "booked" in lab else None)
        if not k: return True, ""
        x, y = map(int, hz[k]["season"].split("/"))
        return (y >= 5), f"{x}/{y}"
    for lab, p, d, nv in cands:
        ev = p*d - 1; status = ""
        if p - nv >= .03 and ev > 0 and p >= .25:
            ok, hr_ = hit_ok(lab)
            nm = next((n for n in allp if lab.startswith(n)), None)
            if eid in DATA_SUSPECT: status = "excluded: model data unreliable for this match"
            elif eid in MARKET_SIDE and not nm and "Corners" not in lab: status = "excluded: siding with market on team strength"
            elif "anytime" in lab and nm and allp[nm].get("pen"): status = "excluded: edge depends on unverified penalty duty"
            elif nm and allp[nm]["pos"] == "D" and "booked" not in lab: status = "excluded: defender shot rate, small sample"
            elif not ok: status = "excluded: under 5 qualifying starts"
            elif hr_ and int(hr_.split("/")[0]) / int(hr_.split("/")[1]) < p - .15: status = f"excluded: season hit rate {hr_} doesn't support it"
            else:
                status = "**VALUE**" + (f" (season {hr_})" if hr_ else ""); val.append((p - nv, lab, p, d, nv, ev, hr_))
        W(f"| {lab} | {d:.2f} | {pct(1/d)} | {pct(nv)} | {pct(p)} | {ev:+.2f} | {status} |")
    W(f"\nPrices: DraftKings closing lines and props via the ESPN odds feed, and Bet365 via ESPN, pulled {PRICE_TIME}. Player-prop no-vig figures are approximate (see method notes).\n")
    # Phase 12
    j = r["joint"]; fav = h if r["fav"] == "H" else a
    W("## Phase 12: Same-game correlation (joint probabilities from the simulation)\n")
    W(f"- {fav} win + over 1.5 goals: **{pct(j['fav_win_and_o1.5'])}** (positively correlated; the simple product would be {pct((f['H'] if r['fav']=='H' else f['A'])*f['O1.5'])}).")
    W(f"- {fav} double chance + under 4.5: **{pct(j['fav_dc_and_u4.5'])}** (mildly negative; the simple product would be {pct((f['H'] + f['D'] if r['fav']=='H' else f['A']+f['D'])*(1-f['O4.5']))}).")
    W(f"- Over 1.5 + BTTS: **{pct(j['o1.5_and_btts'])}** (BTTS implies over 1.5, so the joint equals BTTS).")
    W(f"- Over 1.5 goals + over 7.5 corners: **{pct(j['o1.5_and_corners_o7.5'])}** (roughly independent in the sim).")
    W(f"- Positive pairs: a team to win with its striker to score (e.g. {th['props'][0]['name']} scores and {h} win: {pct(th['props'][0]['goal_and_win'])}). Negative pairs: under 2.5 with both strikers to score; a clean sheet with the opposing striker 1+ on target.\n")
    # Phase 13
    W("## Phase 13: Recommendations\n")
    W(f"**A. Executive summary:** Most likely result: **{h if f['H']>max(f['D'],f['A']) else (a if f['A']>f['D'] else 'Draw')}** ({h} {pct(f['H'])} / draw {pct(f['D'])} / {a} {pct(f['A'])}). Expected goals {lh:.2f}–{la:.2f}. Top scorelines: " + ", ".join(f"{s} ({pct(p)})" for p, s in f["cs"][:5]) + f". Most likely script: Scenario {'A' if A_ > max(B_, p0) else ('B' if B_ > p0 else 'C')}. Biggest uncertainty: see the model vs market gap above.\n")
    W("**B. Projections:** see the Phase 9 table (minutes, shots, shots on target, goals, assists, cards).\n")
    t1 = []
    def add(lab, p, hit=None):
        if p >= .70: t1.append((p, lab, hit))
    add(f"{h} or draw (1X)", f["H"]+f["D"]); add(f"{a} or draw (X2)", f["A"]+f["D"]); add("Over 0.5 goals", f["O0.5"]); add("Over 1.5 goals", f["O1.5"])
    add("Under 4.5 goals", 1-f["O4.5"]); add("Under 3.5 goals", 1-f["O3.5"]); add(f"{h} over 0.5 goals", f["H_O0.5"]); add(f"{a} over 0.5 goals", f["A_O0.5"])
    add(f"{h} DNB", f["H"]/(f["H"]+f["A"])); add(f"{a} DNB", f["A"]/(f["H"]+f["A"])); add("Over 2.5 goals", f["O2.5"]); add("BTTS yes", f["BTTS"])
    add(f"{h} over 1.5 goals", f["H_O1.5"]); add(f"{a} over 1.5 goals", f["A_O1.5"]); add(f"{h} win", f["H"]); add(f"{a} win", f["A"])
    if eid not in DATA_SUSPECT:
        for l in ("7.5", "8.5"):
            dcl = (dc or {}).get(l) or (dc or {}).get(float(l))
            if dcl and r["corners"][l] >= .65 and dcl["nv_over"] >= .65: add(f"Over {l} corners (model {pct(r['corners'][l])}, DK no-vig {pct(dcl['nv_over'])})", min(r["corners"][l], dcl["nv_over"]))
    add("Over 2.5 yellow cards", r["cards"]["2.5"])
    for t in (th, ta):
        for p in t["props"]:
            if p["p_start"] < .75: continue
            hz = p["hits"]
            add(f"{p['name']} 1+ shot", p["sh"]["0.5"], hz["sh1"]["season"] + " season, " + hz["sh1"]["l5"] + " last 5")
            add(f"{p['name']} 2+ shots", p["sh"]["1.5"], hz["sh2"]["season"] + " season, " + hz["sh2"]["l5"] + " last 5")
            add(f"{p['name']} 1+ shot on target", p["sot"]["0.5"], hz["sot1"]["season"] + " season, " + hz["sot1"]["l5"] + " last 5")
        if t["gk"] and t["gk"]["hits"]:
            add(f"{t['gk']['name']} 1+ save", t["gk_saves"]["0.5"], t["gk"]["hits"]["1"]["season"] + " season")
            add(f"{t['gk']['name']} 2+ saves", t["gk_saves"]["1.5"], t["gk"]["hits"]["2"]["season"] + " season")
    t1.sort(reverse=True)
    W("**C. Tier 1, Most likely (70%+), ranked by model probability:**\n\n| # | Selection | Model % | Fair odds | Worst acceptable (≥ +2% EV) | Historical hit rate |\n|---|---|---|---|---|---|")
    for i, (p, lab, hit) in enumerate(t1[:12], 1):
        W(f"| {i} | {lab} | {pct(p)} | {fo(p)} | {worst(p)} | {hit or 'n/a (team market)'} |")
    W("\n*High likelihood doesn't mean good value. Most of these are priced at 1.05–1.40.*\n")
    val.sort(reverse=True)
    W("**D. Tier 2, Value (model beats no-vig by 3+ points, real price):**\n")
    if val:
        for e, lab, p, d, nv, ev, hr_ in val[:6]:
            W(f"- {lab}: model {pct(p)} vs no-vig {pct(nv)} (+{100*e:.0f} pts), EV {ev:+.2f}{', season hit rate ' + hr_ if hr_ else ''}. **Minimum odds {worst(p)}.**")
    else:
        W("- **Pass.** Nothing clears the 3-point threshold.")
    W(f"\n**E. Tier 3, Traps:** {N_['traps']}\n")
    sc = sorted([(p["goal"], p["name"], t["team"], p) for t in (th, ta) for p in t["props"]], reverse=True)[:5]
    W("**F. Top 5 anytime goalscorers:**\n\n| Player | Team | Prob | Fair odds | Pens | Minutes risk | DK |\n|---|---|---|---|---|---|---|")
    for g, n, tm, p in sc:
        W(f"| {n} | {tm} | {pct(g)} | {fo(g)} | {'yes (judgment)' if p.get('pen') else 'no'} | {'high' if p['p_start'] < .7 else ('medium' if p['p_start'] < .85 else 'low')} ({pct(p['p_start'])} start) | {am(p['dk_any']) if p['dk_any'] else '-'} |")
    W(f"\n**G. Corners and cards:** " + ("pass on corners (data quality). " if eid in DATA_SUSPECT else f"total corners over 7.5 is {pct(r['corners']['7.5'])} model, " + (f"{pct(dc['7.5']['nv_over'])} DK no-vig. " if dc and '7.5' in dc else "")) + f"Yellows over 2.5 {pct(r['cards']['2.5'])}, over 3.5 {pct(r['cards']['3.5'])}.\n")
    # combos from Tier 1 (no unconfirmed-start players)
    teamlegs = [x for x in t1 if not any(pp["name"] in x[1] for t in (th, ta) for pp in t["props"])]
    W("**H. Combinations (same game, joint from the simulation where available):**\n")
    W(f"- **Conservative:** {fav} double chance + under 4.5 goals, joint **{pct(j['fav_dc_and_u4.5'])}**, fair odds {fo(j['fav_dc_and_u4.5'])}.")
    W(f"- **Balanced:** {fav} win + over 1.5 goals, joint **{pct(j['fav_win_and_o1.5'])}**, fair odds {fo(j['fav_win_and_o1.5'])}.")
    W(f"- **Aggressive:** {fav} win + over 7.5 corners, joint **{pct(j['fav_win_and_o7.5_cor'])}**, fair odds {fo(j['fav_win_and_o7.5_cor'])}." + (" (Corner leg is unreliable here; skip it.)" if eid in DATA_SUSPECT else ""))
    W("- Only bet a combination if the book's same-game price beats these fair odds.\n")
    picks = (t1[:3])
    W("**I. Final picks for this match:**\n")
    for p, lab, hit in picks:
        W(f"- **{lab}**: {pct(p)} model; historical: {hit or 'team market'}. Worst acceptable {worst(p)}.")
        slate_t1.append((p, f"{h}–{a}: {lab}", hit, worst(p)))
    for e, lab, p, d, nv, ev, hr_ in val[:2]:
        W(f"- **Value: {lab}**: {pct(p)} model vs {pct(nv)} no-vig. Minimum odds {worst(p)}.")
        slate_val.append((e, f"{h}–{a}: {lab}", p, d, nv, ev, hr_))
    W("")

open(OUT, "w").write("\n".join(md))
json.dump(dict(t1=slate_t1, val=slate_val), open(OUT + ".slate.json", "w"), default=str)
print("ok", len(md))
