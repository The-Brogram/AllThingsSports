# UCL model: independent rating -> market blend -> Dixon-Coles sim -> props.
import json, sys, math, random, unicodedata, re, datetime as dt, collections
import numpy as np

D = sys.argv[1]
OUT = sys.argv[2]
rng = np.random.default_rng(20261104)
N = 100_000

# ---------- judgment inputs (labelled as such in the report) ----------
# League strength in log-goal units vs an average UCL league-phase side.
Q = {"E0": .30, "SP1": .24, "D1": .20, "I1": .20, "F1": .12, "P1": .00, "N1": -.03, "T1": -.08,
     "B1": -.05, "G1": -.10, "UKR": -.15, "AUT": -.15, "CZE": -.15, "NOR": -.18, "SVK": -.30, "AZE": -.40}
BASE = 1.45          # goals per team, neutral venue, average UCL league-phase matchup
HOME, AWAY = 1.11, 0.90
RHO = -0.10          # Dixon-Coles low-score correction
W_MARKET = 0.6       # weight on the de-vigged market in the final blend (log space)
UCL_YC_TEAM = 1.85   # yellows per team per UCL match (judgment from recent seasons)

# Per-date inputs (REF, MATCHES, OUT_LIST, XI, PEN, PEN_SHARE, LINEUP_ADJ, TODAY) come from the slate file.
exec(open(sys.argv[3]).read())

def in_list(name, lst):
    n = norm(name)
    return any(norm(x) == n or norm(x) in n.split() or (len(norm(x).split()) > 1 and norm(x) in n) or norm(x) == n.split()[-1] for x in lst)

def norm(s):
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().strip()

def avail(team, player):
    for k, v in OUT_LIST.get(team, {}).items():
        a, b = norm(k), norm(player)
        if a == b or (len(a.split()) == 1 and a in b.split()) or (a.split()[-1] == b.split()[-1] and a.split()[0][0] == b.split()[0][0]):
            return v
    return 1.0

# ---------- data ----------
ratings = json.load(open(f"{D}/ratings.json"))
tg = json.load(open(f"{D}/teamgames.json"))
pl = json.load(open(f"{D}/players.json"))
dk = json.load(open(f"{D}/dkprops.json"))
sb = json.load(open(f"{D}/sb.json"))
f = lambda x: float(x) if x not in (None, "") else 0.0
def wt(date):
    return 0.5 ** ((TODAY - dt.date.fromisoformat(date)).days / 60)
def pxg(sh, sot):
    return 0.062 * max(sh - sot, 0) + 0.200 * sot

# team game rows joined to opponent
by_ev = collections.defaultdict(list)
for r in tg: by_ev[r["event"]].append(r)
TG = collections.defaultdict(list)
for ev, rs in by_ev.items():
    if len(rs) != 2 or any("totalShots" not in r for r in rs): continue   # some feeds lack team box stats
    for a, b in ((rs[0], rs[1]), (rs[1], rs[0])):
        TG[a["team"]].append(dict(date=a["date"], league=a["league"], ha=a["ha"], gf=f(a["gf"]), ga=f(a["ga"]),
            sh=f(a["totalShots"]), sot=f(a["shotsOnTarget"]), sha=f(b["totalShots"]), sota=f(b["shotsOnTarget"]),
            cor=f(a["wonCorners"]), cora=f(b["wonCorners"]), yc=f(a["yellowCards"]), yca=f(b["yellowCards"]),
            fouls=f(a["foulsCommitted"]), poss=f(a["possessionPct"]), opp=b["team"], ev=ev))

def is_cup(league):
    """Cups, super cups and friendlies-style trophies (not leagues like the Turkish Super Lig)."""
    l = (league or "").lower()
    return "uefa" in l or "cup" in l or "gamper" in l or "trophee" in l

