# Slate inputs for 2026-12-08 (Matchday 6, Tuesday). Judgment calls and team news; see report sources.
import datetime as dt
TODAY = dt.date(2026, 12, 8)
# Referee card factor (judgment): no card-rate history gathered for these referees, so all are neutral 1.00.
TBC = "Not confirmed"
REF = {TBC: 1.00, "Irfan Peljto": 1.00, "Andrea Colombo": 1.00, "Goga Kikacheishvili": 1.00, "Clément Turpin": 1.00,
       "Istvan Kovacs": 1.00, "Alejandro Hernández Hernández": 1.00, "Davide Massa": 1.00, "Felix Zwayer": 1.00, "Sandro Schärer": 1.00}

MATCHES = [  # id, home(ESPN), away(ESPN), home fd name, away fd name, home league, away league, neutral, referee, ko ET
 ("401915290", "Viking FK", "Feyenoord Rotterdam", None, "Feyenoord", "NOR", "N1", False, "Andrea Colombo", "12:45 PM"),
 ("401915372", "Villarreal", "Sabah FK", "Villarreal", None, "SP1", "AZE", False, "Irfan Peljto", "12:45 PM"),
 ("401915289", "AEK Athens", "Galatasaray", "AEK", "Galatasaray", "G1", "T1", False, "Sandro Schärer", "3:00 PM"),
 ("401915288", "AS Roma", "Sporting CP", "Roma", "Sp Lisbon", "I1", "P1", False, "Istvan Kovacs", "3:00 PM"),
 ("401915286", "Aston Villa", "Paris Saint-Germain", "Aston Villa", "Paris SG", "E0", "F1", False, "Alejandro Hernández Hernández", "3:00 PM"),
 ("401915285", "Barcelona", "Manchester City", "Barcelona", "Man City", "SP1", "E0", False, "Clément Turpin", "3:00 PM"),
 ("401915284", "Bayern Munich", "Slavia Prague", "Bayern Munich", None, "D1", "CZE", False, "Goga Kikacheishvili", "3:00 PM"),
 ("401915371", "Manchester United", "RB Leipzig", "Man United", "RB Leipzig", "E0", "D1", False, "Davide Massa", "3:00 PM"),
 ("401915287", "Napoli", "Club Brugge", "Napoli", "Club Brugge", "I1", "B1", False, "Felix Zwayer", "3:00 PM"),
]
# Team news from UEFA's Matchday 6 predicted line-ups and team-news page. Value = chance the player is available at all.
# Doubtful players are set to 0.5 (judgment); "unspecified" absences that UEFA lists as unavailable are 0.
OUT_LIST = {
 "Viking FK": {"Bjorshol": 0, "D'Agostino": 0, "Falchener": 0, "Roseth": 0, "Bjørdal": .5},
 "Feyenoord Rotterdam": {"Bos": 0, "Hadj Moussa": 0, "Nieuwkoop": 0, "St. Juste": 0, "Wessels": 0, "Vanhoutte": .5, "Zechiël": .5},
 "Villarreal": {"Alassane": 0, "Renato Veiga": 0},
 "Sabah FK": {"McCarthy": 0, "Isaev": .5},
 "AEK Athens": {"Arriaga": 0, "Koita": 0, "Varga": .5},
 "Galatasaray": {"Osimhen": 0, "Rafael Leão": 0},
 "AS Roma": {"Wesley": 0, "Pellegrini": 0, "Rensch": 0},
 "Sporting CP": {"Ioannidis": 0, "Nuno Santos": 0},
 "Aston Villa": {"Mings": .5, "Ruggeri": .5},
 "Paris Saint-Germain": {"Doué": 0, "Fabián Ruiz": 0, "Kvaratskhelia": 0, "Longoni": 0},
 "Barcelona": {"De Jong": 0, "Espart": 0, "Pedri": 0, "Lamine Yamal": 0, "Cancelo": .5, "Christensen": .5},
 "Manchester City": {"Cherki": .5, "Kovačić": .5},
 "Bayern Munich": {"Serge Gnabry": 0, "Laimer": 0, "Harry Kane": 0, "Musiala": 0, "Manuel Neuer": 0, "Saibari": 0, "Upamecano": .5, "Urbig": .5},
 "Slavia Prague": {"Chaloupek": 0, "Diakité": 0, "David Moses": 0, "Ouanda": 0, "Lukáš Provod": 0, "Šturm": 0},
 "Manchester United": {"Baleba": 0, "Lisandro Martínez": 0, "Benjamin Sesko": 0, "Tielemans": 0, "Ugarte": 0, "Yoro": 0,
                       "Mainoo": .5, "Maguire": .5, "Marcus Rashford": .5, "Luke Shaw": .5},
 "RB Leipzig": {"Estève": 0, "Ouédraogo": 0, "Seiwald": 0},
 "Napoli": {"Lobotka": 0, "Meret": 0, "Neres": 0, "Alisson Santos": 0, "Vergara": 0, "De Bruyne": .5},
 "Club Brugge": {"Joel Ordóñez": 0},
}
# Predicted XIs from UEFA's team-news page (surnames; 10+ names = full XI, which also demotes everyone else).
XI = {
 "Viking FK": ["Østbø", "Heggheim", "Stensness", "Daland", "Haugen", "Bjørdal", "Moi", "Askildsen", "Christiansen", "Botheim", "Tripić"],
 "Feyenoord Rotterdam": ["Kastenmeier", "Read", "Kraaijeveld", "Mármol", "López", "Targhalline", "Vanhoutte", "Steijn", "Diarra", "Ferri", "Valente"],
 "Villarreal": ["Luiz Júnior", "Freeman", "Mouriño", "Logan Costa", "Cardona", "Macià", "Gueye", "Moleiro", "Buchanan", "Mikautadze", "Oluwaseyi"],
 "Sabah FK": ["Pokatilov", "Zedadka", "Almeida", "Solvet", "Puchacz", "Lepinjica", "Rakhmonaliev", "Queiroz", "Simić", "Nwachukwu", "Mickels"],
 "AEK Athens": ["Strakosha", "Rota", "Moukoudi", "Relvas", "Pilios", "Majer", "Marin", "Vitális", "Kutesa", "Gaćinović", "Jović"],
 "Galatasaray": ["Çakır", "Singo", "Sánchez", "Bardakcı", "Jakobs", "Torreira", "Lemina", "Akgün", "Batrakov", "Sallai", "Yılmaz"],
 "AS Roma": ["Svilar", "Balerdi", "N'Dicka", "Hermoso", "Lulli", "Koné", "Cristante", "Molina", "Mora", "Soulé", "Malen"],
 "Sporting CP": ["Kaique Pereira", "Fresneda", "Ba", "Inácio", "Araújo", "Andersen", "Altimira", "Simões", "Irankunda", "Suárez", "Luis Guilherme"],
 "Aston Villa": ["Suzuki", "Cash", "Lindelöf", "Pau Torres", "Maatsen", "João Gomes", "Kamara", "McGinn", "Manzambi", "Alysson", "Jackson"],
 "Paris Saint-Germain": ["Safonov", "Hakimi", "Zabarnyi", "Pacho", "Nuno Mendes", "João Neves", "Vitinha", "Zaïre-Emery", "Akliouche", "Dembélé", "Mayulu"],
 "Barcelona": ["García", "Koundé", "Cubarsí", "Eric García", "Martín", "Rodri", "Gavi", "Fermín", "Olmo", "Gordon", "Raphinha"],
 "Manchester City": ["Donnarumma", "Nunes", "Guéhi", "Gvardiol", "O'Reilly", "Bouaddi", "Anderson", "Ndiaye", "Fernández", "Semenyo", "Haaland"],
 "Bayern Munich": ["Ulreich", "Stanišić", "Tah", "Kim", "Brown", "Kimmich", "Pavlović", "Olise", "Karl", "Díaz", "Codjo-Evora"],
 "Slavia Prague": ["Markovič", "Holeš", "Zima", "N'Guessan", "Vlček", "Sadílek", "Nowak", "Jurásek", "Ayaosi", "Suleiman", "Chytil"],
 "Manchester United": ["Lammens", "Dalot", "De Ligt", "Maguire", "Mazraoui", "Mount", "Andrey Santos", "Diallo", "Fernandes", "Mbeumo", "Cunha"],
 "RB Leipzig": ["Vandevoordt", "Baku", "Orbán", "Lukeba", "Raum", "El Aynaoui", "Banzuzi", "Gruda", "Baumgartner", "Nusa", "Cardoso"],
 "Napoli": ["Milinković-Savić", "Di Lorenzo", "Beukema", "Rrahmani", "Spinazzola", "Anguissa", "Gilmour", "McTominay", "Politano", "Højlund", "Lang"],
 "Club Brugge": ["Sommer", "Sabbe", "Spileers", "Mechele", "Seys", "Vetlesen", "Potts", "Vanaken", "Forbs", "Tresoldi", "Lemaréchal"],
}
# Official line-ups replace the predicted XIs once they post (code/pull_xi.py writes this file).
import json as _json, os as _os
_xc = _os.path.join(_os.path.dirname(_os.path.abspath("data")), "data", "2026-12-08", "xi_confirmed.json")
CONFIRMED = _json.load(open(_xc)) if _os.path.exists(_xc) else {}
XI.update(CONFIRMED)
# Penalty takers (judgment, carried over from earlier slates, not verified for this matchday). Only clubs with a clear first choice.
PEN = {"Manchester United": "Fernandes", "Barcelona": "Raphinha"}
PEN_SHARE = 0.08

