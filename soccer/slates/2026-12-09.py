# Slate inputs for 2026-12-09 (Matchday 6, Wednesday). Judgment calls and team news; see report sources.
import datetime as dt
TODAY = dt.date(2026, 12, 9)
# Referee card factor (judgment): referees are not confirmed and no card-rate history was gathered, so all are neutral 1.00.
TBC = "Not confirmed"
REF = {TBC: 1.00}

MATCHES = [  # id, home(ESPN), away(ESPN), home fd name, away fd name, home league, away league, neutral, referee, ko ET
 ("401915283", "Real Betis", "Como", "Betis", "Como", "SP1", "I1", False, TBC, "12:45 PM"),
 ("401915282", "Slovan Bratislava", "Shakhtar Donetsk", None, None, "SVK", "UKR", False, TBC, "12:45 PM"),
 ("401915367", "Arsenal", "Real Madrid", "Arsenal", "Real Madrid", "E0", "SP1", False, TBC, "3:00 PM"),
 ("401915368", "Borussia Dortmund", "Internazionale", "Dortmund", "Inter", "D1", "I1", False, TBC, "3:00 PM"),
 ("401915281", "LASK Linz", "Fenerbahce", None, "Fenerbahce", "AUT", "T1", False, TBC, "3:00 PM"),
 ("401915370", "Lens", "Bodo/Glimt", "Lens", None, "F1", "NOR", False, TBC, "3:00 PM"),
 ("401915369", "Liverpool", "FC Porto", "Liverpool", "Porto", "E0", "P1", False, TBC, "3:00 PM"),
 ("401915366", "PSV Eindhoven", "Atlético Madrid", "PSV Eindhoven", "Ath Madrid", "N1", "SP1", False, TBC, "3:00 PM"),
 ("401915365", "VfB Stuttgart", "Lille", "Stuttgart", "Lille", "D1", "F1", False, TBC, "3:00 PM"),
]
# Team news from UEFA's Matchday 6 predicted line-ups and team-news page. Value = chance the player is available at all.
# Doubtful players are set to 0.5 (judgment); absences UEFA lists as unavailable are 0.
OUT_LIST = {
 "Real Betis": {"Lo Celso": 0, "Bellerín": 0},
 "Como": {"Kean": 0, "Milla": 0},
 "Slovan Bratislava": {"Šporar": 0, "Yirajang": 0, "Wimmer": .5},
 "Shakhtar Donetsk": {"Kauã Elias": 0},
 "Arsenal": {"Saka": 0, "Zubimendi": 0},
 "Real Madrid": {"Asencio": 0, "Rodrygo": 0},
 "Borussia Dortmund": {"Inácio": 0, "Kaba": 0, "Reggiani": 0, "Anton": .5, "Beier": .5, "Karetsas": .5, "Ryerson": .5, "Svensson": .5},
 "Internazionale": {"Carlos Augusto": 0, "Bastoni": 0, "Çalhanoğlu": 0},
 "LASK Linz": {"Andrade": 0, "Jungwirth": .5},
 "Fenerbahce": {"Asensio": 0},
 "Lens": {"Édouard": 0},
 "Bodo/Glimt": {"Evjen": 0, "Mikkelsen": 0, "Kitolano": .5},
 "Liverpool": {"Bradley": 0, "Ekitiké": 0, "Gravenberch": 0, "Leoni": 0, "Frimpong": .5, "Gakpo": .5},
 "FC Porto": {"Giménez": 0},
 "PSV Eindhoven": {"Mauro Júnior": 0, "Mijnans": 0, "Ouaissa": 0},
 "Atlético Madrid": {"Lookman": 0, "Romero": 0, "Sørloth": 0},
 "VfB Stuttgart": {"Chabot": 0, "Spalt": 0, "Jeltsch": .5, "Mittelstädt": .5, "Hendriks": .5},
 "Lille": {"Nianzou": 0, "Tiago Santos": 0},
}
# Predicted XIs from UEFA's team-news page (surnames; 10+ names = full XI, which also demotes everyone else).
XI = {
 "Real Betis": ["Álvaro Valles", "Ángel Ortiz", "Llorente", "Natan", "Fran García", "Ceballos", "Bernal", "Antony", "Isco", "Abde", "Parrott"],
 "Como": ["Butez", "Yan Couto", "Ramón", "Kempf", "Valle", "Da Cunha", "Perrone", "Diao", "Nico Paz", "Baturina", "Douvikas"],
 "Slovan Bratislava": ["Takáč", "Blackman", "Bajrić", "Marković", "Sandro Cruz", "Martínez", "Pokorný", "Ibrahim", "Barseghyan", "Čerepkai", "Marcelli"],
 "Shakhtar Donetsk": ["Riznyk", "Vinícius Tobías", "Bondar", "Matviyenko", "Pedro Henrique", "Ocheretko", "Nazaryna", "Marlon Gomes", "Alisson Santana", "Traoré", "Newertton"],
 "Arsenal": ["Raya", "Timber", "Konsa", "Gabriel", "Calafiori", "Lewis-Skelly", "Rice", "Madueke", "Ødegaard", "Eze", "Havertz"],
 "Real Madrid": ["Courtois", "Valverde", "Rüdiger", "Huijsen", "Cucurella", "Tchouaméni", "Camavinga", "Arda Güler", "Bellingham", "Vinícius", "Mbappé"],
 "Borussia Dortmund": ["Kobel", "Gadou", "Mane", "Schlotterbeck", "Ryerson", "Veerman", "Nmecha", "Bensebaini", "Bellingham", "Sabitzer", "Guirassy"],
 "Internazionale": ["J. Martínez", "Bisseck", "Akanji", "Stones", "Sučić", "Spence", "Barella", "Zieliński", "Dimarco", "L. Martínez", "Esposito"],
 "LASK Linz": ["Jungwirth", "Mbuyamba", "Tornich", "Freckleton", "Jorgensen", "Bogarde", "Ljubičić", "Horvath", "Dibango", "Kalajdzic", "Adeniran"],
 "Fenerbahce": ["Ederson", "Semedo", "Škriniar", "Oppong", "Brown", "Yüksek", "Kanté", "Oğuz Aydın", "Greenwood", "Aktürkoğlu", "Muriqi"],
 "Lens": ["Risser", "Ganiou", "Baidoo", "Todibo", "Abdulhamid", "Haidara", "Cuisance", "Udol", "Mesloub", "Sima", "Thauvin"],
 "Bodo/Glimt": ["Haikin", "Sjøvold", "Gundersen", "Bjørtuft", "Bjørkan", "Auklend", "Berg", "Brunstad Fet", "Blomberg", "Helmersen", "Hauge"],
 "Liverpool": ["Alisson", "Araújo", "Jacquet", "Van Dijk", "Kerkez", "Mac Allister", "Szoboszlai", "Muñoz", "Wirtz", "Ngumoha", "Isak"],
 "FC Porto": ["Diogo Costa", "Alberto Costa", "Kiwior", "Bednarek", "Sanusi", "Froholdt", "Rosario", "Gabriel Veiga", "Pepê", "André Silva", "Sainz"],
 "PSV Eindhoven": ["Kovář", "Dest", "Geertruida", "Obispo", "Kostić", "Sano", "Til", "Wanner", "Perišić", "Pepi", "Van Bommel"],
 "Atlético Madrid": ["Oblak", "Llorente", "Le Normand", "Hancko", "Grimaldo", "Simeone", "Barrios", "Koke", "Cardoso", "Baena", "Alvarez"],
 "VfB Stuttgart": ["Seimen", "Vagnoman", "Jaquez", "Al-Dakhil", "Assignon", "Prömel", "Stiller", "Leweling", "El Khannouss", "Führich", "Demirović"],
 "Lille": ["Özer", "Goffi", "Ngoy", "Alexsandro", "Verdonk", "Mukau", "Bentaleb", "André", "Mbappé", "Ueda", "Haraldsson"],
}
# Official line-ups replace the predicted XIs once they post (code/pull_xi.py writes this file).
import json as _json, os as _os
_xc = _os.path.join(_os.path.dirname(_os.path.abspath("data")), "data", "2026-12-09", "xi_confirmed.json")
CONFIRMED = _json.load(open(_xc)) if _os.path.exists(_xc) else {}
XI.update(CONFIRMED)
# Penalty takers: none assigned (no verified first choice gathered for this slate).
PEN = {}
PEN_SHARE = 0.08

