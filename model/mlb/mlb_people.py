"""Teams and players for the MLB pages, built by walking every box score of the last two seasons in date order.

What one walk gives:
  - before each game: both starters' season lines and last 3 starts, both lineups with each batter's season AVG and AVG against
    the opposing starter's hand so far, and a side-by-side team snapshot (record, runs, AVG, HR, ERA, starter / bullpen ERA ...);
  - season totals per player (leaders, player pages, player charts) and per team (team pages, ranks).
ESPN's box score has no doubles, triples, HBP, sacrifices or steals, so there is no OPS / SLG / SB, plate appearances are counted as
AB + BB, and FIP leaves out HBP. Splits "against LHP / RHP" use the opposing STARTER's hand (relievers are not split).
"""
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


def _pit():
    return dict(g=0, gs=0, outs=0, h=0, r=0, er=0, bb=0, k=0, hr=0, w=0, l=0, sv=0, pc=0)


def _bat():
    return dict(g=0, ab=0, r=0, h=0, rbi=0, hr=0, bb=0, k=0)


def _team():
    return dict(g=0, w=0, l=0, rs=0, ra=0, ab=0, h=0, hr=0, bb=0, k=0, outs=0, er=0, pha=0, pbb=0, pk=0, phr=0,
                so=0, ser=0, bo=0, ber=0, hw=0, hl=0, rw=0, rl=0, vl=[0, 0], vr=[0, 0], last=[])


def ip(outs):
    return f"{outs // 3}.{outs % 3}"


def era(er, outs):
    return round(er * 27 / outs, 2) if outs else None


def avg(h, ab):
    return round(h / ab, 3) if ab else None


