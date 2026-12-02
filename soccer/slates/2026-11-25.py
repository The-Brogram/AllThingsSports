# Slate inputs for 2026-11-25 (Matchday 5, Wednesday). Judgment calls and team news; see report sources.
import datetime as dt
TODAY = dt.date(2026, 11, 25)
# Referee card factor (judgment). Only two Wednesday appointments could be confirmed (Lambrechts, Oliver);
# the rest are not confirmed, so they get a neutral 1.00. Oliver was a low-card referee last matchday (2.57 yellows/game).
TBC = "Not confirmed"
REF = {TBC: 1.00, "Erik Lambrechts": 1.00, "Michael Oliver": 0.88}

MATCHES = [  # id, home(ESPN), away(ESPN), home fd name, away fd name, home league, away league, neutral, referee, ko ET
 ("401915378", "Sabah FK", "Barcelona", None, "Barcelona", "AZE", "SP1", False, TBC, "12:45 PM"),
 ("401915293", "Slavia Prague", "Villarreal", None, "Villarreal", "CZE", "SP1", False, TBC, "12:45 PM"),
 ("401915291", "Atlético Madrid", "Viking FK", "Ath Madrid", None, "SP1", "NOR", False, "Erik Lambrechts", "3:00 PM"),
 ("401915292", "Club Brugge", "Liverpool", "Club Brugge", "Liverpool", "B1", "E0", False, TBC, "3:00 PM"),
 ("401915376", "Internazionale", "VfB Stuttgart", "Inter", "Stuttgart", "I1", "D1", False, TBC, "3:00 PM"),
 ("401915377", "Lille", "Bayern Munich", "Lille", "Bayern Munich", "F1", "D1", False, TBC, "3:00 PM"),
 ("401915374", "Paris Saint-Germain", "AS Roma", "Paris SG", "Roma", "F1", "I1", False, TBC, "3:00 PM"),
 ("401915375", "Shakhtar Donetsk", "Fenerbahce", None, "Fenerbahce", "UKR", "T1", True, "Michael Oliver", "3:00 PM"),
 ("401915373", "Sporting CP", "Manchester United", "Sp Lisbon", "Man United", "P1", "E0", False, TBC, "3:00 PM"),
]
# Team news from UEFA's Matchday 5 team-news page (updated 25 Nov), plus club press conferences.
# Value = chance the player is available at all.
OUT_LIST = {
 "Sabah FK": {"Aden McCarthy": 0, "Khaibulaev": .5},
 "Barcelona": {"Andreas Christensen": 0, "Espart": 0, "Rodri": 0, "Lamine Yamal": 0},
 "Slavia Prague": {"Chaloupek": 0, "David Moses": 0, "Ouanda": 0, "Piták": 0, "Lukáš Provod": .2, "Šturm": 0},
 "Villarreal": {"Akhomach": 0, "Alassane": 0, "Juan Foyth": 0, "Gerard Moreno": 0, "Saliba": 0},
 "Atlético Madrid": {"Ademola Lookman": 0, "Romero": 0},
 "Viking FK": {"Anders Baertelsen": 0, "Sondre Bjorshol": 0, "Nick D'Agostino": 0, "Martin Ove Roseth": 0, "Veton Berisha": .5, "Haugen": .5},
 "Club Brugge": {"Joel Ordóñez": 0, "Virgili": 0},
 "Liverpool": {"Conor Bradley": 0, "Hugo Ekitike": 0, "Cody Gakpo": 0, "Jaroš": 0, "Giovanni Leoni": 0, "Ryan Gravenberch": .3},
 "Internazionale": {"Ange-Yoan Bonny": 0, "Hakan Çalhanoğlu": 0},
 "VfB Stuttgart": {"Jaquez": .5, "Sauer": .5, "Angelo Stiller": .5},
 "Lille": {"Tiago Santos": 0, "Nianzou": 0},
 "Bayern Munich": {"Alphonso Davies": 0, "Serge Gnabry": 0, "Harry Kane": 0, "Manuel Neuer": 0, "Saibari": 0,
                   "Luis Díaz": .5, "Michael Olise": .5},
 "Paris Saint-Germain": {"Désiré Doué": 0, "Khvicha Kvaratskhelia": 0},
 "AS Roma": {"Lorenzo Pellegrini": 0, "Balerdi": .5, "Devyne Rensch": .5},
 "Shakhtar Donetsk": {"Kauã Elias": 0, "Marlon Santos": 0, "Mendoza": 0},
 "Fenerbahce": {"Nathan Aké": 0, "Marco Asensio": 0},
 "Sporting CP": {"Zeno Debast": 0, "Nuno Santos": 0},
 "Manchester United": {"Carlos Baleba": 0, "Matheus Cunha": 0, "Marcus Rashford": 0, "Manuel Ugarte": 0, "Benjamin Sesko": 0, "Luke Shaw": .6},
}
# Predicted XIs from UEFA's team-news page (surnames; 10+ names = full XI, which also demotes everyone else).
XI = {
 "Sabah FK": ["Pokatilov", "Zedadka", "Dashdamirov", "Solvet", "Puchacz", "Lepinjica", "Rakhmonaliev", "Queiroz", "Parris", "Nwachukwu", "Mickels"],
 "Barcelona": ["García", "Koundé", "De Jong", "Martín", "Cancelo", "Bernal", "Pedri", "Adeyemi", "Fermín", "Gordon", "Raphinha"],
 "Slavia Prague": ["Markovič", "Holeš", "Zima", "N'Guessan", "Vlček", "Sadílek", "Nowak", "Jurásek", "Ayaosi", "Suleiman", "Chytil"],
 "Villarreal": ["Gulácsi", "Mouriño", "Logan Costa", "Veiga", "Romero", "Comesaña", "Gueye", "Buchanan", "Moleiro", "Oluwaseyi", "Mikautadze"],
 "Atlético Madrid": ["Oblak", "Llorente", "Le Normand", "Hancko", "Grimaldo", "Simeone", "Barrios", "Cardoso", "Baena", "Sørloth", "Alvarez"],
 "Viking FK": ["Østbø", "Heggheim", "Stensness", "Falchener", "Auklend", "Bjørdal", "Bell", "Askildsen", "Christiansen", "Botheim", "Tripić"],
 "Club Brugge": ["Sommer", "Sabbe", "Spileers", "Mechele", "Seys", "Forbs", "Vetlesen", "Potts", "Vanaken", "Lemaréchal", "Tresoldi"],
 "Liverpool": ["Alisson", "Araújo", "Jacquet", "van Dijk", "Tsimikas", "Mac Allister", "Szoboszlai", "Barcola", "Wirtz", "Ngumoha", "Isak"],
 "Internazionale": ["Josep Martínez", "Bisseck", "Akanji", "Carlos Augusto", "Spence", "Barella", "Sučić", "Zieliński", "Dimarco", "Esposito", "Lautaro Martínez"],
 "VfB Stuttgart": ["Bredlow", "Hendriks", "Chabot", "Mittelstädt", "Leweling", "Prömel", "Karazor", "Führich", "Undav", "Demirović", "El Khannouss"],
 "Lille": ["Özer", "Goffi", "Ngoy", "Alexsandro", "Perraud", "André", "Bentaleb", "Mbappé", "Mukau", "Haraldsson", "Ueda"],
 "Bayern Munich": ["Urbig", "Laimer", "Upamecano", "Tah", "Stanisic", "Kimmich", "Pavlovic", "Binder", "Bischof", "Brown", "Karl"],
 "Paris Saint-Germain": ["Safonov", "Hakimi", "Marquinhos", "Pacho", "Nuno Mendes", "Zaïre-Emery", "Vitinha", "Fabián Ruiz", "Akliouche", "Dembélé", "Mayulu"],
 "AS Roma": ["Svilar", "Mancini", "N'Dicka", "Hermoso", "Molina", "Cristante", "Koné", "Wesley", "Mora", "Malen", "Soulé"],
 "Shakhtar Donetsk": ["Riznyk", "Tobias", "Bondar", "Matviyenko", "Pedro Henrique", "Nazaryna", "Alisson Santana", "Ocheretko", "Marlon Gomes", "Newertton", "Meirelles"],
 "Fenerbahce": ["Ederson", "Semedo", "Škriniar", "Oppong", "Brown", "Yüksek", "Guendouzi", "Kanté", "Greenwood", "Kahveci", "Muriqi"],
 "Sporting CP": ["Rui Silva", "Fresneda", "Inácio", "Quaresma", "Araújo", "Andersen", "Altimira", "Catamo", "Zalazar", "Irankunda", "Suárez"],
 "Manchester United": ["Lammens", "Yoro", "Maguire", "Martínez", "Dalot", "Mainoo", "Tielemans", "Mbeumo", "Fernandes", "Dorgu", "Zirkzee"],
}
# Official line-ups replace the predicted XIs once they post (code/pull_xi.py writes this file).
import json as _json, os as _os
_xc = _os.path.join(_os.path.dirname(_os.path.abspath("data")), "data", "2026-11-25", "xi_confirmed.json")
CONFIRMED = _json.load(open(_xc)) if _os.path.exists(_xc) else {}
XI.update(CONFIRMED)
# Penalty takers (judgment, not verified for 2026-27). Only clubs with a clear first choice.
PEN = {"Manchester United": "Fernandes", "Internazionale": "Lautaro Martínez", "Atlético Madrid": "Alvarez", "Barcelona": "Raphinha"}
PEN_SHARE = 0.08