# Judgment: (attack, defence) multipliers for absences (defence >1 = concede more).
LINEUP_ADJ = {"Real Betis": (0.98, 1.00), "Como": (0.97, 1.01), "Slovan Bratislava": (0.98, 1.00), "Shakhtar Donetsk": (0.99, 1.00),
              "Arsenal": (0.95, 1.01), "Real Madrid": (0.98, 1.01), "Borussia Dortmund": (0.98, 1.02), "Internazionale": (0.97, 1.03),
              "LASK Linz": (1.00, 1.00), "Fenerbahce": (0.99, 1.00), "Lens": (0.98, 1.00), "Bodo/Glimt": (0.97, 1.00),
              "Liverpool": (0.95, 1.03), "FC Porto": (1.00, 1.00), "PSV Eindhoven": (0.99, 1.01), "Atlético Madrid": (0.97, 1.00),
              "VfB Stuttgart": (0.99, 1.01), "Lille": (0.99, 1.00)}

# ---- report inputs ----
MATCHDAY = 6
DATE_LABEL = "Wednesday 9 December 2026"
DATE_SHORT = "Wed 9 Dec 2026"
SLATE_LINE = "2 at 12:45 ET (17:45 UTC) and 7 at 15:00 ET (20:00 UTC). **Data cutoff:** the morning of 9 Dec 2026, before any official line-ups; XIs are UEFA's team-news XIs. **Rerun about 13:50 ET** for the seven 3:00 games once line-ups post."
PRICE_TIME = "9 Dec 2026, morning ET (pre-line-up)"
NEUTRAL_NOTE = ""
MARKET_SIDE = {"401915282", "401915281", "401915370"}   # no/weak domestic feed for one side: trust the market on team markets here
DATA_SUSPECT = set()

