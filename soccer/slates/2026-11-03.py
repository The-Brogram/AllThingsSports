# Slate inputs for 2026-11-03 (Matchday 4, Tuesday). Judgment calls and team news; see report sources.
import datetime as dt
TODAY = dt.date(2026, 11, 3)
REF = {"Chris Kavanagh": 1.12, "Jesús Gil Manzano": 1.12, "Felix Zwayer": 1.05, "François Letexier": 1.00,
       "Davide Massa": 1.00, "Glenn Nyberg": 0.97, "João Pinheiro": 1.00, "Ivan Kružliak": 1.00, "Donatas Rumšas": 1.00}

MATCHES = [  # id, home(ESPN), away(ESPN), home fd name, away fd name, home league, away league, neutral, referee, ko ET
 ("401915311", "Galatasaray", "VfB Stuttgart", "Galatasaray", "Stuttgart", "T1", "D1", False, "Chris Kavanagh", "12:45 PM"),
 ("401915310", "Shakhtar Donetsk", "Sporting CP", None, "Sp Lisbon", "UKR", "P1", True, "Ivan Kružliak", "12:45 PM"),
 ("401915386", "Atlético Madrid", "Bayern Munich", "Ath Madrid", "Bayern Munich", "SP1", "D1", False, "François Letexier", "3:00 PM"),
 ("401915387", "Barcelona", "Aston Villa", "Barcelona", "Aston Villa", "SP1", "E0", False, "Davide Massa", "3:00 PM"),
 ("401915384", "Bodo/Glimt", "Lille", None, "Lille", "NOR", "F1", False, "João Pinheiro", "3:00 PM"),
 ("401915307", "Feyenoord Rotterdam", "Internazionale", "Feyenoord", "Inter", "N1", "I1", False, "Glenn Nyberg", "3:00 PM"),
 ("401915385", "LASK Linz", "Slovan Bratislava", None, None, "AUT", "SVK", False, "Donatas Rumšas", "3:00 PM"),
 ("401915308", "Manchester United", "AS Roma", "Man United", "Roma", "E0", "I1", False, "Jesús Gil Manzano", "3:00 PM"),
 ("401915309", "Villarreal", "Paris Saint-Germain", "Villarreal", "Paris SG", "SP1", "F1", False, "Felix Zwayer", "3:00 PM"),
]
# Team news from previews dated 2-3 Nov (see report sources). prob = chance the player is available at all.
OUT_LIST = {
 "VfB Stuttgart": {"Angelo Stiller": 0, "Dan-Axel Zagadou": 0, "Justin Diehl": 0, "Tiago Tomás": 0, "Josha Vagnoman": 0, "Leo Sauer": 0},
 "Galatasaray": {"Victor Osimhen": .85},
 "Shakhtar Donetsk": {"Marlon": 0},
 "Atlético Madrid": {"Johnny Cardoso": 0, "Morten Hjulmand": 0, "Koke": .8},
 "Bayern Munich": {"Manuel Neuer": 0, "Jamal Musiala": 0, "Luis Díaz": 0, "Tarek Buchmann": 0, "Serge Gnabry": 0,
                   "Ismael Saibari": 0, "Michael Olise": .65},
 "Barcelona": {"Dani Olmo": 0, "Xavi Espart": 0, "Andreas Christensen": 0, "Eric García": 0, "Roony Bardghji": 0, "Jules Koundé": 0},
 "Aston Villa": {"Amadou Onana": 0, "Matteo Ruggeri": 0, "Aaron Wan-Bissaka": 0},
 "Manchester United": {"Patrick Dorgu": 0, "Manuel Ugarte": 0, "Benjamin Sesko": 0, "Luke Shaw": 0, "Marcus Rashford": .25, "Amad Diallo": .5},
 "AS Roma": {"Paulo Dybala": 0, "Manu Koné": 0, "Mile Svilar": 0},
 "Villarreal": {"Nathan Saliba": 0, "Alassane Diatta": 0, "Juan Foyth": 0, "Ilias Akhomach": 0, "Gerard Moreno": 0,
                "Nicolas Pépé": .3, "Carlos Romero": .3},
 "Paris Saint-Germain": {"Marquinhos": 0, "Nuno Mendes": 0, "Khvicha Kvaratskhelia": 0, "Alessandro Longoni": 0, "Ousmane Dembélé": .35},
 "Feyenoord Rotterdam": {"Jordan Bos": 0, "Thomas Beelen": 0, "Jakub Moder": 0, "Quinten Timber": 0, "Igor Paixão": 0,
                         "Gijs Smal": .5, "Reiss Nelson": .5},
 "Internazionale": {"Lautaro Martínez": 0, "Alessandro Bastoni": 0, "Curtis Jones": 0, "John Stones": 0, "Luis Henrique": .5,
                    "Benjamin Pavard": .7},
 "Bodo/Glimt": {"Patrick Berg": .85},
 "Lille": {"Nabil Bentaleb": 0, "Ethan Mbappé": 0, "Ayase Ueda": 0},
}