# Judgment: (attack, defence) multipliers for confirmed absences. Bayern lose Kane, Neuer, Davies and Gnabry,
# with Díaz and Olise doubtful; Barcelona lose Yamal; PSG lose Doué and Kvaratskhelia; United lose Cunha and Šeško.
LINEUP_ADJ = {"Barcelona": (0.93, 1.02), "Slavia Prague": (0.93, 1.02), "Villarreal": (0.95, 1.02), "Atlético Madrid": (0.98, 1.00),
              "Viking FK": (0.95, 1.02), "Club Brugge": (0.96, 1.01), "Liverpool": (0.96, 1.02), "Internazionale": (0.98, 1.01),
              "Bayern Munich": (0.86, 1.04), "Lille": (0.99, 1.01), "Paris Saint-Germain": (0.94, 1.00), "AS Roma": (0.98, 1.00),
              "Shakhtar Donetsk": (0.96, 1.00), "Fenerbahce": (0.97, 1.01), "Manchester United": (0.93, 1.01), "Sporting CP": (0.99, 1.01)}

# ---- report inputs ----
MATCHDAY = 5
DATE_LABEL = "Wednesday 25 November 2026"
DATE_SHORT = "Wed 25 Nov 2026"
SLATE_LINE = "2 at 12:45 ET (17:45 UTC) and 7 at 15:00 ET (20:00 UTC). **Data cutoff:** about 15:00 UTC, 25 Nov 2026. No match had started. **Rerun 13:50 ET** for the seven 3:00 games with UEFA's confirmed line-ups and fresh prices; the 12:45 games kept their pre-kick-off numbers."
PRICE_TIME = "25 Nov 2026: 12:45 games about 14:15–15:00 UTC; 3:00 games about 18:48 UTC"
NEUTRAL_NOTE = " (neutral venue, Shakhtar listed as home)"
MARKET_SIDE = {"401915378", "401915293", "401915291", "401915375"}   # trust the market on team markets here
DATA_SUSPECT = set()                         # box-score data unreliable: no value picks, no corners