# Judgment: (attack, defence) multipliers for confirmed absences (defence >1 = concede more).
LINEUP_ADJ = {"Viking FK": (0.97, 1.01), "Feyenoord Rotterdam": (0.96, 1.02), "Villarreal": (0.99, 1.01), "Sabah FK": (0.99, 1.00),
              "AEK Athens": (0.98, 1.01), "Galatasaray": (0.92, 1.01), "AS Roma": (0.98, 1.01), "Sporting CP": (0.99, 1.00),
              "Aston Villa": (1.00, 1.00), "Paris Saint-Germain": (0.95, 1.01), "Barcelona": (0.91, 1.03), "Manchester City": (0.99, 1.00),
              "Bayern Munich": (0.88, 1.04), "Slavia Prague": (0.95, 1.02), "Manchester United": (0.95, 1.03),
              "RB Leipzig": (0.99, 1.01), "Napoli": (0.96, 1.02), "Club Brugge": (0.99, 1.00)}

# ---- report inputs ----
MATCHDAY = 6
DATE_LABEL = "Tuesday 8 December 2026"
DATE_SHORT = "Tue 8 Dec 2026"
SLATE_LINE = "2 at 12:45 ET (17:45 UTC) and 7 at 15:00 ET (20:00 UTC). **Data cutoff:** the morning of 8 Dec 2026, before any official line-ups; XIs are UEFA's predicted XIs. **Rerun about 13:50 ET** for the seven 3:00 games once line-ups post."
PRICE_TIME = "8 Dec 2026, morning ET (pre-line-up)"
NEUTRAL_NOTE = ""
MARKET_SIDE = {"401915372", "401915290", "401915284"}   # no/weak domestic feed for one side: trust the market on team markets here
DATA_SUSPECT = set()                         # box-score data unreliable: no value picks, no corners