# Predicted XIs reported in previews (2-3 Nov); in an XI -> 0.9 start probability.
XI = {
 "Atlético Madrid": ["Oblak", "Llorente", "Romero", "Hancko", "Grimaldo", "Barrios", "Koke", "Giuliano Simeone", "Lee Kang-In", "Baena", "Álvarez"],
 "Bayern Munich": ["Urbig", "Stanišić", "Upamecano", "Tah", "Laimer", "Kimmich", "Pavlović", "Karl", "Nathaniel Brown", "Davies", "Kane"],
 "Barcelona": ["Joan García", "Cubarsí", "Gerard Martín", "Balde", "Rodri", "Fermín López", "Pedri", "Lamine Yamal", "Raphinha", "Anthony Gordon"],
 "Aston Villa": ["Cash", "Lindelöf", "Torres", "Maatsen", "Kamara", "Gomes", "McGinn", "Manzambi", "Buendía", "Nicolas Jackson"],
 "Bodo/Glimt": ["Haykin", "Bjørkan", "Gundersen", "Bjørtuft", "Sjøvold", "Auklend", "Berg", "Fet", "Hauge", "Helmersen", "Blomberg"],
 "Lille": ["Özer", "Verdonk", "Alexsandro", "Ngoy", "Goffi", "André", "Kjærgaard", "Mukau", "Diaoune", "Haraldsson", "Bakwa"],
 "Paris Saint-Germain": ["Safonov", "Akliouche", "Ferran Torres", "Doué", "Hakimi", "Vitinha", "João Neves"],
}
# Penalty takers (judgment from recent seasons; not verified for 2026-27). Taker gets PEN_SHARE of team goals.
PEN = {"Bayern Munich": "Kane", "Barcelona": "Raphinha", "Manchester United": "Bruno Fernandes", "Atlético Madrid": "Álvarez",
       "Internazionale": "Çalhanoğlu", "Galatasaray": "Osimhen", "VfB Stuttgart": "Undav", "Sporting CP": "Luis Suárez",
       "Paris Saint-Germain": "Vitinha", "AS Roma": "Soulè", "Aston Villa": "Tielemans"}
PEN_SHARE = 0.08


# Judgment: (attack, defence) multipliers for confirmed absences.
LINEUP_ADJ = {"Bayern Munich": (0.93, 1.04), "Barcelona": (0.97, 1.06), "Internazionale": (0.90, 1.05),
         "Paris Saint-Germain": (0.92, 1.04), "VfB Stuttgart": (0.97, 1.04), "Feyenoord Rotterdam": (0.96, 1.03),
         "Lille": (0.93, 1.02), "Manchester United": (0.96, 1.00), "AS Roma": (0.97, 1.03), "Villarreal": (0.96, 1.02),
         "Atlético Madrid": (0.99, 1.03)}