NOTES = {
"401915378": dict(
 news="**Sabah:** Aden McCarthy is suspended and Khaibulaev is doubtful (knock). Predicted XI: Pokatilov; Zedadka, Dashdamirov, Solvet, Puchacz; Lepinjica, Rakhmonaliev, Du Queiroz; Parris, Nwachukwu; Mickels. **Barcelona:** Lamine Yamal (ankle), Rodri (hamstring), Christensen and Espart are out. Predicted XI: Joan García; Koundé, De Jong, Gerard Martín, Cancelo; Bernal, Pedri; Adeyemi, Fermín López, Gordon; Raphinha.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Sports Mole](https://www.sportsmole.co.uk/football/barcelona/champions-league/team-news/sabah-vs-barcelona-injury-suspension-list-predicted-xis_609692.html)",
 tactics="Barcelona have the best domestic attack on the slate: 3.24 xG for and 1.04 against per match in LaLiga (verified, opponent-adjusted attack 2.11× the league average). In the UCL they've won 3 of 4, with 1.8 to 2.9 proxy xG in every game; the loss was 2–4 at PSG. Sabah have lost 3 of 4 (4–10), conceding 2.2 to 2.7 proxy xG in each game, and average about a third of the ball. Raphinha takes over the attack's focus without Yamal (50% to score in the sim).",
 gap="I have no domestic data for Sabah (Azerbaijan), so I trust the market. My model has Barcelona higher (3.90 expected goals vs the market's 3.17); the blend is 0.89–3.45.",
 traps="**'Yamal is out, so Barcelona are weaker.'** They still have Raphinha, Fermín, Gordon and Adeyemi, against the weakest team in the table. **Barcelona −3.5.** Winning by 4+ is far less likely than winning; the sim has 0-3, 1-3 and 0-2 as the top scorelines.",
 ext="Sabah have a 21-day gap in my data, which is a coverage hole (no Azerbaijani league feed), not real rest. Barcelona have had 3 days of rest and a long trip to Baku. Referee not confirmed (neutral card factor)."),
"401915293": dict(
 news="**Slavia:** Moses, Šturm, Chaloupek, Ouanda and Piták are out, and Provod is doubtful (knee). Predicted XI: Markovič; Holeš, Zima, N'Guessan; Vlček, Sadílek, Nowak, Jurásek; Ayaosi, Suleiman; Chytil. **Villarreal:** Gerard Moreno, Foyth, Akhomach, Alassane and Saliba are out. Mouriño misses the next match if booked. Predicted XI: Gulácsi; Mouriño, Logan Costa, Renato Veiga, Carlos Romero; Comesaña, Gueye; Buchanan, Moleiro, Oluwaseyi; Mikautadze.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Squawka](https://www.squawka.com/us/?p=102819)",
 tactics="Both teams need points: Slavia are 34th (1 point) and Villarreal 29th (3). Villarreal's domestic numbers are solid (1.86 xG for, 1.23 against), but they've conceded 14 in 4 UCL games, including 0–6 at home to PSG. Slavia have created reasonably in Europe (1.5 to 2.2 proxy xG for) but have no win, and their injury list hits midfield and attack.",
 gap="**Moderate gap.** My model has Villarreal at 55%; the market has 42%. My Slavia rating rests on a league prior plus 4 UCL games (no Czech feed), so I lean on the market here; the blend is 27/25/48.",
 traps="**Villarreal's 14 goals conceded.** Six came in one game against PSG, the best attack in the competition. **Slavia at the Fortuna Arena.** They're winless at home in this campaign (2–3 vs Lens, 1–2 vs Arsenal).",
 ext="Slavia's 21-day gap is a data hole (no Czech league feed). Villarreal have had 3 days of rest after a LaLiga match. Referee not confirmed (neutral card factor)."),
"401915291": dict(
 news="**Atlético:** Lookman (knee) and Romero (muscular) are out. Confirmed XI: Jan Oblak, Johnny Cardoso, Koke, Kang-in Lee, Alexander Sørloth, Álex Baena, Marcos Llorente, Dávid Hancko, Julián Alvarez, Alejandro Grimaldo, Robin Le Normand. **Viking:** Baertelsen, Bjørshol, D'Agostino and Roseth are out; Berisha and K. Haugen are doubtful. Confirmed XI: Ľubomír Belko, Herman Haugen, Henrik Heggheim, Gianni Stensness, Kristoffer Askildsen, Zlatko Tripić, Henrik Bjørdal, Erik Botheim, Henrik Falchener, Simen Kvia-Egeskog, Tobias Moi.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Particle (referee)](https://particle.news/story/atltico-de-madrid-to-host-viking-in-champions-league-matchday-5)",
 tactics="Atlético's LaLiga numbers are strong: 1.81 xG for and 1.08 against, with 0.77 goals against per match (verified). In the UCL they've been flat: 1-1-2, never above 1.37 proxy xG. Viking score a lot (16 in their last 5) but concede big chances to good teams: 2.65 proxy xG to Bayern and 2.68 to Villa. Álvarez is the main scorer threat (50% in the sim) and on penalties.",
 gap="Model and market agree on the result (Atlético 77% vs 86%). The market expects more goals from Atlético (3.25 vs 2.88). I have no xG feed for Norway, so I lean on the market.",
 traps="**Viking's 3–3 with Bayern.** They were out-created 1.19 to 2.65 in proxy xG. **'Atlético rotate after a league game.'** The confirmed XI is close to full strength: Koke and Kang-in Lee start in place of Simeone and Barrios.",
 ext="Atlético have had 3 days of rest and Viking 4. Erik Lambrechts is reported as referee (no card adjustment)."),
"401915292": dict(
 news="**Brugge:** Ordóñez (metatarsal fracture) and Virgili (groin) are out. Confirmed XI: Yann Sommer, Nicolò Tresoldi, Freddie Potts, Carlos Forbs, Hugo Vetlesen, Hans Vanaken, Brandon Mechele, Jorne Spileers, Kyriani Sabbe, Joaquin Seys, Félix Lemaréchal. **Liverpool:** Gakpo (calf), Ekitiké (Achilles), Bradley, Leoni and Jaroš are out, and Gravenberch is doubtful (heel). Confirmed XI: Alisson Becker, Jérémy Jacquet, Milos Kerkez, Florian Wirtz, Dominik Szoboszlai, Alexander Isak, Víctor Muñoz, Bradley Barcola, Jeremie Frimpong, Ronald Araújo, Trey Nyoni.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Liverpool.com](https://www.liverpool.com/liverpool-fc-news/features/liverpool-injury-news-club-brugge-34962548), [Sports Mole](https://www.sportsmole.co.uk/football/club-brugge/champions-league/team-news/brugge-vs-liverpool-injury-suspension-list-predicted-xis_609719.html)",
 tactics="Two 9-point teams, 10th and 11th. Brugge have the stronger domestic attack (2.33 xG for per match, opponent-adjusted 1.54× the Belgian average) but concede a lot in Europe: 2.1 to 3.5 proxy xG against in every UCL game, including 2.92 at PSV in a 2–1 win. Liverpool have scored 14 in 4 UCL games and concede 1.25 xG per match in the EPL. Expect chances at both ends (BTTS 69% in the sim).",
 gap="Model and market agree: Liverpool 56% vs 58%, Brugge 22% vs 21%.",
 traps="**Brugge's 4–3 at Inter and 2–1 at PSV.** They were out-created in both (2.22 vs 3.52 and 1.03 vs 2.92). **Liverpool's injury list.** The confirmed XI keeps Isak, Wirtz and Szoboszlai, but van Dijk and Mac Allister don't start.",
 ext="Brugge have had 4 days of rest and Liverpool 3. Referee not confirmed (neutral card factor)."),
"401915376": dict(
 news="**Inter:** Çalhanoğlu (thigh) and Bonny (thigh) are out. Confirmed XI: Josep Martínez, Petar Sučić, Marcus Thuram, Henrikh Mkhitaryan, Nicolò Barella, Manuel Akanji, Carlos Augusto, Yann Bisseck, Pio Esposito, Alessandro Bastoni, Djed Spence. Lautaro Martínez, Zieliński and Dimarco don't start. **Stuttgart:** no absentees; Jaquez (rib), Sauer and Stiller are doubtful. Confirmed XI: Dennis Seimen, Ramon Hendriks, Josha Vagnoman, Maximilian Mittelstädt, Ermedin Demirović, Chris Führich, Bilal El Khannouss, Jeff Chabot, Nikolas Nartey, Finn Jeltsch, Yanik Spalt. Heavy rotation: Bredlow, Leweling, Prömel, Karazor and Undav don't start.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Squawka](https://www.squawka.com/us/?p=102822)",
 tactics="Inter's Serie A numbers are among the best here: 2.68 xG for and 1.15 against per match (opponent-adjusted attack 1.66). Stuttgart's defence is the weak point: 2.21 xG against per match in the Bundesliga (verified), though they've conceded only 4 in 4 UCL games. Lautaro Martínez is not in the confirmed XI, so Thuram is Inter's main scorer threat (34% in the sim); with Lautaro and Çalhanoğlu both not starting, the penalty taker is unclear.",
 gap="Model and market agree (Inter 62% vs 67%).",
 traps="**Stuttgart's 4 conceded in 4 UCL games.** Their domestic xG against (2.21) says that's running well below their chances allowed. **Inter's 3–4 home loss to Brugge.** Inter out-created them 3.52 to 2.22 in proxy xG.",
 ext="Inter have had 3 days of rest and Stuttgart 4. Referee not confirmed (neutral card factor)."),
"401915377": dict(
 news="**Lille:** Tiago Santos (knee) and Nianzou are out. Confirmed XI: Berke Özer, Nathan Ngoy, Alexsandro, Nabil Bentaleb, Ethan Mbappé, Hákon Haraldsson, Ngal'Ayel Mukau, Ayase Ueda, Benjamin André, Calvin Verdonk, Maxima Goffi. **Bayern:** Kane (ankle), Neuer (foot), Davies, Gnabry and Saibari are out, and Luis Díaz and Olise are doubtful. Confirmed XI: Jonas Urbig, Dayot Upamecano, Minjae Kim, Joshua Kimmich, Tom Bischof, Nathaniel Brown, Hiroki Ito, Konrad Laimer, Lennart Karl, Josip Stanišić, Aleksandar Pavlović.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Squawka](https://www.squawka.com/us/?p=102845)",
 tactics="Bayern have the best domestic numbers on the slate after Barcelona: 3.22 xG for and 0.98 against per match. But this is a heavily weakened side, with no Kane, no Neuer and possibly no Olise or Díaz, so I cut their attack by 14% (judgment). Lille are 35th with 1 point and have created little in Europe (0.25 to 1.62 proxy xG). Domestically they're tight (0.73 goals against) but blunt (1.28 xG for).",
 gap="Model and market agree after my absence adjustment (Bayern 57% vs 59%). The market already prices the injuries: it has Bayern at 1.92 expected goals, well below their usual level.",
 traps="**Bayern's name.** The XI without Kane, Neuer, Olise and Díaz is much weaker than the badge. **Bayern −1.5.** Bayern win by 2+ only about a third of the time in the sim, and 1-1, 0-2 and 0-1 are the top scorelines.",
 ext="Lille have had 4 days of rest and Bayern 5. Referee not confirmed (neutral card factor). Low-total match: under 2.5 is close to a coin flip (51% over)."),
"401915374": dict(
 news="**PSG:** Doué (knee) and Kvaratskhelia (knee) are out. Confirmed XI: Matvei Safonov, Achraf Hakimi, Illia Zabarnyi, Fabián Ruiz, Ferran Torres, Maghnes Akliouche, Vitinha, Senny Mayulu, Nuno Mendes, Willian Pacho, João Neves. **Roma:** Pellegrini (hamstring) is out; Balerdi (ankle) and Rensch are doubtful. Confirmed XI: Mile Svilar, Evan N'Dicka, Santiago Castro, Marten de Roon, Manu Koné, Matías Soulé, Nahuel Molina, Mario Hermoso, Gianluca Mancini, Wesley França, Niccolò Pisilli.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Squawka](https://www.squawka.com/us/?p=102849)",
 tactics="PSG are 4-0 in the UCL with 20 goals and 2.3 to 4.1 proxy xG in every game. Domestically they have 2.55 xG for and 1.16 against. Roma are better than their UCL record: 2.44 xG for per match in Serie A and 19 goals in their last 5, but their defence is average (opponent-adjusted 1.02). Both sides should create; BTTS is 68% in the sim.",
 gap="**Moderate gap.** My model gives Roma more (1.57 expected goals, 26% to win) than the market does (1.25, 17%). The market leans on PSG's European dominance; my number leans on Roma's Serie A xG. The blend is 59/21/20.",
 traps="**PSG without Doué and Kvaratskhelia.** Dembélé and Marquinhos don't start either (Ferran Torres and Zabarnyi do), so this is a weaker PSG than the badge. The market barely moved on the line-up. **Roma's 4–0 over Slovan.** It came against the weakest side in the competition.",
 ext="Both teams have had 4 days of rest. Referee not confirmed (neutral card factor). Low corner expectation (41% over 8.5)."),
"401915375": dict(
 news="**Shakhtar:** Kauã Elias (fractured leg), Marlon Santos and Mendoza are out. Marlon Gomes misses the next match if booked. Confirmed XI: Dmytro Riznyk, Lassina Traoré, Valeriy Bondar, Marlon Gomes, Newertton, Pedro Henrique, Vinícius Tobías, Mykola Matviyenko, Oleh Ocheretko, Yehor Nazaryna, Alisson Santana. **Fenerbahçe:** Aké (hamstring) and Asensio (knee) are out. Confirmed XI: Ederson, Archie Brown, İsmail Yüksek, Kerem Aktürkoğlu, Mason Greenwood, Vedat Muriqi, Kojo Peprah Oppong, Nélson Semedo, Milan Škriniar, Oğuz Aydın, N'Golo Kanté.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Particle (venue and referee)](https://particle.news/story/shakhtar-donetsk-to-host-fenerbahe-at-stamford-bridge-in-champions-league-matchday-5)",
 tactics="A coin flip between two mid-table sides (Shakhtar 24th on 4 points, Fenerbahçe 22nd on 5). Shakhtar's UCL games are tight and low-event: 4 scored and 4 conceded, with proxy xG between 0.8 and 1.4 each way. Fenerbahçe's domestic attack is decent (1.85 xG for), but they've conceded 11 in 4 UCL games, including 0–6 at Villa. Greenwood and Muriqi are their main threats (about 21–22% each to score).",
 gap="I have no domestic data for Shakhtar (no Ukrainian feed), so I trust the market. My model leans slightly to Fenerbahçe (42% vs the market's 36%); the blend is 34/27/38.",
 traps="**Fenerbahçe's 3–2 win over Liverpool.** They were out-created 1.88 to 2.19. **'Shakhtar at home.'** This is at Stamford Bridge, a neutral ground, so there's no home edge in my numbers.",
 ext="Shakhtar's 22-day gap in my data is a coverage hole (no Ukrainian league feed). Fenerbahçe have had 4 days of rest. Michael Oliver is reported as referee: a low-card referee last matchday (judgment ×0.88)."),
"401915373": dict(
 news="**Sporting:** Debast and Nuno Santos are out. Confirmed XI: Kaique Pereira, Silas Andersen, Sergi Altimira, Geny Catamo, Maximiliano Araújo, Iván Fresneda, Gonçalo Inácio, Luis Guilherme, Eduardo Quaresma, Issa Doumbia, Luis Suárez. **Man United:** Matheus Cunha is suspended, and Šeško (shin, out until January), Baleba, Ugarte and Rashford (hip) are out. Shaw has travelled but is doubtful. Confirmed XI: Senne Lammens, Noussair Mazraoui, Harry Maguire, Lisandro Martínez, Bruno Fernandes, Joshua Zirkzee, Leny Yoro, Amad Diallo, Youri Tielemans, Bryan Mbeumo, Kobbie Mainoo.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-2223c67db015-c4f7874e074e-1000--champions-league-predicted-line-ups-matchday-5-team-news-/), [Sports Mole](https://www.sportsmole.co.uk/football/sporting-lisbon/champions-league/team-news/sporting-vs-man-utd-injury-suspension-list-predicted-xis_609674.html), [Sports Mole (Shaw)](https://www.sportsmole.co.uk/football/man-utd/champions-league/news/poch-issues-shaw-fitness-update-as-man-utd-boss-rejects-fragile-accusation_609787.html)",
 tactics="Sporting's Primeira Liga numbers are strong: 1.99 xG for and 0.78 against per match (opponent-adjusted defence 0.77). United's defence is the worst of any xG-rated club on the slate: 2.01 xG against and 2.09 goals against per match in the EPL, and they're 1-1-3 in their last 5 (7–15). Pochettino is in his third game. Bruno Fernandes takes the penalties and is a 30% scorer in the sim.",
 gap="**Gap toward Sporting.** My model has Sporting at 46%; the market has 38%. The market prices United's name and EPL pedigree; my numbers see a leaky United defence missing Cunha and Šeško. The blend is 41/25/34.",
 traps="**'United are a Premier League side.'** Their underlying defence has been the weakest of these 14 xG-rated clubs. **United's 3–2 over Roma.** United did out-create Roma (1.76 vs 0.99 proxy xG), but at home; away in the UCL they lost 0–2 at Atlético and 1–4 at Como.",
 ext="Sporting have 18 days since their last game I can verify (Portuguese league data ends 8 Nov; this may include a cup game my sources miss). United have had 3 days of rest after Anfield. Referee not confirmed (neutral card factor)."),
}

# Favourite underdog of the slate (shown on the web page and in the report summary).
UNDERDOG_PICK = dict(eid="401915373", team="Sporting CP", why=(
    "Sporting are at home and my model has them at 46% to win against a market price of about 36% (+165). "
    "United are missing Matheus Cunha (suspended), Šeško and Rashford, and their EPL defence has allowed 2.01 xG "
    "per match, the worst of the 14 xG-rated clubs on the slate. Sporting concede only 0.78 xG per match domestically "
    "and have won 3 of 4 in the UCL. This is a lead to price-check, not a proven edge."))
