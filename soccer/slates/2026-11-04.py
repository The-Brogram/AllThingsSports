# Slate inputs for 2026-11-04 (Matchday 4, Wednesday). Judgment calls and team news; see report sources.
import datetime as dt
TODAY = dt.date(2026, 11, 4)
# Referee card factor (judgment). Oliver: 2.57 yellows/game in 7 EPL games this season vs a 4.08 league average.
REF = {"Maurizio Mariani": 1.00, "Clément Turpin": 1.00, "Serdar Gözübüyük": 1.00, "Michael Oliver": 0.88,
       "Irfan Peljto": 1.00, "Marco Guida": 1.03, "Rohit Saggi": 1.00, "Tobias Stieler": 1.00, "Sander van der Eijk": 1.00}

MATCHES = [  # id, home(ESPN), away(ESPN), home fd name, away fd name, home league, away league, neutral, referee, ko ET
 ("401915383", "AEK Athens", "Real Madrid", "AEK", "Real Madrid", "G1", "SP1", False, "Maurizio Mariani", "12:45 PM"),
 ("401915382", "Fenerbahce", "Liverpool", "Fenerbahce", "Liverpool", "T1", "E0", False, "Clément Turpin", "12:45 PM"),
 ("401915304", "Borussia Dortmund", "Real Betis", "Dortmund", "Betis", "D1", "SP1", False, "Serdar Gözübüyük", "3:00 PM"),
 ("401915301", "FC Porto", "Napoli", "Porto", "Napoli", "P1", "I1", False, "Michael Oliver", "3:00 PM"),
 ("401915305", "Lens", "Como", "Lens", "Como", "F1", "I1", False, "Rohit Saggi", "3:00 PM"),
 ("401915303", "PSV Eindhoven", "Club Brugge", "PSV Eindhoven", "Club Brugge", "N1", "B1", False, "Irfan Peljto", "3:00 PM"),
 ("401915306", "RB Leipzig", "Manchester City", "RB Leipzig", "Man City", "D1", "E0", False, "Marco Guida", "3:00 PM"),
 ("401915381", "Slavia Prague", "Arsenal", None, "Arsenal", "CZE", "E0", False, "Tobias Stieler", "3:00 PM"),
 ("401915302", "Viking FK", "Sabah FK", None, None, "NOR", "AZE", False, "Sander van der Eijk", "3:00 PM"),
]
# Team news from previews dated 3-4 Nov. Value = chance the player is available at all.
OUT_LIST = {
 "AEK Athens": {"Thomas Strakosha": 0, "João Mário": .6, "Lazaros Rota": .6},
 "Real Madrid": {"Rodrygo": 0, "Raúl Asencio": 0, "Federico Valverde": .4, "Arda Güler": 0, "Aurélien Tchouaméni": 0},
 "Fenerbahce": {"Marco Asensio": 0, "Jayden Oosterwolde": 0, "Kojo Peprah Oppong": .3, "Nathan Aké": .5},
 "Liverpool": {"Jeremie Frimpong": 0, "Giovanni Leoni": 0, "Conor Bradley": 0, "Hugo Ekitike": 0, "Ryan Gravenberch": 0},
 "Borussia Dortmund": {"Emre Can": 0, "Giannis Konstantelias": 0, "Justin Lerma": 0, "Kauã Prates": 0},
 "Real Betis": {"Cucho Hernández": 0, "Júnior Firpo": 0, "Facundo Bernal": 0, "Álvaro Fidalgo": .5},
 "FC Porto": {"Vasco Sousa": 0, "William Gomes": 0, "Chris Smalling": 0},
 "Napoli": {"Giovanni Di Lorenzo": 0, "Mathías Olivera": 0, "Stanislav Lobotka": 0, "David Neres": 0, "Kevin De Bruyne": .7},
 "Lens": {"Odsonne Édouard": 0, "Ismaëlo Ganiou": 0, "Maik Nawrocki": 0, "Abdallah Sima": 0},
 "Como": {"Moise Kean": 0, "Trevoh Chalobah": 0, "Jesús Rodríguez": 0, "Assane Diao": 0, "Jayden Addai": .3},
 "PSV Eindhoven": {"Paul Wanner": 0, "Adamo Nagalo": 0, "Sam Lammers": 0, "Alassane Pléa": 0, "Jerdy Schouten": 0,
                   "Sami Ouaissa": 0, "Sven Mijnans": .3},
 "Club Brugge": {"Joel Ordóñez": 0},
 "RB Leipzig": {"Assan Ouédraogo": 0, "Marc Guiu": 0, "Maxime Estève": .5},
 "Manchester City": {"Antoine Semenyo": 0},
 "Slavia Prague": {"Tomáš Chorý": 0, "Igoh Ogbu": 0, "Hamidou Kanté": 0, "Elias Pitak": 0, "Ivan Schranz": .5,
                   "Lukáš Provod": .5, "Ange N'Guessan": .5},
 "Arsenal": {"Bukayo Saka": 0, "William Saliba": .6, "Eberechi Eze": .5},
 "Viking FK": {"Anders Baertelsen": 0, "Veton Berisha": 0, "Sondre Bjorshol": 0, "Nick D'Agostino": 0, "Martin Ove Roseth": 0},
 "Sabah FK": {"Veljko Simic": .5},
}
# Predicted XIs reported in previews (10+ names = full XI, which also demotes everyone else).
XI = {
 "Real Madrid": ["Courtois", "Dumfries", "Rüdiger", "Huijsen", "Carreras", "Camavinga", "Mbappé", "Vinícius", "Bellingham", "Diomande"],
 "AEK Athens": ["Brignoli", "Moukoudi", "Relvas", "Pilios", "Majer", "Arriaga", "Marin", "Jović", "Varga"],
 "Fenerbahce": ["Ederson", "Semedo", "Škriniar", "Archie Brown", "Levent Mercan", "Kanté", "Guendouzi", "Greenwood", "Kahveci", "Oğuz Aydın", "Muriqi"],
 "Liverpool": ["Alisson", "Gomez", "van Dijk", "Jacquet", "Kerkez", "Szoboszlai", "Mac Allister", "Ngumoha", "Wirtz", "Barcola", "Isak"],
 "Borussia Dortmund": ["Kobel", "Anton", "Schlotterbeck", "Ryerson", "Svensson", "Guirassy", "Jobe Bellingham", "Fábio Silva"],
 "Real Betis": ["Vallés", "Antony", "Isco", "Ezzalzouli", "Parrott"],
 "FC Porto": ["Diogo Costa", "Froholdt", "Gabri Veiga", "Pepê", "Borja Sainz"],
 "Napoli": ["Meret", "Politano", "Lang", "Højlund", "Giovane"],
 "Lens": ["Risser", "Thorgan Hazard", "Ivanović", "Baidoo"],
 "Como": ["Butez", "Nico Paz", "Baturina", "Douvikas"],
 "PSV Eindhoven": ["Kovář", "Dest", "Geertruida", "Gąsiorowski", "Kostić", "Mauro Júnior", "Sano", "Perišić", "Til", "Bajraktarević"],
 "Club Brugge": ["Sommer", "Sabbe", "Spileers", "Mechele", "Seys", "Vanaken", "Potts", "Lemaréchal", "Virgili", "Forbs", "Tresoldi"],
 "RB Leipzig": ["Vandevoordt", "Baku", "Orbán", "Lukeba", "Raum", "Nusa", "Rômulo", "Gruda"],
 "Manchester City": ["Donnarumma", "Dias", "Guéhi", "Khusanov", "Nico González", "Foden", "Cherki", "Doku", "Haaland"],
 "Arsenal": ["Raya", "White", "Gabriel", "Hincapié", "Dowman", "Ødegaard", "Gyökeres"],
 "Viking FK": ["Christiansen", "Bøtheim", "Tripić"],
}
# Penalty takers (judgment, not verified for 2026-27). Only clubs with a clear first choice.
PEN = {"Real Madrid": "Mbappé", "Manchester City": "Haaland", "Borussia Dortmund": "Guirassy", "Arsenal": "Ødegaard"}
PEN_SHARE = 0.08