def team_profile(t):
    g = TG[t]
    W = sum(wt(x["date"]) for x in g)
    m = {k: sum(wt(x["date"]) * x[k] for x in g) / W for k in ("gf","ga","sh","sot","sha","sota","cor","cora","yc","yca","fouls","poss")}
    m["pxg"] = pxg(m["sh"], m["sot"]); m["pxga"] = pxg(m["sha"], m["sota"])
    ucl = [x for x in g if x["league"] == "UEFA Champions League"]
    m["ucl"] = [(x["date"], x["opp"], x["ha"], int(x["gf"]), int(x["ga"]), int(x["sh"]), int(x["sot"]), int(x["sha"]), int(x["sota"]), round(pxg(x["sh"],x["sot"]),2), round(pxg(x["sha"],x["sota"]),2)) for x in sorted(ucl, key=lambda x: x["date"])]
    m["n"] = len(g)
    last = sorted(g, key=lambda x: x["date"])
    m["last_date"] = last[-1]["date"]; m["rest"] = (TODAY - dt.date.fromisoformat(last[-1]["date"])).days
    def form(rows):
        w = sum(1 for x in rows if x["gf"] > x["ga"]); d_ = sum(1 for x in rows if x["gf"] == x["ga"])
        return f"{w}-{d_}-{len(rows)-w-d_} (GF {int(sum(x['gf'] for x in rows))}, GA {int(sum(x['ga'] for x in rows))})"
    m["form5"] = form(last[-5:]); m["form10"] = form(last[-10:])
    dom = [x for x in g if not is_cup(x["league"])]
    m["form_dom"] = form(dom); m["form_ucl"] = form(ucl)
    m["form_home"] = form([x for x in g if x["ha"] == "home"]); m["form_away"] = form([x for x in g if x["ha"] == "away"])
    return m

# ---------- independent team strength ----------
def log_rating(t_espn, fdname, L, prof):
    """attack/defence in log-goal units on the UCL scale."""
    if fdname:  # domestic opponent-adjusted xG (football-data.co.uk)
        r = ratings[fdname]
        k = r["n"] / (r["n"] + 4)  # shrink small samples toward league average
        a = k * math.log(r["att"]) + Q[L]
        d = k * math.log(r["de"]) - Q[L]
        src = f"domestic opp-adj xG, n={r['n']}"
    else:       # shots-based xG proxy from ESPN box scores (all competitive games)
        g = [x for x in TG[t_espn] if "UEFA" not in x["league"]]
        if len(g) >= 4:
            W = sum(wt(x["date"]) for x in g)
            fx = sum(wt(x["date"]) * pxg(x["sh"], x["sot"]) for x in g) / W
            ax = sum(wt(x["date"]) * pxg(x["sha"], x["sota"]) for x in g) / W
            k = len(g) / (len(g) + 6)
            a = k * math.log(fx / 1.35) + Q[L]; d = k * math.log(ax / 1.35) - Q[L]
            src = f"domestic shots-proxy xG, n={len(g)} (not opp-adjusted)"
        else:
            a, d, src = Q[L], -Q[L], "league prior only"
    # UCL games this season (proxy xG), weight 25%, vs a neutral baseline
    u = [x for x in TG[t_espn] if x["league"] == "UEFA Champions League"]
    if u:
        ua = math.log(np.mean([pxg(x["sh"], x["sot"]) for x in u]) / BASE)
        ud = math.log(np.mean([pxg(x["sha"], x["sota"]) for x in u]) / BASE)
        wu = min(0.25, 0.08 * len(u))
        a = (1 - wu) * a + wu * ua; d = (1 - wu) * d + wu * ud
        src += f" + UCL proxy xG (n={len(u)}, w={wu:.2f})"
    return a, d, src

def lineup_adj(team):
    """Judgment: attack/defence multipliers for confirmed absences (documented in report)."""
    return LINEUP_ADJ.get(team, (1.0, 1.0))

# ---------- Dixon-Coles ----------
MAXG = 11
def dc_pmf(lh, la, rho=RHO):
    i = np.arange(MAXG)
    ph = np.exp(-lh) * lh ** i / np.array([math.factorial(k) for k in i])
    pa = np.exp(-la) * la ** i / np.array([math.factorial(k) for k in i])
    M = np.outer(ph, pa)
    M[0,0] *= 1 - lh*la*rho; M[0,1] *= 1 + lh*rho; M[1,0] *= 1 + la*rho; M[1,1] *= 1 - rho
    return M / M.sum()