def hour_et(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(ET).hour


class Walk:
    def __init__(self, games, boxes, hand=None):
        """games: final rows (games.json); boxes: {year: {id: box}} for the seasons to walk."""
        self.yrs = sorted(boxes)
        self.box = {k: v for y in self.yrs for k, v in boxes[y].items()}
        self.order = sorted((g for g in games if g["yr"] in boxes and g["id"] in self.box), key=lambda g: (g["t"], g["id"]))
        self.hand, self.names, self.pos = {}, {}, defaultdict(Counter)
        self.team_of = {}                      # player -> latest team
        self.P = defaultdict(lambda: defaultdict(_pit))    # year -> pid -> totals
        self.B = defaultdict(lambda: defaultdict(_bat))
        self.T = defaultdict(lambda: defaultdict(_team))   # year -> team -> totals
        self.plog = defaultdict(list)          # pid -> pitching log rows
        self.blog = defaultdict(list)          # pid -> batting log rows
        self.tlog = defaultdict(list)          # (year, team) -> game rows
        self.relief = defaultdict(list)        # team -> [(date, pid, pitches)] in the latest season
        self.pre = {}
        for b in self.box.values():
            self.hand.update({k: v for k, v in (b.get("hand") or {}).items() if any(v)})
        self.hand.update(hand or {})   # ESPN athlete records (fuller than the game summaries)
        self.run()

    # ------------------------------------------------------------------ snapshots taken before a game
    def sp_line(self, y, pid, name):
        P = self.P[y][pid]
        return dict(id=pid, n=name, th=(self.hand.get(pid) or ["", ""])[1], **{k: P[k] for k in ("g", "gs", "outs", "h", "er", "bb", "k", "hr", "w", "l")},
                    last=[[r[0], r[2], "H" if r[3] else "A", r[5], r[8], r[10]] for r in self.plog[pid] if r[-1] and r[0][:4] == str(y)][-3:])

    def team_snap(self, y, t, opp_hand):
        T = self.T[y][t]
        if not T["g"]:
            return None
        vs = T["vl"] if opp_hand == "L" else T["vr"]
        l10 = T["last"][-10:]
        return dict(w=T["w"], l=T["l"], rs=T["rs"], ra=T["ra"], g=T["g"], avg=avg(T["h"], T["ab"]), hr=T["hr"], bbp=round(T["bb"] / max(1, T["ab"] + T["bb"]), 3),
                    kp=round(T["k"] / max(1, T["ab"] + T["bb"]), 3), era=era(T["er"], T["outs"]), sera=era(T["ser"], T["so"]), bera=era(T["ber"], T["bo"]),
                    whip=round((T["pha"] + T["pbb"]) * 3 / T["outs"], 2) if T["outs"] else None, home=[T["hw"], T["hl"]], road=[T["rw"], T["rl"]],
                    vs=vs, vsh=opp_hand, l10=[sum(l10), len(l10) - sum(l10)])

    def lineup_snap(self, y, side_box, opp_hand):
        rows = []
        for x in sorted((b for b in side_box.get("bat", []) if not b[4] and b[3]), key=lambda b: b[3])[:9]:
            B = self.B[y][x[0]]
            sp = self.split(x[0], y, opp_hand)
            rows.append([x[0], x[1], x[2], x[3], (self.hand.get(x[0]) or [""])[0], avg(B["h"], B["ab"]), B["hr"], B["ab"], sp[0], sp[1]])
        return rows

    def split(self, pid, y, hand):
        h = ab = 0
        for r in self.blog[pid]:
            if r[0][:4] == str(y) and r[14] == hand:
                h += r[7]
                ab += r[5]
        return [avg(h, ab), ab]

    # ------------------------------------------------------------------ the walk
    def run(self):
        for g in self.order:
            y, b = g["yr"], self.box[g["id"]]
            sps = {s: next((p for p in (b.get(s) or {}).get("pit", []) if p[11]), None) for s in ("H", "A")}
            sph = {s: ((self.hand.get(sps[s][0]) or ["", ""])[1] if sps[s] else "") for s in ("H", "A")}
            other = {"H": "A", "A": "H"}
            snap = dict(sp={s: self.sp_line(y, sps[s][0], sps[s][1]) for s in ("H", "A") if sps[s]},
                        rec={"H": [self.T[y][g["h"]]["w"], self.T[y][g["h"]]["l"]], "A": [self.T[y][g["a"]]["w"], self.T[y][g["a"]]["l"]]},
                        sbs={s: self.team_snap(y, g["h"] if s == "H" else g["a"], sph[other[s]]) for s in ("H", "A")},
                        lu={s: self.lineup_snap(y, b.get(s) or {}, sph[other[s]]) for s in ("H", "A")})
            self.pre[g["id"]] = snap
            day = hour_et(g["t"]) < 17
            for s in ("H", "A"):
                S = b.get(s) or {}
                tm, opp = (g["h"], g["a"]) if s == "H" else (g["a"], g["h"])
                rs, ra = (g["hs"], g["as_"]) if s == "H" else (g["as_"], g["hs"])
                won = rs > ra
                res = f"{'W' if won else 'L'} {rs}-{ra}" + (f" ({g['inn']})" if (g.get("inn") or 9) != 9 else "")
                oh = sph[other[s]]
                for p in S.get("pit", []):
                    self.names[p[0]], self.team_of[p[0]] = p[1], tm
                    self.pos[p[0]]["P"] += 1
                    P = self.P[y][p[0]]
                    P["g"] += 1
                    P["gs"] += p[11]
                    for k, i in (("outs", 2), ("h", 3), ("r", 4), ("er", 5), ("bb", 6), ("k", 7), ("hr", 8), ("pc", 9)):
                        P[k] += p[i]
                    P["w"] += p[10] == "W"
                    P["l"] += p[10] == "L"
                    P["sv"] += p[10] == "S"
                    self.plog[p[0]].append([g["d"], g["id"], opp, int(s == "H"), res, p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9], p[10], p[11]])
                    if not p[11] and y == self.yrs[-1]:
                        self.relief[tm].append((g["d"], p[0], p[9]))
                for x in S.get("bat", []):
                    self.names[x[0]], self.team_of[x[0]] = x[1], tm
                    if x[2]:
                        self.pos[x[0]][x[2]] += 1
                    if not (x[5] or x[10] or x[6]) and x[2] == "P":
                        continue   # a pitcher listed in the batting order with no plate appearance
                    B = self.B[y][x[0]]
                    B["g"] += 1
                    for k, i in (("ab", 5), ("r", 6), ("h", 7), ("rbi", 8), ("hr", 9), ("bb", 10), ("k", 11)):
                        B[k] += x[i]
                    self.blog[x[0]].append([g["d"], g["id"], opp, int(s == "H"), res, x[5], x[6], x[7], x[8], x[9], x[10], x[11], x[3] or 0, x[4], oh])
                T = self.T[y][tm]
                if g["st"] != 2:
                    continue   # team season totals and records are regular season only
                T["g"] += 1
                T["w" if won else "l"] += 1
                T["rs"] += rs
                T["ra"] += ra
                T["hw" if (s == "H" and won) else "hl" if s == "H" else "rw" if won else "rl"] += 1
                T["vl" if oh == "L" else "vr"][0 if won else 1] += 1
                T["last"].append(int(won))
                for x in S.get("bat", []):
                    T["ab"] += x[5]
                    T["h"] += x[7]
                    T["hr"] += x[9]
                    T["bb"] += x[10]
                    T["k"] += x[11]
                for p in S.get("pit", []):
                    T["outs"] += p[2]
                    T["er"] += p[5]
                    T["pha"] += p[3]
                    T["pbb"] += p[6]
                    T["pk"] += p[7]
                    T["phr"] += p[8]
                    if p[11]:
                        T["so"] += p[2]
                        T["ser"] += p[5]
                    else:
                        T["bo"] += p[2]
                        T["ber"] += p[5]
                osp = sps[other[s]]
                msp = sps[s]
                self.tlog[(y, tm)].append([g["id"], g["d"], opp, int(s == "H"), rs, ra, g.get("inn") or 9, msp[1] if msp else None, osp[1] if osp else None,
                                           None if g.get("ph") is None else round(g["ph"] if s == "H" else 1 - g["ph"], 4), int(day), oh])

    # ------------------------------------------------------------------ outputs
    def fip_c(self, y):
        """League FIP constant for a season: league ERA minus (13 HR + 3 BB - 2 K) / IP."""
        P = self.P[y].values()
        o = sum(p["outs"] for p in P)
        if not o:
            return 3.1
        lera = sum(p["er"] for p in P) * 27 / o
        return lera - (13 * sum(p["hr"] for p in P) + 3 * sum(p["bb"] for p in P) - 2 * sum(p["k"] for p in P)) / (o / 3)

    def pit_line(self, y, P):
        o = P["outs"]
        bf = o + P["h"] + P["bb"]   # batters faced, estimated (no HBP, errors or sacrifices in ESPN's box)
        return dict(g=P["g"], gs=P["gs"], w=P["w"], l=P["l"], sv=P["sv"], ip=ip(o), era=era(P["er"], o), whip=round((P["h"] + P["bb"]) * 3 / o, 2) if o else None,
                    k=P["k"], bb=P["bb"], hr=P["hr"], h=P["h"], er=P["er"], k9=round(P["k"] * 27 / o, 1) if o else None, bb9=round(P["bb"] * 27 / o, 1) if o else None,
                    hr9=round(P["hr"] * 27 / o, 2) if o else None, kp=round(P["k"] / bf, 3) if bf else None, bbp=round(P["bb"] / bf, 3) if bf else None,
                    fip=round((13 * P["hr"] + 3 * P["bb"] - 2 * P["k"]) / (o / 3) + self.fip_c(y), 2) if o else None, pc=P["pc"])

    def bat_line(self, B):
        pa = B["ab"] + B["bb"]
        return dict(g=B["g"], ab=B["ab"], r=B["r"], h=B["h"], rbi=B["rbi"], hr=B["hr"], bb=B["bb"], k=B["k"], avg=avg(B["h"], B["ab"]),
                    bbp=round(B["bb"] / pa, 3) if pa else None, kp=round(B["k"] / pa, 3) if pa else None, pa=pa)

    def player(self, pid):
        y1 = self.yrs[-1]
        isp = self.pos[pid].get("P", 0) and sum(self.P[y][pid]["g"] for y in self.yrs) > 0
        isb = any(self.B[y][pid]["ab"] + self.B[y][pid]["bb"] for y in self.yrs)
        pos = [p for p, _ in self.pos[pid].most_common() if p not in ("PH", "PR")][:1] or ["P" if isp else ""]
        o = dict(id=pid, n=self.names.get(pid), tm=self.team_of.get(pid), pos=pos[0], ha=self.hand.get(pid) or ["", ""], yrs=self.yrs)
        if isb:
            o["bat"] = {y: self.bat_line(self.B[y][pid]) for y in self.yrs if self.B[y][pid]["g"]}
            L = self.blog[pid]
            sp = {}
            for y in self.yrs:
                R = [r for r in L if r[0][:4] == str(y)]
                if not R:
                    continue
                grp = lambda f: [sum(r[7] for r in R if f(r)), sum(r[5] for r in R if f(r)), sum(r[9] for r in R if f(r))]
                sp[y] = dict(vl=grp(lambda r: r[14] == "L"), vr=grp(lambda r: r[14] == "R"), home=grp(lambda r: r[3] == 1), away=grp(lambda r: r[3] == 0),
                             mo={m: grp(lambda r, m=m: r[0][5:7] == m) for m in sorted({r[0][5:7] for r in R})})
            o["bsp"] = sp
            o["blog"] = L
        if isp:
            o["pit"] = {y: self.pit_line(y, self.P[y][pid]) for y in self.yrs if self.P[y][pid]["g"]}
            o["plog"] = self.plog[pid]
        o["cur"] = (self.B[y1][pid]["g"] if isb else 0) + (self.P[y1][pid]["g"] if isp else 0)
        return o

    def team(self, y, t):
        T = self.T[y][t]
        tm = list(self.T[y])
        def rank(key, low=False):
            vals = sorted(((v[key] if not callable(key) else key(v)) for v in self.T[y].values()), reverse=not low)
            me = T[key] if not callable(key) else key(T)
            return vals.index(me) + 1 if me in vals else None
        rpg = lambda v: v["rs"] / max(1, v["g"])
        rapg = lambda v: v["ra"] / max(1, v["g"])
        ba = lambda v: v["h"] / max(1, v["ab"])
        er = lambda v: v["er"] * 27 / max(1, v["outs"])
        ser = lambda v: v["ser"] * 27 / max(1, v["so"])
        ber = lambda v: v["ber"] * 27 / max(1, v["bo"])
        whip = lambda v: (v["pha"] + v["pbb"]) * 3 / max(1, v["outs"])
        k9 = lambda v: v["pk"] * 27 / max(1, v["outs"])
        log = self.tlog[(y, t)]
        def split(f):
            R = [r for r in log if f(r)]
            return [sum(r[4] > r[5] for r in R), sum(r[4] < r[5] for r in R)]
        bat = dict(rpg=[round(rpg(T), 2), rank(rpg)], avg=[avg(T["h"], T["ab"]), rank(ba)], hr=[T["hr"], rank("hr")], bb=[T["bb"], rank("bb")],
                   k=[T["k"], rank("k", True)], r=[T["rs"], rank("rs")])
        pit = dict(all=dict(era=[era(T["er"], T["outs"]), rank(er, True)], whip=[round(whip(T), 2), rank(whip, True)], k9=[round(k9(T), 1), rank(k9)],
                            ip=ip(T["outs"]), rapg=[round(rapg(T), 2), rank(rapg, True)], hr=[T["phr"], rank("phr", True)]),
                   sp=dict(era=[era(T["ser"], T["so"]), rank(ser, True)], ip=ip(T["so"])), rp=dict(era=[era(T["ber"], T["bo"]), rank(ber, True)], ip=ip(T["bo"])))
        splits = dict(home=[T["hw"], T["hl"]], road=[T["rw"], T["rl"]], vl=T["vl"], vr=T["vr"], day=split(lambda r: r[10] == 1), night=split(lambda r: r[10] == 0),
                      xinn=split(lambda r: r[6] > 9), one=split(lambda r: abs(r[4] - r[5]) == 1))
        opp = defaultdict(lambda: [0, 0])
        for r in log:
            opp[r[2]][0 if r[4] > r[5] else 1] += 1
        # bullpen: relief pitches on each of the team's last three game dates of the season, and the most-used arms over the last 7
        R = self.relief.get(t, []) if y == self.yrs[-1] else []
        dates = sorted({d for d, _, _ in R})[-3:]
        pen = defaultdict(lambda: [0, 0, 0])
        for d, pid, pc in R:
            if d in dates:
                pen[pid][dates.index(d)] += pc
        last7 = sorted({d for d, _, _ in R})[-7:]
        use = Counter(pid for d, pid, _ in R if d in last7)
        bull = dict(dates=dates, arms=sorted([[pid, self.names.get(pid), *v, use[pid]] for pid, v in pen.items()], key=lambda x: -sum(x[2:5]))[:12],
                    most=[[pid, self.names.get(pid), n] for pid, n in use.most_common(6)])
        return dict(ab=t, yr=y, g=T["g"], w=T["w"], l=T["l"], rs=T["rs"], ra=T["ra"], bat=bat, pit=pit, splits=splits, h2h=dict(opp), log=log, bull=bull, n_teams=len(tm))