# ---- report inputs ----
DATE_LABEL = "Tuesday 3 November 2026"
DATE_SHORT = "Tue 3 Nov 2026"
SLATE_LINE = "2 at 12:45 ET (17:45 UTC) and 7 at 15:00 ET (20:00 UTC). **Data cutoff:** 15:00 UTC, 3 Nov 2026. No match had started."
PRICE_TIME = "3 Nov 2026 about 14:30–15:00 UTC"
NEUTRAL_NOTE = " (neutral, Shakhtar listed as home)"
MARKET_SIDE = {"401915384", "401915309", "401915385"}   # trust the market on team markets here
DATA_SUSPECT = {"401915385"}                            # box-score data unreliable: no value picks, no corners
NOTES = {
"401915311": dict(
 news="**Galatasaray:** no confirmed absentees; Rafael Leão and Barış Alper Yılmaz are back to full fitness. Victor Osimhen returned to full training after a knock, so he is likely but not certain to start (modelled at an 85% chance he's available, which gives about 54% to start). **Stuttgart:** Angelo Stiller (adductor) is out, which removes their main build-up midfielder. Bet365's absentee list also has Zagadou, Diehl, Tiago Tomás, Vagnoman and Sauer, but some previews list fewer.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/galatasaray/champions-league/preview/galatasaray-vs-stuttgart-prediction-team-news-lineups_608206.html), [bet365 News](https://news.bet365.com/en-us/article/galatasaray-vs-stuttgart-lineups-stats-schedule-and-how-to-watch/2026102918291827131), [Legit.ng on Osimhen](https://www.legit.ng/sports/football/1739191-uefa-champions-league-victor-osimhen-play-galatasaray-stuttgart-injury/)",
 tactics="Galatasaray dominate Süper Lig games on volume (21.8 shots for, 10.1 against per match, domestic, verified) but conceded 22 shots and 11 on target at home to Barcelona. Stuttgart are the more open side domestically: 2.02 xG for and 2.36 against per match (verified, 8 games), the worst defensive xG of any top-five-league team here. Stuttgart's three UCL games were tighter: 0.97–1.07 proxy xG against. Without Stiller, Stuttgart lose their press-resistant pivot. That should help Galatasaray's press in a loud RAMS Park (judgment). The key duel is Osimhen against Stuttgart's centre-backs: Stuttgart concede 5.9 shots on target per match domestically.",
 gap="The market (2.20) rates Galatasaray's attack higher than my model (1.74) does. My Turkey league discount (−0.08) may be too harsh for a team that just beat Fenerbahçe and won 4–2 at Lille. I trust the blend.",
 traps="**Stuttgart's 'only 2 conceded in the UCL'.** That came against Viking, Slovan and a 1–1 with Atlético. Their domestic xG against (2.36 per match) says the defence is leaky, so Stuttgart +0.5 is not a clean-sheet story.",
 ext="Galatasaray played Friday (4 days of rest). Stuttgart played Saturday at Leverkusen (3 days) and then flew to Istanbul. The atmosphere at RAMS Park is genuinely hostile, but I have no evidence-based adjustment beyond the standard home factor."),
"401915310": dict(
 news="**Shakhtar:** Marlon Santos is out (muscle). **Sporting:** no reported absentees. Probable attack: Catamo, Luis Suárez, Irankunda. **Venue:** previews say Stamford Bridge, London. Shakhtar can't play home games in Ukraine, so I treated it as neutral (no home advantage).",
 src="[112.ua (venue)](https://112.ua/en/sahtar-zigrae-zi-sportingom-3-listopada-na-stemford-bridz-u-lizi-cempioniv-195644), [Squawka](https://www.squawka.com/us/news/champions-league/match-preview-shakhtar-donetsk-vs-sporting-cp-03-11-26-champions-league/), [Khel Now](https://khelnow.com/football/shakhtar-donetsk-vs-sporting-cp-preview-champions-league-202611)",
 tactics="Shakhtar's UCL proxy xG is modest: 0.77 to 1.30 for, 0.90 to 1.50 against. They haven't played a competitive match since 21 October in the data I have, because ESPN doesn't carry the Ukrainian league. Sporting rate well domestically: 1.99 xG for and 0.81 against per match (verified), the second-best defence on this slate after Bayern by opponent-adjusted rating. Sporting lost 3–2 at home to LASK last time out in Europe despite 1.54 proxy xG to 1.65.",
 gap="Shakhtar's rating is the weakest link in today's slate. I have no domestic data for them, so their strength comes from a league prior plus three UCL games. My model (1.07–1.90) is only slightly more pro-Sporting than the market (1.25–1.72), and the blend leans on the market.",
 traps="**'Shakhtar at home.'** It isn't really home. A neutral London venue gives them a small crowd and no home advantage, so don't price a home-team bump.",
 ext="Shakhtar have had 13 days without a competitive game, as far as I can verify. That's rest, but rust is possible too (judgment, no adjustment). Sporting have 4 days of rest plus a short flight to London."),
"401915386": dict(
 news="**Atlético:** Johnny Cardoso is out (thigh). One source has Morten Hjulmand suspended after a red card at Stuttgart. Koke is back in training, and Cristian Romero is fit. Predicted XI: Oblak; Llorente, Romero, Hancko, Grimaldo; Barrios, Koke; Giuliano Simeone, Lee Kang-in, Baena; Álvarez. **Bayern:** Neuer, Musiala, Luis Díaz, Buchmann, Gnabry and Saibari are reported out; sources conflict on Neuer, Musiala and Díaz. Olise is a doubt (knee), though he trained Monday and travelled. Kompany is absent ill, so assistant Aaron Danks leads. Predicted XI: Urbig; Stanišić, Upamecano, Tah, Laimer; Kimmich, Pavlović; Karl, Brown, Davies; Kane.",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/atletico-madrid/champions-league/preview/atletico-vs-bayern-prediction-team-news-lineups_608204.html), [Into the Calderón](https://www.intothecalderon.com/previews/29508/atletico-madrid-bayern-munich-champions-league-preview-predicted-lineup-alvarez-kane-olise), [The Hard Tackle](https://thehardtackle.com/round-up/2026/11/02/atletico-madrid-vs-bayern-munich-preview-prediction-probable-lineups-tactics-team-news-key-stats/), [Forbes](https://www.forbes.com/sites/samleveridge/2026/11/02/atltico-madrid-expected-lineup-and-team-news-vs-bayern-munich-champions-league/)",
 tactics="Bayern lead this slate on domestic attack: 3.54 xG for per match and an opponent-adjusted attack of 2.09× the Bundesliga average (verified, 8 games). Atlético's strength is defence: 0.73 goals and 1.09 xG against per match in LaLiga, with only 11 shots conceded. Bayern average 63% possession across all competitions, against Atlético's 58%. Expect Atlético to sit in a mid-block and break through Álvarez and Giuliano Simeone (judgment). Kane is the focal point: 23.2 team shots per match domestically, and Kane's own rate is in the props table. Without Musiala, Díaz and possibly Olise, Bayern's chance creation thins, and I cut their attack by 7% (judgment).",
 gap="Model and market agree on Bayern's goals (1.74 vs 1.72). The market gives Atlético more (1.55 vs 1.21). My model may under-rate Atlético at home in Europe, so I trust the blend (1.40).",
 traps="**'Bayern 5 wins in a row' style narratives.** Bayern drew their last two big games: 2–2 with Arsenal and 2–2 with Dortmund. They're without 3 to 4 attackers and their head coach on the touchline. Bayern −0.5 at +135 is only fair value, not a steal. **Atlético unders.** Their league games are low-scoring, but my model still has over 2.5 at about 61%.",
 ext="Both teams have had 3 days of rest. Kompany's absence is a real but unquantifiable coaching factor (no adjustment)."),
"401915387": dict(
 news="**Barcelona:** the defence is depleted. Koundé, Christensen, Eric García, Dani Olmo, Xavi Espart and Bardghji are out. Likely XI: Joan García; Cancelo or Balde, Cubarsí, Gerard Martín…; Rodri, Pedri, Fermín; Yamal, Raphinha, Gordon. **Aston Villa:** Onana, Ruggeri and Wan-Bissaka are out. Gomes and Buendía are expected to come into the midfield.",
 src="[ESPN](https://www.espn.com/soccer/story/_/id/50346655/barcelona-vs-aston-villa-2026-27-uefa-champions-league-tv-channel-how-watch-kickoff-live-stream-referee-injury-predicted-lineups), [RotoWire](https://www.rotowire.com/soccer/article/barcelona-vs-aston-villa-prediction-predicted-lineups-team-news-144961), [The False 9](https://thefalse9.com/2026/11/barcelona-vs-aston-villa-lineups-team-news.html)",
 tactics="This is the most lopsided matchup on paper. Barcelona's domestic xG is 3.39 for and 1.06 against per match, with 20.2 shots for and 7.1 against. Villa's EPL numbers are poor: 1.20 xG for and 1.68 against per match, 15.6 shots conceded (verified, 9 games). But Villa are 3–0 in the UCL with 2.5 to 2.8 proxy xG in every game, so either their league form is the outlier or their UCL opponents were weak (Brugge, Fenerbahçe, Viking). I think it's mostly the opponents (judgment). Barcelona's high line against Villa runners in behind (Jackson) is the main upset route, and it's weaker with Koundé and Christensen out.",
 gap="The market has Barcelona at 3.23 expected goals, against my model's 2.77. Both sides see a big Barcelona edge.",
 traps="**'Villa are perfect in the UCL, take the +1.5.'** Villa's UCL opponents were weak, and their domestic xG against (1.68 per match) is the worst of any EPL side here. **Barcelona clean sheet.** Their defence is missing three centre-backs or full-backs, and my model gives Villa a 1.32 expected-goal rate, which leaves only about a 27% chance of a Barcelona clean sheet.",
 ext="Both teams have had 3 days of rest. Barcelona have also lifted a ban on a supporters' group, so expect a full Camp Nou (no adjustment)."),
"401915384": dict(
 news="**Bodø/Glimt:** the squad has had flu-like illness. Captain Patrick Berg was ill but trained the day before. Predicted XI: Haikin; Bjørkan, Gundersen, Bjørtuft, Sjøvold; Auklend, Berg, Fet; Hauge, Helmersen, Blomberg. **Lille:** Bentaleb (ill), Ethan Mbappé (suspended) and Ayase Ueda are out. Haraldsson may play as the number 9.",
 src="[Yahoo / L'Équipe XI](https://sports.yahoo.com/articles/lille-predicted-xi-v-bodo-100600919.html), [Get French Football News](https://www.getfootballnewsfrance.com/2026/fk-bodo-glimt-squad-battling-illness-ahead-of-lille-tie/), [Sports Mole](https://www.sportsmole.co.uk/football/bodo-glimt/champions-league/preview/bodoglimt-vs-lille-prediction-team-news-lineups_608214.html)",
 tactics="Bodø's artificial pitch, early-November cold and travel north of the Arctic Circle make this a well-known home-advantage case. Bodø beat Dortmund 1–0 here in October. Lille have created little in Europe: 0.25 to 1.62 proxy xG per game, and 0 to 5 shots on target. Domestically they're average: 1.41 xG for and 1.49 against per match. Bodø's own rating rests on unadjusted shot data from Norway, so it's less reliable than the others.",
 gap="This is the biggest gap on the slate. The market has Bodø at 2.20 expected goals, against my model's 1.43. My model applies only the standard home factor (×1.11), not the stronger Aspmyra effect (turf, travel, cold) that the market prices in. I side with the market here, and the blend (1.85) still trails it.",
 traps="**'Lille, a Ligue 1 side, should beat a Norwegian team.'** Lille have 0 points, are missing their number 9 and a key midfielder, and must handle the turf at Aspmyra. **Bodø's illness.** It's a real risk, but captain Berg trained, so don't over-react.",
 ext="Artificial turf and cold. The market clearly prices extra home advantage. I made no extra model adjustment, and the 60% market weight carries it."),
"401915307": dict(
 news="**Feyenoord:** a long injury list. Bos, Beelen, Moder and Paixão are out, Quinten Timber is out for the season, and Smal and Nelson are doubts. **Inter:** Lautaro Martínez is out (muscle), Bastoni is suspended (red card against Shakhtar), and Curtis Jones and John Stones are out. Luis Henrique is a doubt, and Pavard is fit according to most reports.",
 src="[Sempre Inter](https://sempreinter.com/2026/11/03/chivu-sets-16-point-target-as-depleted-inter-20th-in-europe-travel-to-feyenoord/), [Sports Mole](https://www.sportsmole.co.uk/football/feyenoord/champions-league/preview/feyenoord-vs-inter-milan-prediction-team-news-lineups_608200.html), [Yahoo (Paixão)](https://sports.yahoo.com/article/feyenoord-suffer-paixao-injury-blow-162000452.html)",
 tactics="Inter's domestic profile is strong: 2.70 xG for and 1.06 against per match, 22 shots per match. But they've lost 2 of 3 UCL games, despite out-creating Brugge 3.52 to 2.22 in proxy xG in a 3–4 home loss. Without Lautaro, the attack runs through Thuram plus Bonny or Esposito. Feyenoord generate a lot of volume in the Eredivisie (2.68 xG per match) but were out-shot 24–4 at Barcelona and 23–12 at Betis. I cut Inter's attack by 10% for Lautaro's absence and their defence by 5% for Bastoni and Stones (judgment).",
 gap="Model and market are close: 1.35–1.92 against 1.45–2.02.",
 traps="**Inter at 20th, 'in crisis'.** Their UCL losses came with strong xG, and they lost the derby 3–1, but the underlying numbers are still good. **Feyenoord at De Kuip.** It's a real home edge, but their injury list is long.",
 ext="Both teams have had 3 days of rest. Inter flew in after the Milan derby."),
"401915385": dict(
 news="Previews have little verified team news for either side. Slovan have no travelling fans (UEFA sanction).",
 src="[Sports Mole](https://www.sportsmole.co.uk/football/lask-linz/champions-league/preview/lask-vs-slovan-bratislava-prediction-team-news-lineups_608194.html), [Heute.at](https://www.heute.at/s/dieser-tv-sender-uebertraegt-lask-gegen-slovan-bratislava-120275825)",
 tactics="Slovan have been badly outclassed: 1–13 on goals, 1.11, 1.07 and 0.06 proxy xG for against 4.10, 2.10 and 2.99 against. They had 1 shot and 0 on target at Roma. LASK conceded 6 to Liverpool but won 3–2 at Sporting. My data feed for Austria and Slovakia is incomplete: ESPN shows 22–24% possession, which is impossible, so some team stats are corrupt. I trust the market most here.",
 gap="Big gap: the model has 1.60–0.41, the market 2.68–1.07. My model rests on unreliable Austrian and Slovak box scores and has no Slovak domestic data at all. **Use the market numbers for this game.** The blend still ends up more pro-LASK on result than the market.",
 traps="**LASK −1.5 because Slovan are bottom.** The market's 1.07 for Slovan is higher than you'd think. They scored against PSG and had 15 shots at home to Stuttgart. **Corners.** My corner model can't be trusted here (data quality), so pass on corners.",
 ext="LASK have had 3 days of rest. Slovan have had 14 days; ESPN shows no domestic games, which is likely a data gap rather than a real one."),
"401915308": dict(
 news="**Man United:** Dorgu (hamstring, back in training but not available), Ugarte, Šeško and Shaw are out. Rashford is likely out (hip and thigh), though one report says he could make the bench. Yoro is available again. Lisandro Martínez is eligible, because his ban is for the league only. **Roma:** Dybala, Koné and first-choice keeper Svilar are out. The backup keeper isn't confirmed in my sources.",
 src="[ESPN](https://www.espn.com/soccer/story/_/id/50347049/manchester-united-vs-roma-tv-channel-how-watch-kick-live-stream-referee-injury-predicted-lineups-uefa-champions-league-2026-27), [Outlook India](https://www.outlookindia.com/sports/football/manchester-united-vs-roma-uefa-champions-league-202627-pre-match-training-session-in-pics), [Khel Now](https://khelnow.com/football/why-marcus-rashford-luke-shaw-miss-man-united-vs-as-roma-champions-league-202611)",
 tactics="United are winless in 9 and have lost 3 straight, yet their EPL xG is close to even: 1.53 for and 1.66 against per match, 18.6 shots for and 11.8 against. Their results have been worse than their chances. Roma are in form (4W-1D in their last 5) with 2.26 xG for and 1.37 against in Serie A. Roma use a back three with wing-backs, and Mbeumo and Bruno Fernandes against Roma's left-sided centre-back is the key area (judgment). With Svilar out, Roma's goalkeeping is weaker, and I cut their defence by 3% (judgment).",
 gap="Model and market are close: 1.79–1.66 against 1.83–1.52.",
 traps="**'United are in freefall, fade them.'** The 9-game winless run is mostly finishing variance. Their xG difference is near zero, and Roma's backup keeper is a real weakness. **Roma's form.** It came against Genoa, Cagliari and Udinese, plus a 4–0 over Slovan.",
 ext="Both teams have had 3 days of rest. Gil Manzano is a card-heavy referee (judgment: ×1.12), so this is the best cards spot on the slate."),
"401915309": dict(
 news="**Villarreal:** Saliba, Foyth and Akhomach are out, and most sources add Diatta. Gerard Moreno is reported out, and Pépé and Carlos Romero are doubtful according to one source. **PSG:** Marquinhos (hamstring), Nuno Mendes, Longoni and Kvaratskhelia (ACL, out for the season) are out. Dembélé is doubtful with a hamstring strain. Predicted front three: Akliouche, Ferran Torres, Doué. Safonov is in goal.",
 src="[ESPN (Luis Enrique)](https://www.espn.com/soccer/story/_/id/50359895/psg-luis-enrique-warns-overconfidence-ucl-clash-villarreal), [Sports Mole](https://www.sportsmole.co.uk/football/villarreal/champions-league/preview/villarreal-vs-psg-prediction-team-news-lineups_608209.html), [Khel Now](https://khelnow.com/football/villarreal-vs-psg-preview-uefa-champions-league-202611)",
 tactics="PSG are 3–0 in the UCL with proxy xG of 4.10, 2.31 and 3.30, and 10 to 14 shots on target per game. Villarreal can score (8 UCL goals) but leak chances: 1.94, 1.10 and 2.33 proxy xG against. PSG average 65% possession, so Villarreal will mostly defend in a 4-4-2 and counter (judgment). PSG are short two first-choice defenders and up to two of their best forwards, and I cut their attack by 8% (judgment).",
 gap="Large gap: the model has 2.00–1.60, the market 1.38–2.22. My Ligue 1 discount (+0.12, against LaLiga's +0.24) penalises PSG as if they were an average Ligue 1 side. The market knows PSG are a top-three club in Europe. **I side with the market on PSG's strength.** The blend (1.60–1.95) is a compromise, so treat PSG markets as roughly market-fair.",
 traps="**'Villarreal at home, PSG are depleted.'** Even without Kvaratskhelia, Marquinhos and maybe Dembélé, PSG's UCL output is the best in the competition. **PSG −1.5.** Away to a side that has scored in every UCL game, my model has PSG winning by 2+ only about 28% of the time.",
 ext="Both teams have had 4 days of rest. Zwayer is a slightly card-heavy referee (judgment: ×1.05)."),
}