def markets(M):
    i = np.arange(MAXG); H, A = np.meshgrid(i, i, indexing="ij"); T = H + A; Dm = H - A
    p = lambda mask: float(M[mask].sum())
    out = dict(H=p(Dm>0), D=p(Dm==0), A=p(Dm<0), BTTS=p((H>0)&(A>0)))
    for l in (0.5,1.5,2.5,3.5,4.5): out[f"O{l}"] = p(T>l)
    for l in (0.5,1.5,2.5): out[f"H_O{l}"] = p(H>l); out[f"A_O{l}"] = p(A>l)
    out["margin"] = {k: p(Dm==k) for k in range(-4,5)}
    flat = sorted(((float(M[h,a]), f"{h}-{a}") for h in range(7) for a in range(7)), reverse=True)
    out["cs"] = flat[:8]
    out["xH"] = float((M*H).sum()); out["xA"] = float((M*A).sum())
    return out

def ah(M, line, side="H"):
    """Asian handicap on home (side H) or away: returns (win, push, loss) incl. quarter lines as halves."""
    i = np.arange(MAXG); H, A = np.meshgrid(i, i, indexing="ij"); Dm = (H - A) if side == "H" else (A - H)
    def whole(l):
        x = Dm + l
        return float(M[x>0].sum()), float(M[x==0].sum()), float(M[x<0].sum())
    if abs(line*4 - round(line*4)) < 1e-9 and abs(line*2 - round(line*2)) > 1e-9:  # quarter line
        a, b = whole(line-0.25), whole(line+0.25)
        return tuple((x+y)/2 for x, y in zip(a, b))
    return whole(line)

def fit_market(pH, pD, pA, tot_line, p_over):
    """Find (lh, la) whose DC pmf best matches no-vig 1X2 and total."""
    best = None
    for lh in np.arange(0.3, 3.6, 0.025):
        for la in np.arange(0.2, 3.2, 0.025):
            m = markets(dc_pmf(lh, la))
            e = (m["H"]-pH)**2 + (m["A"]-pA)**2 + (m["D"]-pD)**2
            if tot_line is not None:
                e += (m[f"O{tot_line}"] - p_over)**2 if f"O{tot_line}" in m else 0
            if best is None or e < best[0]: best = (e, lh, la)
    return best[1], best[2]

def dec(american):
    a = float(str(american).replace("+", ""))
    return 1 + (a/100 if a > 0 else 100/abs(a))
def frac(s):
    n, d_ = s.split("/"); return 1 + float(n)/float(d_)

# ---------- player model ----------
def minutes(p):
    clocks = [c for sub, c in p.get("plays") or [] if sub]
    def mm(c):
        m = re.match(r"(\d+)'(?:\+(\d+))?", c or ""); return int(m.group(1)) if m else None
    if p["starter"]:
        if p["subout"] and clocks:
            v = mm(clocks[-1]); return v if v else 70
        return 90
    if p["subin"]:
        v = mm(clocks[0]) if clocks else None
        return max(90 - v, 5) if v else 20
    return 0

PRIOR = {"F": dict(sh=2.6, sot=.95, fo=1.2, yc=.12, ast=.12), "M": dict(sh=1.3, sot=.42, fo=1.3, yc=.17, ast=.13),
         "D": dict(sh=.65, sot=.18, fo=1.1, yc=.18, ast=.06), "G": dict(sh=0, sot=0, fo=.05, yc=.03, ast=0)}