UEFA = "[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ac-223fe667cad3-596597a381b6-1000--champions-league-predicted-line-ups-matchday-6-team-news-/)"
REFS = "[Law 5 referee appointments](https://law5-theref.blogspot.com/2026/12/champions-league-202627-referee.html)"
REFNOTE = " No card-rate history was gathered for this referee, so the card factor is neutral (1.00)."

NOTES = {
"401915290": dict(
 news="**Viking:** Bjørshol (knee), D'Agostino (knee), Falchener (suspended) and Roseth (muscular) are out; Bjørdal is doubtful (personal reasons). Predicted XI: Østbø; Heggheim, Stensness, Daland, K. Haugen; Bjørdal, Moi, Askildsen; Christiansen, Botheim, Tripić. **Feyenoord:** Bos, Hadj Moussa, Nieuwkoop, St. Juste and Wessels are out; Vanhoutte (knock) and Zechiël (knee) are doubtful. Predicted XI: Kastenmeier; Read, Kraaijeveld, Mármol, López; Targhalline, Vanhoutte, Steijn; Diarra, Ferri, Valente.",
 src=UEFA + ", " + REFS,
 tactics="This one is close and open: the blend has 1.86 expected goals for Viking and 1.79 for Feyenoord, with both teams to score at 71% and 1-1, 2-1 and 1-2 the top scorelines. Feyenoord's absences are mostly in defence and attack depth; Falchener is suspended for Viking.",
 gap="**Gap toward Feyenoord.** My model has Feyenoord at 44% to win and Viking 32%; the market has Viking 45% and Feyenoord 31% (no-vig). Viking's rating uses a shots-proxy xG that isn't opponent-adjusted, so I lean on the market and the blend is 40/23/37.",
 traps="**'Viking at home beat everyone's expectations.'** The market's Viking price is not backed by a verified xG feed on my side. **Feyenoord's absences:** five out, two doubtful, so the model's lean to the visitors is a lead to check, not a settled edge.",
 ext="Referee Andrea Colombo is appointed." + REFNOTE + " Rest days not checked for this slate."),
"401915372": dict(
 news="**Villarreal:** Alassane (hamstring) and Renato Veiga (knee) are out; nobody is listed as doubtful. Predicted XI: Luiz Júnior; Freeman, Mouriño, Logan Costa, Cardona; Macià, Gueye, Moleiro; Buchanan, Mikautadze, Oluwaseyi. **Sabah:** McCarthy is suspended and Isaev is doubtful. Predicted XI: Pokatilov; Zedadka, Erivaldo Almeida, Solvet, Puchacz; Lepinjica, Rakhmonaliev, Du Queiroz; Simić, Nwachukwu; Mickels.",
 src=UEFA + ", " + REFS,
 tactics="Villarreal are heavy favourites at home: the blend has 3.18 expected goals for them and 0.79 for Sabah, with 3-0, 2-0 and 4-0 the top scorelines. Sabah are rated from a league prior plus their Champions League games only (no Azerbaijani feed).",
 gap="Model and market agree: Villarreal 85% vs 82% (no-vig) before the blend (83%). I have no domestic data for Sabah, so I trust the market on team markets.",
 traps="**Big-favourite goal lines.** Villarreal to win is likely (83%), but winning by 3+ is a much smaller share of the sim. Check the handicap price against the margin table, not the win price.",
 ext="Irfan Peljto is appointed." + REFNOTE + " Sabah's gap in my data is a coverage hole, not real rest."),
"401915289": dict(
 news="**AEK:** Arriaga (collarbone) is out, Koita is suspended and Varga (knee) is doubtful. Predicted XI: Strakosha; Rota, Moukoudi, Filipe Relvas, Pilios; Majer, Marin, Vitális, Kutesa; Gaćinović, Jović. **Galatasaray:** Osimhen (knee) and Rafael Leão (hamstring) are out; nobody is listed as doubtful. Predicted XI: Çakır; Singo, Sánchez, Bardakcı, Jakobs; Torreira, Lemina; Akgün, Batrakov, Sallai; Yılmaz.",
 src=UEFA + ", " + REFS,
 tactics="The blend gives AEK a slight edge at home (43% to win, 26% draw, 31% Galatasaray) on 1.64 expected goals to 1.36. Galatasaray's attack loses Osimhen and Leão, which I cut by 8% (judgment). The draw is the single most likely scoreline outcome: 1-1 is the top score.",
 gap="**Small gap toward AEK.** My model has AEK at 49%; the market has 39% (no-vig). The model rates AEK's domestic numbers well and discounts Galatasaray for the two striker absences. Both clubs have domestic xG data (n=11 and n=14).",
 traps="**'Galatasaray are the bigger club.'** The market still has them close (34%), but with Osimhen and Leão both out their attack is thinner than the badge suggests. The size of the discount is my judgment.",
 ext="Sandro Schärer is appointed." + REFNOTE),
"401915288": dict(
 news="**Roma:** Wesley França (adductor), Pellegrini (thigh) and Rensch (adductor) are out; nobody is doubtful. Predicted XI: Svilar; Balerdi, N'Dicka, Hermoso; Lulli, Koné, Cristante, Molina; Mora, Soulé; Malen. **Sporting:** Ioannidis (muscular) and Nuno Santos (knee) are out. Predicted XI: Kaique Pereira; Fresneda, Ba, Inácio, Araújo; Andersen, Altimira, João Simões; Irankunda, Suárez, Luis Guilherme.",
 src=UEFA + ", " + REFS,
 tactics="Roma are favourites at the Olimpico: 2.29 expected goals to 1.21 in the blend, with 2-1, 1-1 and 2-0 the top scorelines.",
 gap="Model and market agree: Roma 59% vs 62% (no-vig), blended to 61%. Sporting 19% vs 17%.",
 traps="**'Sporting's attack travels.'** The model has them at 1.21 expected goals away to Roma. Draw is 21%, so the home win is not safe by itself.",
 ext="Istvan Kovacs is appointed." + REFNOTE),
"401915286": dict(
 news="**Aston Villa:** nobody is listed as unavailable; Mings and Ruggeri (both hamstring) are doubtful. Predicted XI: Suzuki; Cash, Lindelöf, Pau Torres, Maatsen; João Gomes, Kamara; McGinn, Manzambi, Alysson; Jackson. **PSG:** Doué (knee), Fabián Ruiz (thigh), Kvaratskhelia (knee) and Longoni (thigh) are out. Predicted XI: Safonov; Hakimi, Zabarnyi, Pacho, Nuno Mendes; João Neves, Vitinha, Zaïre-Emery; Akliouche, Dembélé, Mayulu.",
 src=UEFA + ", [Foot Africa](https://foot-africa.com/en/news/uefa-champions-league-aston-villa-vs-psg-predicted-lineups-with-jackson-and-hakimi-but-without-mbaye-1443317/), [Tribuna (referee)](https://tribuna.com/en/news/2026-12-06-uefa-appoints-spanish-referee-for-aston-villa-vs-psg-champions-league-clash/), " + REFS,
 tactics="PSG are the model's and the market's favourite away from home (blend 45% vs Villa 30%, draw 24%), on 1.86 expected goals to 1.51. PSG have the highest attack rating among the visitors, but they are missing four players, including Doué and Kvaratskhelia (attack cut 5%, my judgment).",
 gap="**Gap toward Villa.** My model has Villa at 35% and PSG at 41%; the market has Villa 27% and PSG 48%. The blend splits it: 30/24/45. The gap rests on how much PSG's absences matter, which is a judgment call.",
 traps="**'PSG at full strength.'** They are not: four players are out. **Villa's doubtful pair** are both defenders (Mings, Ruggeri); the predicted XI starts neither.",
 ext="Alejandro Hernández Hernández is appointed." + REFNOTE),
"401915285": dict(
 news="**Barcelona:** De Jong (calf), Espart (ankle), Pedri (thigh) and Yamal (hamstring) are out; Cancelo and Christensen (both muscular) are doubtful. Predicted XI: Joan García; Koundé, Cubarsí, Eric García, Gerard Martín; Rodri, Gavi; Fermín López, Olmo, Gordon; Raphinha. **Man City:** nobody is listed as unavailable; Cherki (illness) and Kovačić (quad) are doubtful. Predicted XI: Donnarumma; Nunes, Guéhi, Gvardiol, O'Reilly; Bouaddi, Anderson; Ndiaye, Fernández, Semenyo; Haaland.",
 src=UEFA + ", [Yahoo Sports (referee)](https://sports.yahoo.com/soccer/articles/match-officials-clement-turpin-referee-085655833.html), " + REFS,
 tactics="The blend has Barcelona ahead at home (51% to win, 22% draw, 27% City) on 2.14 expected goals to 1.53. Barcelona lose Pedri, De Jong and Yamal (attack cut 9%, defence 3%, my judgment). City have a clean list and Haaland leading the line.",
 gap="**Gap toward Barcelona.** My model has Barcelona at 55% and City 23%; the market has Barcelona 47% and City 30%. The market respects City's depth and unchanged XI more than my numbers do, so City at about 27% is the blend.",
 traps="**'Barcelona are depleted, so back City.'** The model still prices Barcelona as the home favourite, but the margin is thin. **Both teams to score** is 70% in the sim; a clean sheet either way is unlikely.",
 ext="Clément Turpin is appointed." + REFNOTE),
"401915284": dict(
 news="**Bayern:** Gnabry (thigh), Laimer (ankle), Kane (ankle), Musiala (thigh), Neuer (foot) and Saibari (ankle) are out; Upamecano (knee) and Urbig (concussion) are doubtful. Predicted XI: Ulreich; Stanišić, Tah, Kim, Brown; Kimmich, Pavlović; Olise, Karl, Luis Díaz; Codjo-Evora. **Slavia:** Chaloupek, Diakité, Moses, Ouanda, Provod and Šturm are out; nobody is doubtful. Predicted XI: Markovič; Holeš, Zima, N'Guessan; Vlček, Sadílek, Nowak, Jurásek; Ayaosi, Suleiman; Chytil.",
 src=UEFA + ", [WhoScored preview](https://www.whoscored.com/matches/2029112/preview/europe-champions-league-2026-2027-bayern-munich-slavia-prague), " + REFS,
 tactics="Bayern are strong favourites at home even without Kane and Musiala: the blend has 2.99 expected goals to 0.87, with 2-0, 3-0 and 2-1 the top scorelines. The model's own number is lower (2.73) than the market's (3.18) because of the absences (attack cut 12%, judgment).",
 gap="Model and market agree on the result (Bayern 78% vs 80%). The market expects more Bayern goals than my model does. Slavia are rated from a league prior plus Champions League games (no Czech feed), so I lean on the market.",
 traps="**'Bayern are weakened.'** They are, but Slavia are weaker still and also have six players out. **Big handicap lines:** the market's higher goal total is the place the two views differ.",
 ext="Goga Kikacheishvili is appointed." + REFNOTE + " Slavia's gap in my data is a coverage hole, not real rest."),
"401915371": dict(
 news="**Man United:** Baleba (hamstring), Lisandro Martínez (unspecified), Šeško (shin), Tielemans (suspended), Ugarte (knee) and Yoro (hamstring) are out; Mainoo (illness), Maguire (unspecified), Rashford (hip) and Shaw (leg) are doubtful. Predicted XI: Lammens; Dalot, De Ligt, Maguire, Mazraoui; Mount, Andrey Santos; Diallo, Fernandes, Mbeumo; Cunha. **Leipzig:** Estève (face), Ouédraogo (shoulder) and Seiwald (calf) are out. Predicted XI: Vandevoordt; Baku, Orbán, Lukeba, Raum; El Aynaoui, Banzuzi; Gruda, Baumgartner, Nusa; Cardoso.",
 src=UEFA + ", " + REFS,
 tactics="The blend is close: United 43%, draw 23%, Leipzig 34%, on 1.99 expected goals to 1.76 (both teams to score 72%). United's midfield and centre-back lists are long, and their predicted XI uses Mount and Andrey Santos in midfield and De Ligt and Maguire at the back. Fernandes takes the penalties (judgment, carried over).",
 gap="**Gap toward Leipzig.** My model has Leipzig at 40% and United 36%; the market has United 47% and Leipzig 30%. My model counts United's long absence list as costly; the market prices the Old Trafford home edge higher. The blend is 43/23/34.",
 traps="**'United at home.'** Home advantage is real in my numbers but United's own list is six out and four doubtful. **Leipzig's list is short**, so their number moves less if the line-ups change.",
 ext="Davide Massa is appointed." + REFNOTE),
"401915287": dict(
 news="**Napoli:** Lobotka (ankle), Meret (back), Neres (muscle), Alisson Santos (thigh) and Vergara (thigh) are out; De Bruyne (muscle) is doubtful. Predicted XI: Milinković-Savić; Di Lorenzo, Beukema, Rrahmani, Spinazzola; Anguissa, Gilmour, McTominay; Politano, Højlund, Lang. **Club Brugge:** Ordóñez (foot) is out; nobody is doubtful. Predicted XI: Sommer; Sabbe, Spileers, Mechele, Seys; Vetlesen, Potts, Vanaken; Forbs, Tresoldi, Lemaréchal.",
 src=UEFA + ", " + REFS,
 tactics="Napoli are modest favourites at home: 2.20 expected goals to 1.48 in the blend (53% Napoli, 22% draw, 25% Brugge), with 1-1, 2-1 and 2-2 the top scorelines. Brugge have only one absence while Napoli miss five, including Lobotka and Neres (attack cut 4%, defence 2%, my judgment).",
 gap="Model and market agree: Napoli 53% vs 52%, Brugge 24% vs 25%.",
 traps="**'Napoli are comfortable.'** Both teams to score is 70% in the sim, and the home win is only a bit over half. **De Bruyne's doubt** matters for chance creation; the predicted XI doesn't start him.",
 ext="Felix Zwayer is appointed." + REFNOTE),
}

# Favourite underdog of the slate (shown on the web page and in the report summary).
UNDERDOG_PICK = dict(eid="401915371", team="RB Leipzig", why=(
    "Leipzig are away at Old Trafford and my model has them at 40% to win against a no-vig market price of about 30%; "
    "the blend (34%) sits between the two. United have six players out (including Tielemans, suspended) and four doubtful, "
    "and Leipzig's list is short. Both clubs have domestic opponent-adjusted xG data. The gap rests on how much United's "
    "absences cost, which is a judgment call. This is a lead to price-check, not a proven edge."))