UEFA = "[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ac-223fe667cad3-596597a381b6-1000--champions-league-predicted-line-ups-matchday-6-team-news-/)"
REFS = "referees not yet confirmed"
REFNOTE = " Referee not confirmed, so the card factor is neutral (1.00)."

def _n(news, tactics, gap, traps, ext="Referee not confirmed." + REFNOTE):
    return dict(news=news, src=UEFA + ", " + REFS, tactics=tactics, gap=gap, traps=traps, ext=ext)

NOTES = {
"401915283": _n(
 "**Betis:** Lo Celso (knee) and Bellerín (knock) are out; nobody is doubtful. **Como:** Kean (leg) and Milla (muscle) are out. Both XIs are as listed by UEFA (see the XI table).",
 "A balanced game: the blend has 1.56 expected goals for Betis and 1.54 for Como, with 1-1, 2-1 and 1-2 the top scorelines. Both teams to score is 63%.",
 "**Small gap toward Betis.** My model has Betis 39%, draw 28%, Como 34%; the market (no-vig) has Betis 36%, Como 39%. The blend is 37/26/37, so there is no real side here.",
 "**'Como are the better side on the road.'** The market leans to them; my model leans the other way. With both views near a coin flip, treat the result as the most open on the slate.",
 "Referee not confirmed." + REFNOTE + " Rest days not checked for this slate."),
"401915282": _n(
 "**Slovan:** Šporar (muscular) and Yirajang are out; Wimmer is doubtful. **Shakhtar:** Kauã Elias (foot) is out; nobody is doubtful.",
 "Shakhtar are favourites away: the blend has 1.04 expected goals for Slovan and 1.76 for Shakhtar, with 1-1, 1-2 and 0-1 the top scorelines.",
 "**Gap toward Slovan in my model only.** My model has Slovan 27% and Shakhtar 46%; the market has Slovan 18% and Shakhtar 58%. Neither side has a domestic feed in my data (league prior plus Champions League games), so I trust the market on team markets; the blend of 21/26/53 is close to it.",
 "**'Slovan at home are a live underdog.'** The model's higher Slovan number comes from a league prior, not from team data, so it is not a lead I'd lean on.",
 "Referee not confirmed." + REFNOTE + " Slovan's and Shakhtar's gaps in my data are a coverage hole."),
"401915367": _n(
 "**Arsenal:** Saka (quad) and Zubimendi (hamstring) are out. **Real Madrid:** Asencio (leg) and Rodrygo (knee) are out. Predicted XIs are UEFA's; Arsenal start Konsa, Gabriel and Timber in defence.",
 "Arsenal are slight favourites at home: 1.54 expected goals to 1.38 in the blend (40% Arsenal, 27% draw, 33% Real Madrid), with 1-1, 2-1 and 1-2 the top scorelines. I trimmed Arsenal's attack 5% for Saka (judgment).",
 "Model and market roughly agree on a close game: Arsenal 38% vs 42% (no-vig), blended to 40%. Real Madrid 34% vs 33%.",
 "**'Real Madrid's front line decides it.'** The draw is 27%, the single most likely result after a home win is only two in five. Check handicap prices against the margin table.",
 "Referee not confirmed." + REFNOTE),
"401915368": _n(
 "**Dortmund:** Inácio (meniscus), Kaba (shoulder) and Reggiani (foot) are out; Anton, Beier, Ryerson (all illness), Karetsas (ankle) and Svensson (hip) are doubtful. Ryerson is in UEFA's XI. **Inter:** Carlos Augusto (calf), Bastoni (muscular) and Çalhanoğlu (muscular) are out.",
 "Inter are modest favourites away: 1.50 expected goals for Dortmund and 1.75 for Inter in the blend (32% Dortmund, 25% draw, 43% Inter). Both teams to score is 65%. I trimmed Inter's attack 3% and added 3% to their goals against for Bastoni and Çalhanoğlu (judgment).",
 "**Gap toward Inter.** My model has Inter at 47% and Dortmund 28%; the market has Inter 40% and Dortmund 34%. The blend is 43%. Dortmund's five doubtful players (three with illness) make their side the less certain one.",
 "**'Dortmund at home.'** Five doubtful and three out; check the official XI before leaning on either side.",
 "Referee not confirmed." + REFNOTE),
"401915281": _n(
 "**LASK:** Andrade (ankle) is out; Jungwirth (rib) is doubtful, though UEFA lists him in goal. **Fenerbahçe:** Asensio (knee) is out.",
 "The blend is low-scoring and close: 1.22 expected goals for LASK and 1.04 for Fenerbahçe (39% LASK, 31% draw, 30% Fenerbahçe), with 1-1, 0-0 and 1-0 the top scorelines.",
 "**Model and market disagree strongly, and the model is the weaker source here.** My model has LASK 41%, draw 42%, Fenerbahçe 18% on a shots-proxy xG that isn't opponent-adjusted; the market has LASK 33% and Fenerbahçe 43%. I have no Austrian feed, so I lean on the market for team markets and treat the model's 0-0 weight as unreliable.",
 "**'Fenerbahçe are the clear favourite.'** The market agrees, but the blend is only 30% for them. Prices on the draw and on goals come from a thin base.",
 "Referee not confirmed." + REFNOTE + " LASK's data is a coverage hole."),
"401915370": _n(
 "**Lens:** Édouard (adductor) is out. **Bodø/Glimt:** Evjen (knee) and Mikkelsen (groin) are out; Kitolano (knee) is doubtful. UEFA's XIs are in the table.",
 "Lens are favourites at home: the blend has 1.82 expected goals to 1.45 (45% Lens, 25% draw, 30% Bodø/Glimt), with 1-1, 2-1 and 1-2 the top scorelines. Both teams to score is 65%. Bodø/Glimt play on an artificial pitch at home, which doesn't apply here (context only).",
 "**Gap toward Lens.** My model has Lens 53% and Bodø/Glimt 22%; the market has Lens 39% and Bodø/Glimt 36%. Bodø/Glimt have no domestic feed in my data, so the model's side is partly a league prior and I lean on the market; the blend is 45/25/30.",
 "**'Lens should win comfortably.'** The market has it much closer than my model does, and my number for Bodø/Glimt is the weak one.",
 "Referee not confirmed." + REFNOTE + " Bodø/Glimt's gap in my data is a coverage hole."),
"401915369": _n(
 "**Liverpool:** Bradley (knee), Ekitiké (Achilles), Gravenberch (heel) and Leoni (knee) are out; Frimpong (illness) and Gakpo (calf) are doubtful. **Porto:** Giménez (ankle) is out. Predicted XIs are UEFA's.",
 "Liverpool are clear favourites at home: 2.03 expected goals to 1.16 in the blend (57% Liverpool, 23% draw, 20% Porto), with 1-1, 2-1 and 2-0 the top scorelines. I cut Liverpool's attack 5% and added 3% to their goals against for the four absences (judgment).",
 "**Gap toward Porto.** My model has Porto at 25% and Liverpool 49%; the market has Porto 17% and Liverpool 62%. The model counts Liverpool's absences as costly; the market doesn't. The blend splits it at 57/23/20.",
 "**'Liverpool at home are safe.'** Four out and two doubtful. The home win is the likeliest result but it is a bit over half, and a draw or Porto win together is about 43%.",
 "Referee not confirmed." + REFNOTE),
"401915366": _n(
 "**PSV:** Mauro Júnior (groin), Mijnans (calf) and Ouaissa (knee) are out. **Atlético:** Lookman (knee), Romero (personal) and Sørloth (muscular) are out. UEFA's XIs are in the table.",
 "Atlético are favourites away: 1.37 expected goals for PSV and 1.95 for Atlético in the blend (26% PSV, 24% draw, 50% Atlético), with 1-1, 1-2 and 0-2 the top scorelines. Both teams to score is 65%.",
 "Model and market agree: Atlético 48% vs 51% (no-vig), blended to 50%. PSV 27% vs 25%.",
 "**'Atlético win away.'** They are the likeliest result at one in two, so it fails half the time; PSV score in about 75% of the sims.",
 "Referee not confirmed." + REFNOTE),
"401915365": _n(
 "**Stuttgart:** Chabot (thigh) and Spalt (hip) are out; Jeltsch, Mittelstädt (both muscular) and Hendriks (foot) are doubtful. **Lille:** Nianzou (muscular) and Tiago Santos (knee) are out.",
 "Stuttgart are favourites at home: 1.81 expected goals to 1.33 in the blend (48% Stuttgart, 25% draw, 27% Lille), with 1-1, 2-1 and 2-0 the top scorelines.",
 "Model and market agree: Stuttgart 49% vs 46% (no-vig), Lille 25% vs 29%. The blend is 48/25/27.",
 "**'Lille travel well.'** The market puts them a little higher than my model does (29% vs 25%); the three Stuttgart doubts are all fringe-to-starter players, so the XI may shift.",
 "Referee not confirmed." + REFNOTE),
}

# Favourite underdog of the slate (shown on the web page and in the report summary).
UNDERDOG_PICK = dict(eid="401915369", team="FC Porto", why=(
    "Porto are away at Anfield and my model has them at 25% to win against a no-vig market price of about 17%; "
    "the blend (20%) sits between the two. Liverpool have four players out and two doubtful (Frimpong, Gakpo), and Porto's list is short. "
    "Both clubs have domestic opponent-adjusted xG data. The gap rests on how much Liverpool's absences cost, which is a judgment call. "
    "This is a lead to price-check, not a proven edge."))