def players_for(team):
    rows = [r for r in pl if r["team"] == team]
    games = sorted({r["event"]: r["date"] for r in rows}.items(), key=lambda x: x[1])
    evs = [g for g, _ in games]
    by = collections.defaultdict(list)
    for r in rows:
        r = dict(r); r["min"] = minutes(r); by[r["player"]].append(r)
    out = []
    last5 = set(evs[-5:]); last10 = set(evs[-10:])
    for name, rs in by.items():
        played = [r for r in rs if r["min"] > 0]
        if not played: continue
        raw = collections.Counter(r["pos"] for r in rs if r["pos"] not in (None, "SUB")).most_common(1)
        raw = raw[0][0] if raw else "M"
        pos = "G" if raw == "G" else "D" if raw.startswith("CD") or raw in ("LB", "RB", "SW") else "F" if raw.startswith("CF") or raw in ("F", "LF", "RF") else "M"
        W = sum(wt(r["date"]) * r["min"] for r in played) / 90
        def rate(k, pk, pm=270/90):
            num = sum(wt(r["date"]) * f(r.get(k)) for r in played)
            return (num + PRIOR[pos][pk] * pm) / (W + pm)
        sh90, sot90 = rate("totalShots", "sh"), rate("shotsOnTarget", "sot")
        fo90, yc90, ast90 = rate("foulsCommitted", "fo"), rate("yellowCards", "yc"), rate("goalAssists", "ast")
        recent = [r for r in rs if r["event"] in last5]
        core = [g for g in evs if any(r["event"] == g and (not is_cup(r["league"]) or r["league"].startswith("UEFA Champions League")) for r in rows)][-6:]
        rc = [r for r in rs if r["event"] in core]
        starts_core = sum(1 for r in rc if r["starter"])
        starts_all = [r for r in rs if r["starter"]]
        min_start = np.mean([r["min"] for r in starts_all]) if starts_all else 70
        subs = [r for r in rs if r["subin"] and not r["starter"]]
        min_sub = np.mean([r["min"] for r in subs]) if subs else 20
        av = avail(team, name)
        p_start = av * min(.95, (starts_core + 0.3) / (len(core) + 0.6))
        if team in XI:
            # a full predicted XI also demotes everyone not in it; a partial one only promotes the names given
            p_start = av * .9 if in_list(name, XI[team]) else (min(p_start, .35) if len(XI[team]) >= 10 else p_start)
        p_sub = av * (1 - p_start / max(av, 1e-9)) * min(1, len([r for r in recent if r["subin"] and not r["starter"]]) / 3)
        exp_min = p_start * min_start + p_sub * min_sub
        tot_g = sum(f(r.get("totalGoals")) for r in played); tot_sh = sum(f(r.get("totalShots")) for r in played)
        acc = (sum(f(r.get("shotsOnTarget")) for r in played) + .35*6) / (tot_sh + 6) if tot_sh else .35
        # hit-rate sample: starts with 60+ minutes
        s60 = [r for r in rs if r["starter"] and r["min"] >= 60]
        def hr(sample, k, n):
            return f"{sum(1 for r in sample if f(r.get(k)) >= n)}/{len(sample)}"
        def hits(k, n):
            s = sorted(s60, key=lambda r: r["date"])
            return dict(season=hr(s, k, n), l10=hr(s[-10:], k, n), l5=hr(s[-5:], k, n),
                        ucl=hr([r for r in s if r["league"] == "UEFA Champions League"], k, n))
        gk_saves = None
        if pos == "G":
            gs = [r for r in played if r["min"] >= 60]
            gk_saves = dict(sv90=(sum(f(r.get("saves")) for r in gs) + 2.8*3) / (len(gs) + 3),
                            faced90=(sum(f(r.get("shotsFaced")) for r in gs) + 4*3) / (len(gs) + 3),
                            hits={n: hits("saves", n) for n in (1, 2, 3, 4)})
        out.append(dict(name=name, pos=pos, av=av, p_start=round(p_start, 2), exp_min=round(exp_min, 1),
            sh90=sh90, sot90=sot90, fo90=fo90, yc90=yc90, ast90=ast90, acc=acc, xg90=pxg(sh90, sot90),
            goals=int(tot_g), shots=int(tot_sh), apps=len(played), starts=len(starts_all), mins=int(sum(r["min"] for r in played)),
            yellows=int(sum(f(r.get("yellowCards")) for r in played)), assists=int(sum(f(r.get("goalAssists")) for r in played)),
            hits=dict(sh1=hits("totalShots",1), sh2=hits("totalShots",2), sh3=hits("totalShots",3),
                      sot1=hits("shotsOnTarget",1), sot2=hits("shotsOnTarget",2), g1=hits("totalGoals",1),
                      yc=hits("yellowCards",1), fo1=hits("foulsCommitted",1), fo2=hits("foulsCommitted",2)),
            gk=gk_saves))
    return out

