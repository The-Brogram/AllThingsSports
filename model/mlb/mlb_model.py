"""MLB game simulation, centred on the DraftKings price (Josh, 2026-12-30: market-centred, briefs/mlb/decisions.md).

How it works:
- The market's no-vig moneyline and its total are turned into two run rates (home and away runs per 9 innings). fit() finds the
  rates whose simulated games reproduce the market's win chance and over chance, so those two numbers ARE the market's.
- sim() plays each game half-inning by half-inning:
  - runs in a half-inning follow a gamma-Poisson (negative binomial) spread fitted to 2022-23 line scores (73% of half-innings
    are scoreless, and big innings are more common than a plain Poisson allows);
  - the home team skips the bottom of the 9th when it leads, and a walk-off ends the game: most walk-offs win by exactly one run
    (87% of them in 2021-23), which is why a home favourite covers -1.5 less often than an away favourite;
  - extra innings: the regular season puts a runner on second (more runs per half-inning, fewer scoreless ones); the postseason
    does not. Still tied after 15 innings: a coin flip (has not happened in the data).
- From that one set of games come the run line, team totals, first five innings (moneyline with the tie, total) and the chance of
  extra innings. The research study found nothing that beats the closing moneyline or total (briefs/mlb/research.md), so the
  model never moves them.
"""
import numpy as np

# Fitted in backtest_mlb.py on 2022-23 and checked on 2024-26 (2021 left out: its seven-inning doubleheaders).
P = dict(k=0.40,        # gamma shape for runs in a half-inning (lower = lumpier innings)
         kx=1.75,       # same for a regular-season extra inning with the runner on second
         xmult=2.6,     # runs in such an extra inning, relative to a normal half-inning
         wo_extra=0.20) # share of walk-offs that keep the runs scored past the winning run (a walk-off homer with men on)
MAXINN = 15


def implied(a):
    a = float(a)
    return 100 / (a + 100) if a > 0 else -a / (-a + 100)


def novig(a, b):
    pa, pb = implied(a), implied(b)
    return pa / (pa + pb)


class Draws:
    """Fixed random numbers for one game (common random numbers), so fit() moves smoothly as the rates change."""

    def __init__(self, n, seed, p=P):
        r = np.random.default_rng(seed)
        self.n = n
        self.g = r.gamma(p["k"], 1 / p["k"], (MAXINN, 2, n))     # inning strength, mean 1
        self.gx = r.gamma(p["kx"], 1 / p["kx"], (MAXINN, 2, n))  # same for a ghost-runner extra inning
        self.u = r.random((MAXINN, 2, n))                        # for the Poisson draw
        self.wo = r.random(n)
        self.coin = r.random(n)


def _pois(lam, u, kmax=20):
    """Inverse-CDF Poisson draw for arrays lam and u (same shape)."""
    k = np.zeros(lam.shape, int)
    pmf = np.exp(-lam)
    cdf = pmf.copy()
    for i in range(1, kmax):
        m = u > cdf
        if not m.any():
            break
        k += m
        pmf = pmf * lam / i
        cdf = cdf + pmf
    return k


def sim(lh, la, d, post=False, p=P):
    """Play d.n games. lh, la = home and away runs per 9 innings in a normal inning. Returns a dict of arrays."""
    n = d.n
    h = np.zeros(n, int)
    a = np.zeros(n, int)
    live = np.ones(n, bool)
    inn = np.full(n, 9)
    f5h = f5a = None
    for i in range(MAXINN):
        extra = i >= 9
        ghost = extra and not post
        g = d.gx[i] if ghost else d.g[i]
        m = (p["xmult"] if ghost else 1.0) / 9
        ra = _pois(la * m * g[0], d.u[i, 0])
        a = a + np.where(live, ra, 0)
        # bottom half: skipped in the 9th or later if home already leads; a walk-off stops at the winning run
        play = live & ~((i >= 8) & (h > a))
        rh = _pois(lh * m * g[1], d.u[i, 1])
        if i >= 8:
            need = a - h + 1
            walk = play & (rh >= need) & (need > 0)
            rh = np.where(walk & (d.wo >= p["wo_extra"]), need, rh)
        h = h + np.where(play, rh, 0)
        if i == 4:
            f5h, f5a = h.copy(), a.copy()
        if i >= 8:
            done = live & (h != a)
            inn = np.where(done & live, i + 1, inn)
            live = live & (h == a)
            if not live.any():
                break
    tie = live  # still tied after MAXINN: coin flip, one run to the winner
    h = h + (tie & (d.coin < 0.5))
    a = a + (tie & (d.coin >= 0.5))
    return dict(h=h, a=a, inn=inn, f5h=f5h, f5a=f5a)


def over(tot, line):
    """Chance of over the line with pushes removed (as DraftKings settles a whole-number total)."""
    o, u = (tot > line).mean(), (tot < line).mean()
    return o / (o + u) if o + u else 0.5


def fit(ph, po, ou, post=False, n=8000, seed=7, p=P, iters=12):
    """Run rates whose simulated games match the market's home win chance ph and over chance po on total ou."""
    d = Draws(n, seed, p)
    tot = ou if ou else 8.5
    po = po if po is not None else 0.5
    x = np.array([np.log(tot / 2 * 1.03), np.log(tot / 2 * 0.97)])  # log rates (home, away)

    def f(x):
        s = sim(np.exp(x[0]), np.exp(x[1]), d, post, p)
        return np.array([(s["h"] > s["a"]).mean() - ph, over(s["h"] + s["a"], tot) - po]), s

    for _ in range(iters):
        r, s = f(x)
        if np.abs(r).max() < 0.002:
            break
        e = 0.04
        J = np.column_stack([(f(x + np.array([e, 0]))[0] - r) / e, (f(x + np.array([0, e]))[0] - r) / e])
        try:
            step = np.linalg.solve(J, r)
        except np.linalg.LinAlgError:
            break
        x = x - np.clip(step, -0.4, 0.4)
    r, s = f(x)
    return np.exp(x[0]), np.exp(x[1]), s


def markets(s, ou=None, rl_home=-1.5):
    """Everything the page shows, from one simulated set of games."""
    h, a = s["h"], s["a"]
    tot = h + a
    m = h - a
    out = dict(ph=float((m > 0).mean()), po=float(over(tot, ou)) if ou else None,
               rl_home=float((m > -rl_home).mean()),   # home covers its run line (-1.5: wins by 2+; +1.5: loses by 1 at most or wins)
               xinn=float((s["inn"] > 9).mean()), exp_h=float(h.mean()), exp_a=float(a.mean()),
               f5=dict(h=float((s["f5h"] > s["f5a"]).mean()), tie=float((s["f5h"] == s["f5a"]).mean()), a=float((s["f5h"] < s["f5a"]).mean()),
                       exp=float((s["f5h"] + s["f5a"]).mean()),
                       o45=float(over(s["f5h"] + s["f5a"], 4.5))),
               tt_h={x: float((h > x).mean()) for x in (2.5, 3.5, 4.5, 5.5)}, tt_a={x: float((a > x).mean()) for x in (2.5, 3.5, 4.5, 5.5)})
    sc = {}
    for x, y in zip(h.tolist(), a.tolist()):
        sc[(x, y)] = sc.get((x, y), 0) + 1
    out["scores"] = [[f"{x}-{y}", round(c / len(h), 4)] for (x, y), c in sorted(sc.items(), key=lambda kv: -kv[1])[:6]]
    return out