# Judgment: (attack, defence) multipliers for confirmed absences.
LINEUP_ADJ = {"Real Madrid": (0.96, 1.03), "Liverpool": (0.95, 1.03), "Fenerbahce": (0.95, 1.02), "Borussia Dortmund": (0.99, 1.02),
              "Real Betis": (0.94, 1.00), "FC Porto": (0.97, 1.03), "Napoli": (0.94, 1.04), "Lens": (0.92, 1.03), "Como": (0.92, 1.03),
              "PSV Eindhoven": (0.92, 1.04), "Club Brugge": (1.00, 1.02), "RB Leipzig": (0.97, 1.02), "Manchester City": (0.98, 1.00),
              "Slavia Prague": (0.92, 1.03), "Arsenal": (0.95, 1.03), "Viking FK": (0.93, 1.03)}

# ---- report inputs ----
DATE_LABEL = "Wednesday 4 November 2026"
DATE_SHORT = "Wed 4 Nov 2026"
SLATE_LINE = "2 at 12:45 ET (17:45 UTC) and 7 at 15:00 ET (20:00 UTC). **Data cutoff:** about 16:00 UTC, 4 Nov 2026. No match had started."
PRICE_TIME = "4 Nov 2026 about 15:55–16:05 UTC"
NEUTRAL_NOTE = " (neutral venue)"
MARKET_SIDE = {"401915383", "401915302"}   # trust the market on team markets here
DATA_SUSPECT = set()                         # box-score data unreliable: no value picks, no corners