# ---------- DK prop helpers ----------
def dk_one_way(event, player, typ, target=None):
    for x in dk:
        if x["event"] == event and x["type"] == typ and norm(x["player"]) == norm(player) and (target is None or x["target"] == target):
            return x["over"]
    return None
def dk_two_way(event, typ, team=None):
    """Two-way lines arrive without side labels: assign over/under so over prices rise with the line."""
    xs = [x for x in dk if x["event"] == event and x["type"] == typ and (team is None or x["team"] == team) and x["target"]]
    by = collections.defaultdict(list)
    for x in xs: by[x["target"]].append(x["over"])
    lines = sorted(t for t, v in by.items() if len(v) == 2)
    if not lines: return {}
    best = None
    for mask in range(2 ** len(lines)):
        ov = [by[t][(mask >> i) & 1] for i, t in enumerate(lines)]
        un = [by[t][1 - ((mask >> i) & 1)] for i, t in enumerate(lines)]
        bad = sum(1 for a, b in zip(ov, ov[1:]) if b < a) + sum(1 for a, b in zip(un, un[1:]) if b > a)
        if best is None or bad < best[0]: best = (bad, ov, un)
    res = {}
    for t, o, u in zip(lines, best[1], best[2]):
        po, pu = 1/o, 1/u; res[t] = dict(over=o, under=u, nv_over=po/(po+pu))
    return res

ONE_WAY_MARGIN = 1.08   # judgment: assumed overround on one-way DK player props when de-vigging

def run():
    events = {e["id"]: e for e in sb["events"]}
    results = []
    for (eid, home, away, fh, fa, Lh, La, neutral, ref, ko) in MATCHES:
        e = events[eid]; c = e["competitions"][0]; o = c["odds"][0]
        ph_, pa_ = team_profile(home), team_profile(away)
        ah_, dh_, srch = log_rating(home, fh, Lh, ph_)
        aa_, da_, srca = log_rating(away, fa, La, pa_)
        jh, ja = lineup_adj(home), lineup_adj(away)
        hf, af = (1.0, 1.0) if neutral else (HOME, AWAY)
        lh_m = BASE * math.exp(ah_ + da_) * hf * jh[0] * ja[1]
        la_m = BASE * math.exp(aa_ + dh_) * af * ja[0] * jh[1]
        # market: DK close + Bet365, de-vigged and averaged
        ml = o["moneyline"]
        dkp = [dec(ml["home"]["close"]["odds"]), dec(ml["draw"]["close"]["odds"]), dec(ml["away"]["close"]["odds"])]
        inv = [1/x for x in dkp]; s = sum(inv); dk_nv = [x/s for x in inv]
        tl = float(o["total"]["over"]["close"]["line"][1:])
        tov, tun = dec(o["total"]["over"]["close"]["odds"]), dec(o["total"]["under"]["close"]["odds"])
        dk_over = (1/tov)/((1/tov)+(1/tun))
        b = json.load(open(f"{D}/ev/{eid}.b365.json")).get("bettingOdds", {}).get("teamOdds", {})
        try:
            bp = [frac(b["preMatchFullTimeResultHome"]["value"]), frac(b["preMatchFullTimeResultDraw"]["value"]), frac(b["preMatchFullTimeResultAway"]["value"])]
            inv = [1/x for x in bp]; s2 = sum(inv); b_nv = [x/s2 for x in inv]
        except KeyError:
            bp, b_nv = None, dk_nv
        mk_nv = [(x+y)/2 for x, y in zip(dk_nv, b_nv)]
        lh_k, la_k = fit_market(*mk_nv, tl, dk_over)
        lh = math.exp((1-W_MARKET)*math.log(lh_m) + W_MARKET*math.log(lh_k))
        la = math.exp((1-W_MARKET)*math.log(la_m) + W_MARKET*math.log(la_k))
        M_model, M_mkt, M = dc_pmf(lh_m, la_m), dc_pmf(lh_k, la_k), dc_pmf(lh, la)
        mm, mk, mf = markets(M_model), markets(M_mkt), markets(M)
        # half markets: ~45% of goals in the 1st half
        M1 = dc_pmf(lh*.45, la*.45, RHO*.5); M2 = dc_pmf(lh*.55, la*.55, RHO*.5)
        h1, h2 = markets(M1), markets(M2)
        # sensitivity: +-10% on each lambda
        sens = {k: markets(dc_pmf(lh*a, la*b_))["H"] for k, (a, b_) in {"home+10%": (1.1, 1), "away+10%": (1, 1.1), "both-10%": (.9, .9)}.items()}
        sens_tot = {k: markets(dc_pmf(lh*a, la*b_))["O2.5"] for k, (a, b_) in {"both+10%": (1.1, 1.1), "both-10%": (.9, .9)}.items()}

        # ---------- simulation ----------
        flat = M.flatten(); idx = rng.choice(len(flat), size=N, p=flat / flat.sum())
        HG, AG = idx // MAXG, idx % MAXG
        sim = dict(H=float(np.mean(HG > AG)), D=float(np.mean(HG == AG)), A=float(np.mean(HG < AG)),
                   O25=float(np.mean(HG + AG > 2.5)), BTTS=float(np.mean((HG > 0) & (AG > 0))))
        def nb(mean, k):  # negative binomial with dispersion k
            mean = np.maximum(mean, 1e-6); return rng.poisson(rng.gamma(k, mean / k))
        team_out = {}
        for side, team, lam, prof, oprof, G, OG, L, oL in (("home", home, lh, ph_, pa_, HG, AG, Lh, La), ("away", away, la, pa_, ph_, AG, HG, La, Lh)):
            # shots scale with expected goals relative to the team's own season baseline, and with realised goals
            base_pxg = max(prof["pxg"], .4)
            mult = float(np.clip(lam / base_pxg, .45, 1.7))
            gs = ((G + 1) / (lam + 1)) ** .35; gs = gs / gs.mean()
            trail = np.clip(OG - G, -2, 2)
            team_sh = nb(prof["sh"] * mult * gs * (1 + .06 * trail), 12)
            team_sot = np.maximum(rng.binomial(team_sh, min(.6, prof["sot"] / max(prof["sh"], 1))), G)
            cor_mean = .5 * (prof["cor"] + oprof["cora"]) * (mult ** .5) * (1 + .09 * trail)
            cor = nb(cor_mean, 8)
            yc_mean = (.5 * (prof["yc"] + oprof["yca"]) * .6 + UCL_YC_TEAM * .4) * REF[ref] * (1 + .05 * np.clip(-trail, -2, 2) * -1)
            ycs = nb(yc_mean, 10)
            # players
            plist = [p for p in players_for(team) if p["exp_min"] > 3]
            for p in plist:
                p["share"] = p["xg90"] * p["exp_min"] / 90
            tot_share = sum(p["share"] for p in plist)
            taker = PEN.get(team)
            for p in plist:
                p["gshare"] = (.96 - PEN_SHARE) * p["share"] / tot_share  # 4% own goals/unlisted
                if taker and in_list(p["name"], [taker]):
                    p["gshare"] += PEN_SHARE * p["exp_min"] / 90 / max(p["p_start"], .01) * p["p_start"]
                    p["pen"] = True
            probs = np.array([p["gshare"] for p in plist] + [1 - sum(p["gshare"] for p in plist)])
            scorer = np.zeros((len(plist) + 1, N), dtype=np.int16)
            maxg = int(G.max())
            for g in range(1, maxg + 1):
                has = G >= g
                pick = rng.choice(len(probs), size=int(has.sum()), p=probs)
                scorer[pick, np.where(has)[0]] += 1
            props = []
            for k, p in enumerate(plist):
                fm = p["exp_min"] / 90
                sh = nb(p["sh90"] * fm * mult * gs * (1 + .06 * trail), 3)
                sot = rng.binomial(sh, min(.7, p["acc"]))
                gl = scorer[k]
                sot = np.maximum(sot, gl); sh = np.maximum(sh, sot)
                ast_lam = p["ast90"] * fm * mult
                card = rng.random(N) < 1 - np.exp(-p["yc90"] * fm * REF[ref] * (yc_mean / max(prof["yc"], .8)) ** .5)
                fo = nb(p["fo90"] * fm * REF[ref] ** .3, 4)
                d = dict(name=p["name"], pos=p["pos"], p_start=p["p_start"], exp_min=p["exp_min"], av=p["av"],
                         exp_sh=float(sh.mean()), exp_sot=float(sot.mean()), exp_xg=float(gl.mean()), exp_xa=ast_lam,
                         goal=float(np.mean(gl > 0)), g2=float(np.mean(gl > 1)), ast=1 - math.exp(-ast_lam),
                         card=float(card.mean()), sh={l: float(np.mean(sh > l)) for l in (.5, 1.5, 2.5, 3.5)},
                         sot={l: float(np.mean(sot > l)) for l in (.5, 1.5, 2.5)}, fo={l: float(np.mean(fo > l)) for l in (.5, 1.5)},
                         hits=p["hits"], season=dict(apps=p["apps"], starts=p["starts"], mins=p["mins"], goals=p["goals"], shots=p["shots"],
                                                     sh90=round(p["sh90"], 2), sot90=round(p["sot90"], 2), xg90=round(p["xg90"], 2),
                                                     fo90=round(p["fo90"], 2), yc=p["yellows"], ast=p["assists"]),
                         # joint with team result
                         pen=bool(p.get("pen")), goal_and_win=float(np.mean((gl > 0) & (G > OG))), _gl=None)
                # market comparison
                d["dk_any"] = dk_one_way(eid, p["name"], "Anytime Goalscorer")
                d["dk_sh"] = {t: dk_one_way(eid, p["name"], "Shots Milestones", t) for t in (1., 2., 3., 4.)}
                d["dk_sot"] = {t: dk_one_way(eid, p["name"], "Shots on Target Milestones", t) for t in (1., 2.)}
                d["dk_card"] = dk_one_way(eid, p["name"], "To Receive a Card")
                d["dk_fo"] = {t: dk_one_way(eid, p["name"], "Fouls Committed Milestones", t) for t in (1., 2.)}
                if p["gk"]:
                    sv = np.maximum(nb(oprof["sot"] * float(np.clip(( (lh if side=='away' else la) / max(oprof['pxg'], .4)), .45, 1.7)), 10) - OG, 0) if False else None
                props.append(d)
            # goalkeeper saves: opponent SOT minus goals conceded
            opp_mult = float(np.clip(((la if side == "home" else lh)) / max(oprof["pxg"], .4), .45, 1.7))
            ogs = ((OG + 1) / ((la if side == "home" else lh) + 1)) ** .35; ogs = ogs / ogs.mean()
            opp_sh = nb(oprof["sh"] * opp_mult * ogs, 12)
            opp_sot = np.maximum(rng.binomial(opp_sh, min(.6, oprof["sot"] / max(oprof["sh"], 1))), OG)
            saves = opp_sot - OG
            gks = sorted([p for p in players_for(team) if p["pos"] == "G" and p["av"] > 0], key=lambda p: -p["p_start"])
            gk = gks[0] if gks else None
            if team in XI:
                gx = [p for p in gks if in_list(p["name"], XI[team])]
                gk = gx[0] if gx else gk
            team_out[side] = dict(team=team, lam=lam, mult=mult, exp_sh=float(team_sh.mean()), exp_sot=float(team_sot.mean()),
                exp_cor=float(cor.mean()), exp_yc=float(ycs.mean()), cor=cor, ycs=ycs, saves=saves,
                gk=dict(name=gk["name"], p_start=gk["p_start"], hits=gk["gk"]["hits"] if gk and gk["gk"] else None,
                        sv90=gk["gk"]["sv90"] if gk and gk["gk"] else None) if gk else None,
                gk_saves={l: float(np.mean(saves > l)) for l in (.5, 1.5, 2.5, 3.5, 4.5)}, exp_saves=float(saves.mean()),
                pen_taker=PEN.get(team), props=sorted(props, key=lambda d: -d["exp_xg"]), profile={k: v for k, v in prof.items()})
        Ct = team_out["home"]["cor"] + team_out["away"]["cor"]
        Yt = team_out["home"]["ycs"] + team_out["away"]["ycs"]
        corners = {l: float(np.mean(Ct > l)) for l in (7.5, 8.5, 9.5, 10.5, 11.5)}
        cards = {l: float(np.mean(Yt > l)) for l in (2.5, 3.5, 4.5, 5.5)}
        team_cor = {s: {l: float(np.mean(team_out[s]["cor"] > l)) for l in (2.5, 3.5, 4.5, 5.5, 6.5)} for s in ("home", "away")}
        # joint probabilities for combos
        fav = "H" if mf["H"] >= mf["A"] else "A"
        joint = {
          "fav_dc_and_u4.5": float(np.mean(((HG >= AG) if fav == "H" else (AG >= HG)) & (HG + AG < 4.5))),
          "fav_win_and_o1.5": float(np.mean(((HG > AG) if fav == "H" else (AG > HG)) & (HG + AG > 1.5))),
          "o1.5_and_btts": float(np.mean((HG + AG > 1.5) & (HG > 0) & (AG > 0))),
          "u3.5_and_dc_fav": float(np.mean(((HG >= AG) if fav == "H" else (AG >= HG)) & (HG + AG < 3.5))),
          "o1.5_and_corners_o7.5": float(np.mean((HG + AG > 1.5) & (Ct > 7.5))),
          "fav_win_and_o7.5_cor": float(np.mean(((HG > AG) if fav == "H" else (AG > HG)) & (Ct > 7.5))),
        }
        for s in ("home", "away"):
            for k in ("cor", "ycs", "saves"): team_out[s].pop(k)
        results.append(dict(eid=eid, home=home, away=away, ko=ko, venue=c["venue"]["fullName"], neutral=neutral, ref=ref, ref_factor=REF[ref],
            src_home=srch, src_away=srca, rating=dict(home=(ah_, dh_), away=(aa_, da_)), lineup_adj=dict(home=jh, away=ja),
            lam_model=(lh_m, la_m), lam_mkt=(lh_k, la_k), lam=(lh, la),
            dk=dict(ml=[ml["home"]["close"]["odds"], ml["draw"]["close"]["odds"], ml["away"]["close"]["odds"]],
                    ml_open=[ml["home"]["open"]["odds"], ml["draw"]["open"]["odds"], ml["away"]["open"]["odds"]],
                    nv=dk_nv, total=(tl, o["total"]["over"]["close"]["odds"], o["total"]["under"]["close"]["odds"]), nv_over=dk_over,
                    spread=(o["pointSpread"]["home"]["close"]["line"], o["pointSpread"]["home"]["close"]["odds"], o["pointSpread"]["away"]["close"]["line"], o["pointSpread"]["away"]["close"]["odds"])),
            b365=dict(dec=bp, nv=b_nv, raw={k: v["value"] for k, v in b.items()}), mkt_nv=mk_nv,
            model=mm, market=mk, final=mf, h1=h1, h2=h2, sim=sim, sens=sens, sens_tot=sens_tot,
            ah={l: ah(M, l, "H") for l in (-1.5, -1.25, -1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1, 1.5)},
            corners=corners, cards=cards, team_cor=team_cor, joint=joint, fav=fav,
            dk_corners=dk_two_way(eid, "Total Corners"), dk_tt_home=dk_two_way(eid, "Team Total Goals", None),
            teams=team_out))
        print(f"{home:20} {lh_m:.2f}-{la_m:.2f} model | {lh_k:.2f}-{la_k:.2f} mkt | {lh:.2f}-{la:.2f} final  H{mf['H']:.2f} D{mf['D']:.2f} A{mf['A']:.2f} O2.5 {mf['O2.5']:.2f}  [{srch} | {srca}]", flush=True)
    json.dump(results, open(OUT, "w"), default=lambda x: float(x) if isinstance(x, (np.floating, np.integer)) else str(x))

run()