NOTES = {
"401915383": dict(
 news="**AEK:** keeper Thomas Strakosha is out (hand), so Brignoli starts. João Mário and Lazaros Rota are doubtful (illness). **Real Madrid:** Rodrygo (knee) and Raúl Asencio are out, and Valverde is doubtful (hamstring). Mourinho has left Arda Güler and Tchouaméni out of the squad to rest them. Predicted XI: Courtois; Dumfries, Rüdiger, Huijsen, Carreras; Camavinga and one other; Diomande, Bellingham, Vinícius; Mbappé.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/real-madrid/champions-league/team-news/aek-vs-real-madrid-injury-suspension-list-predicted-xis_608273.html), [SI](https://www.si.com/soccer/aek-athens-vs-real-madrid-preview-predictions-lineups-11-4-26), [Goal](https://goal.com/en-us/betting/tips/aek-athens-vs-real-madrid-predictions-11-4-2026/A:blt601e3c3b5cc40be2)",
 tactics="AEK dominate the Greek league: 2.09 xG for and 0.73 against per match, with an opponent-adjusted defence of 0.50× the league average (verified, 8 games). In Europe they've been ordinary: 1.1 to 1.7 proxy xG for, and 5 conceded at Man City. Real are 5-0 in their last 5 and 3-0 in the UCL, with 2.1 to 2.6 proxy xG in every game. Mbappé is the focal point (55% to score in the sim). AEK's weakness is the backup keeper. Their path is a 4-4-2 low block and set pieces (judgment).",
 gap="**Large gap.** The market has Real at 2.95 expected goals; my model has 1.66. My Greek league value (−0.10) is too generous for a team that has dominated a weak league, so AEK's domestic numbers flatter them. I side with the market. Even with rotation, Real are much stronger.",
 traps="**'Mourinho rotates, so AEK have a shot.'** Resting Güler and Tchouaméni barely dents Real's attack: Mbappé, Vinícius and Bellingham all start. **AEK's home domestic record** comes against much weaker teams.",
 ext="Both teams have had 3 days of rest. AEK's stadium is loud, but there's no evidence-based adjustment beyond the standard home factor."),
"401915382": dict(
 news="**Fenerbahçe:** Marco Asensio and Jayden Oosterwolde are out, and Nathan Aké is doubtful (adductor). Interim coach Dirk Kuyt is in charge. **Liverpool:** Frimpong, Leoni, Bradley, Ekitike and Gravenberch are out. Szoboszlai is back. Predicted XI: Alisson; Gomez, van Dijk, Jacquet, Kerkez; Szoboszlai, Mac Allister; Ngumoha, Wirtz, Barcola; Isak.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/fenerbahce/champions-league/team-news/fenerbahce-vs-liverpool-injury-suspension-list-predicted-xis_608295.html), [Liverpool.com](https://liverpool.com/liverpool-fc-news/features/liverpool-lineup-fenerbahce-predicted-ngumoha-34859483), [Foot Africa](https://foot-africa.com/en/news/uefa-champions-league-fenerbahce-liverpool-probable-line-ups-1408898/)",
 tactics="Fenerbahçe are winless in 10 UCL games. They lost 6–0 at Villa, and their proxy xG in Europe is flat (1.37–1.48). Liverpool's league attack is ordinary: 1.46 xG per match, 1.22 goals. But they've scored 12 in 3 UCL games with 1.56 to 2.85 proxy xG. Expect Liverpool to control possession, with Fenerbahçe countering through Greenwood and crossing to Muriqi (judgment).",
 gap="The market (2.50) gives Liverpool more goals than my model does (1.88), mostly because of their 12 UCL goals and their EPL rating. The result probabilities are close: Fenerbahçe 20% model vs 17% market.",
 traps="**'Liverpool just lost to Arsenal.'** One league loss doesn't change much. **The Şükrü Saracoğlu atmosphere.** It's real, but Fenerbahçe are winless in 10 UCL games.",
 ext="Fenerbahçe have had 4 days of rest. Liverpool have had 3, plus the flight to Istanbul."),
"401915304": dict(
 news="**Dortmund:** Emre Can (ACL), Konstantelias (ACL), Lerma and Kauã Prates are out. Karetsas is back. Likely 3-4-2-1 with Guirassy up front. **Betis:** Cucho Hernández and Júnior Firpo are out, Facundo Bernal is suspended, and Fidalgo is doubtful (virus). Likely 4-2-3-1: Vallés; …; Antony, Isco, Ezzalzouli; Parrott.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/betis/champions-league/preview/dortmund-vs-betis-prediction-team-news-lineups_608279.html), [The Hard Tackle](https://thehardtackle.com/round-up/2026/11/03/borussia-dortmund-vs-real-betis-preview-prediction-probable-lineups-tactics-team-news-key-stats/), [FotMob](https://www.fotmob.com/matches/real-betis-vs-borussia-dortmund/2spidl)",
 tactics="Dortmund's results are better than their chances. Domestically they have 1.53 xG for and 1.40 against, but 1.75 goals for and 0.75 against, and their opponent-adjusted attack is below the Bundesliga average (0.90). Betis are 3-0 in the UCL and out-created all three opponents: 1.93–0.65, 2.02–1.37 and 2.81–1.02 in proxy xG. Their weakness is defence: 1.82 xG against per match in LaLiga. Signal Iduna Park is one of Europe's strongest home grounds.",
 gap="The market has Dortmund at 2.13 expected goals; my model has 1.59. The market also trusts Dortmund's results more than my xG does. I don't fully side with either, and the blend is 1.89–1.28.",
 traps="**Dortmund unbeaten in 8.** Their results are running ahead of their xG (goals against 0.75 vs xG against 1.40). **Betis' leaky LaLiga defence.** It hasn't shown up in Europe yet.",
 ext="Both teams have had 4 days of rest. The Yellow Wall is in full voice, and I added nothing beyond the standard home factor."),
"401915301": dict(
 news="**Porto:** Vasco Sousa (broken fibula), William Gomes (ankle) and Chris Smalling are out. Likely 4-3-3 with Diogo Costa, Froholdt, Gabri Veiga, Pepê and Borja Sainz. The striker is Samu or André Silva. **Napoli:** Di Lorenzo and Olivera are out, and one source also lists Lobotka and Neres. De Bruyne is doubtful and may start on the bench. Likely 3-5-2 with Meret, Politano, Lang, Højlund and Giovane.",
 src="[WhoScored](https://www.whoscored.com/articles/SPgmrva_KEyuBk508FOuzQ/show/cng111-20261104-fc-porto-vs-napoli-prediction-1793794905), [Foot Africa](https://foot-africa.com/en/news/porto-naples-probable-lineups-with-sanusi-and-anguissa-1409141/), [Sportsgambler](https://www.sportsgambler.com/betting-tips/football/porto-vs-napoli-prediction-lineups-odds-2026-11-04/)",
 tactics="Porto are 10-0 in the Primeira Liga with 2.21 xG for and 0.80 against, and only 4 goals conceded. But they're 0-0-3 in the UCL with poor numbers: 0.31–2.62 against City, 1.37–2.02 and 1.42–1.53. Napoli have lost 6 of their last 7 UCL away games, and they're missing their right-back, left-back and possibly Lobotka. Both teams sit below the playoff line (35th and 24th), so this matters to both.",
 gap="My model gives Napoli 1.37 expected goals; the market gives them 1.05. The market weights Napoli's injuries and poor away record more. The gap is modest (Napoli 33% model vs 23% market).",
 traps="**Porto's perfect domestic record.** It came in a league much weaker than the opponents who have beaten them in the UCL. **'Napoli can't win away in Europe.'** That's a 7-game streak, so it's weak evidence on its own.",
 ext="Porto have had 4 days of rest and Napoli 3. Michael Oliver is a low-card referee this season (2.6 yellows per game in 7 EPL games; judgment ×0.88)."),
"401915305": dict(
 news="**Lens:** Odsonne Édouard (groin; may be out until January), Abdallah Sima, Ganiou and Nawrocki are out. Likely 3-4-2-1 with Risser in goal, and Thorgan Hazard and Ivanović in attack. **Como:** Moise Kean, Chalobah, Jesús Rodríguez and Assane Diao are out, and Addai is doubtful. Likely 4-2-3-1: Butez; …; Nico Paz, Baturina, Douvikas.",
 src="[WhoScored](https://www.whoscored.com/articles/LTkuYBlsIkKKY12tv-Bt8w/show/cng111-20261104-lens-vs-como-prediction-1793794524), [Squawka](https://www.squawka.com/en/news/previews/lens-vs-como-predictions-wednesday-04-11-2026/), [Goal](https://www.goal.com/en-in/betting/tips/lens-vs-como-predictions-05-11-2026/A%3Ablt4612801b68e0de47)",
 tactics="Lens have created plenty in Europe despite 1-0-2: 2.72, 2.13 and 2.14 proxy xG. They lost 0–2 to Sporting and 0–3 at Brugge while out-shooting both. Como are 5-0 in their last 5 (13–3) and dominate the ball (60% possession). Their domestic xG is 1.86 for and 1.25 against, not far from Lens's 1.69 and 1.49. Both sides lose their main striker (Édouard and Kean).",
 gap="My model has this as close to even (1.47–1.44); the market makes Como clear favourites (1.85 vs 1.25). The market seems to price Como's form and Serie A pedigree. The underlying numbers are closer than −110 suggests.",
 traps="**Como's 5-game winning run.** It's real, but 13–3 includes finishing luck: their xG difference is about +0.6 per game, not +2. **Lens 0-for-2 at home in Europe.** One of those was a 0–2 to Sporting where Lens had 2.13 proxy xG.",
 ext="Lens have had 5 days of rest and Como 3. Bollaert is one of France's loudest grounds."),
"401915303": dict(
 news="**PSV:** six first-teamers are out: Wanner, Nagalo, Lammers, Pléa, Schouten and Ouaissa. Mijnans may be suspended after a red card (sources conflict). **Brugge:** only Joel Ordóñez is out (toe). Predicted XI: Sommer; Sabbe, Spileers, Mechele, Seys; Vanaken, Potts, Lemaréchal; Virgili, Forbs, Tresoldi.",
 src="[UEFA team news](https://www.uefa.com/uefachampionsleague/news/02ab-21f9907f0a27-6a6a67e9775d-1000--champions-league-starting-and-predicted-line-ups-matchday-4-/), [Sports Mole](https://www.sportsmole.co.uk/football/psv-eindhoven/champions-league/preview/psv-vs-brugge-prediction-team-news-lineups_608251.html), [Mightytips](https://www.mightytips.com/football-predictions/psv-eindhoven-vs-club-brugge-prediction-04-11-2026/)",
 tactics="This is the most even match on the slate. PSV have 2.46 xG for per match in the Eredivisie and Brugge 2.40 in Belgium. Both have opponent-adjusted attacks well above their leagues' averages (1.37 and 1.53). Brugge have won 8 straight, including 4–3 at Inter. Brugge concede a lot of shots (15.2 per match), and their UCL proxy xG against has been 2.54, 3.52 and 2.14. Expect goals.",
 gap="Model and market agree: 48/23/29 vs 49/22/29.",
 traps="**Brugge's 8-game winning streak.** They were out-created at Inter (2.22 vs 3.52 proxy xG). **PSV's injury list.** It's long, but mostly squad depth.",
 ext="PSV have had 4 days of rest and Brugge 5."),
"401915306": dict(
 news="**Leipzig:** Assan Ouédraogo (shoulder) and Marc Guiu (muscle) are out, and Maxime Estève is doubtful (knock). Likely: Vandevoordt; Baku, Orbán, Lukeba, Raum; …; Nusa, Rômulo, Gruda. **Man City:** Antoine Semenyo is the only confirmed absentee (about 6 weeks). Likely: Donnarumma; …; Foden, Cherki, Doku; Haaland.",
 src="[RotoWire](https://www.rotowire.com/soccer/article/rb-leipzig-vs-manchester-city-prediction-predicted-lineups-team-news-145049), [SI](https://www.si.com/soccer/rb-leipzig-vs-man-city-preview-predictions-lineups-11-4-26), [Goal](https://www.goal.com/en-gb/betting/tips/rb-leipzig-vs-manchester-city-predictions-04-11-2026/A%3Abltcd546fb9ae7a4f5f)",
 tactics="Leipzig have won all 5 home games this season (per Goal). Domestically they have 2.53 xG for and 1.45 against per match, with an opponent-adjusted attack of 1.47. City are 2-0-3 in their last 5 after back-to-back Premier League defeats, but they have 63% possession and concede only 10 shots per match. City's UCL record is 2–0 at Porto, 2–4 at home to PSG and 5–1 against AEK. Haaland is a 43% anytime scorer in the sim.",
 gap="**Large gap.** The market has City at 2.55 expected goals and a 63% win chance. My model has 1.80 and 41%. My Bundesliga-to-EPL step (0.10) treats Leipzig as close to City's level, and the market disagrees. The truth is probably between the two, and the blend is 1.46–2.22.",
 traps="**'City are in crisis.'** Two league losses, but their underlying numbers (0.87 defence rating, 63% possession) are still elite. **Leipzig's home streak.** It came against Bundesliga opponents.",
 ext="Both teams have had 4 days of rest."),
"401915381": dict(
 news="**Slavia:** Tomáš Chorý has been removed from the squad, and Ogbu, Kanté and Pitak are out. Schranz, Provod, N'Guessan and Markovič are doubtful. **Arsenal:** Saka is out (quad). Saliba trained Tuesday but may not start, and Eze is doubtful. Max Dowman is available because his ban is domestic only. Gyökeres is expected up front.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/arsenal/champions-league/team-news/slavia-prague-vs-arsenal-injury-suspension-list-predicted-xis_608248.html), [Yahoo](https://uk.sports.yahoo.com/news/arsenal-xi-vs-slavia-prague-194819778.html), [Racing Post](https://www.racingpost.com/sport/football-tips/champions-league/slavia-prague-vs-arsenal-predictions-team-news-odds-betting-tips-bet-builder-aP7CR7Y1MnYX/)",
 tactics="Arsenal have the best defence on the slate: 0.80 xG against per match and only 0.56 goals against in the EPL. In the UCL they've held opponents to 0.72, 0.25 and 1.50 proxy xG. Slavia have no domestic data in my sources (the Czech league isn't on ESPN). Their UCL numbers are middling (1.48–2.22 proxy xG for), and they're missing their main striker and up to 4 more players.",
 gap="Model and market agree (Slavia 9% vs 7%). My Slavia rating rests on a league prior plus 3 UCL games, so it's thin.",
 traps="**Arsenal −1.5 at a cold, noisy Fortuna Arena.** Arsenal win by 2+ only about 50% of the time in the sim. Their league games are low-scoring (1.56 goals per match).",
 ext="Slavia have had 15 days since their last game I can verify, but that's a data gap: the Czech league isn't covered. Arsenal have had 3 days of rest and beat Liverpool on Sunday."),
"401915302": dict(
 news="**Viking:** Baertelsen, Veton Berisha, Bjørshol, D'Agostino and Roseth are out. Christiansen, Bøtheim and Tripić are expected to lead the attack. **Sabah:** Veljko Simić is doubtful, and Joy-Lance Mickels leads the line.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/viking-fk/champions-league/preview/viking-fk-vs-sabah-prediction-team-news-lineups_608281.html), [WhoScored](https://www.whoscored.com/matches/2029245/preview/europe-champions-league-2026-2027-viking-sabah-fk), [Betfred](https://insights.betfred.com/football/champions-league/viking-vs-sabah-fk-prediction-betting-tips-wednesday-4-november-2026/)",
 tactics="Viking are 10-2-3 in the Eliteserien and have scored in 11 straight matches, but they've conceded 2.65 to 2.68 proxy xG to Bayern and Villa in the UCL. Sabah average 33% possession and only 10.5 shots per match. They beat Slavia 2–0 at home but were out-created (1.63 vs 2.22).",
 gap="I have no domestic data for Sabah (Azerbaijan), so I trust the market. My model gives Sabah more (21% vs 12%) only because of a league prior plus three UCL games.",
 traps="**Sabah's 3 points.** They came from one home win over a weak Slavia side. Away from Baku they've been outscored 4–0 at United.",
 ext="Viking are on artificial turf in Stavanger, and the market prices that home edge. Sabah have had a 15-day gap in my data, likely a coverage hole (no Azerbaijani league feed)."),
}

# Favourite underdog of the slate (shown on the web page and in the report summary).
UNDERDOG_PICK = dict(eid="401915305", team="Lens", why=(
    "Lens have out-created every UCL opponent so far (2.72, 2.13 and 2.14 proxy xG) despite a 1-0-2 record, "
    "and my model has this nearly even (1.47 vs 1.44 expected goals) while the market makes Como clear favourites. "
    "Both sides lose their main striker, Lens are at home with 5 days of rest against Como's 3, and Como's 13-3 "
    "run over 5 games is running well ahead of their chances."))
