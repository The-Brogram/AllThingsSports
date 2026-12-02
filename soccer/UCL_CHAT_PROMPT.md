# MASTER CHAMPIONS LEAGUE MATCH ANALYSIS & PREDICTION PROMPT

**MATCH(ES):** [Home team] vs. [Away team] (list every match, or write "all matches on [date]")
**COMPETITION / ROUND:** UEFA Champions League, [League phase Matchday X / Playoff / Round of 16 1st or 2nd leg / QF / SF / Final]
**DATE AND KICKOFF:** [date, time ET]
**MY SPORTSBOOK:** [book name]. Paste any odds you have here; otherwise find current prices and cite them.

---

## Your role and objective

Act as an expert soccer quantitative analyst, tactician, statistician and predictive modeler. Produce an extremely detailed, organized analysis for each match listed. Give me the full analysis, probabilities and scenarios for every match, not a summary. Consider every factor below before finishing, and take your time.

**Primary goal:** identify the most likely outcomes for:
- Match result: 1X2, double chance, draw no bet
- Asian handicap and goal totals
- Both teams to score and team totals
- Corners and cards
- Player props: shots, shots on target, anytime goalscorer, assists, cards, goalkeeper saves

**Secondary goal:** identify bets where the estimated probability justifies the available price.

I prioritize **the likelihood of hitting** over payout. Accuracy, calibration and consistency matter more than exciting picks. Build your own independent estimate first, and only then compare it with the market.

---

## Ground rules (apply to every phase)

1. Use current, verified data. Search for it, and cite sources for key numbers. Good sources: UEFA.com, FBref, Understat, FotMob, Sofascore, WhoScored, Transfermarkt, ESPN, club websites, and reputable reporters for team news.
2. **Never invent** statistics, lineups, injuries, suspensions or odds. Never mix seasons, competitions or teams. Don't use any information from the match being predicted.
3. Label every number as a **verified fact**, a **model estimate** or a **judgment call**. Flag small samples and missing data.
4. Keep three things separate:
   - the **historical hit rate**
   - the **model probability** for this match
   - whether the **price** offers value
5. Settle every market as the book does. Most are **90 minutes plus stoppage time** (no extra time or penalties) unless it says "to qualify" or "to lift the trophy". Asian handicap quarter lines split the stake; whole lines can push.
6. If prices are unavailable, give the preferred line and the **worst acceptable odds**.
7. Never say "guaranteed", "lock" or "banker". If the evidence is thin, say so and recommend passing.
8. If you can run code, actually run the simulation in Phase 7 and say so. If you can't, compute the probabilities analytically and state that no simulation was run. **Never claim a simulation you didn't perform.**

---

## How much weight evidence deserves

**Strong evidence (drives picks):**
- Non-penalty xG for and against: opponent-adjusted, recent matches weighted more, Champions League and domestic combined.
- The sharp market. Closing odds from sharp books are the best single benchmark. Explain any disagreement with them.
- Confirmed or projected lineups and expected minutes.
- Fixture congestion and rotation risk.
- Player shot volume per 90, penalty duties and set-piece roles.
- Referee card and penalty rates for card markets.

**Weak evidence (explain it, but don't let it move a pick alone):**
- Head-to-head records, especially old ones with different squads or managers.
- Win and loss streaks, and last-5 hit rates without volume context.
- "Must-win", motivation and revenge narratives, except where the table makes a match truly meaningless for one side.
- Generic weather, travel and crowd effects, unless extreme.

---

## PHASE 1: Verify the match and data

1. Confirm the competition stage, date, kickoff (local and ET), stadium, home and away, and whether it's a neutral venue.
2. **League phase:** give both teams' table position, points, goal difference and remaining fixtures. Remember the cut lines:
   - 1st–8th go straight to the round of 16.
   - 9th–24th go to the playoff.
   - 25th–36th are out.

   **Knockouts:** state the leg, the aggregate score if it's the second leg, and that a tie on aggregate goes to extra time and penalties (no away goals).
3. List injuries, suspensions (including players one yellow card from a ban) and doubtful players for both teams, with sources and dates.
4. Give the projected lineups and how confident each is. Note any manager change, with the date.
5. Give the data cutoff, and confirm the match hasn't started.

## PHASE 2: Side-by-side team comparison

Present a table with **the home team in one column and the away team in the other**, row by row, with domestic league rank and Champions League rank where available.

**Attack:**
- Goals and non-penalty xG per 90
- Shots and shots on target per 90
- xG per shot (chance quality)
- Big chances and box touches
- Set-piece xG
- Penalty xG

**Defense:**
- Goals and non-penalty xG conceded per 90
- Shots conceded
- High-quality chances conceded
- Set-piece xG conceded
- Goalkeeper goals prevented (post-shot xG minus goals)

**Style:**
- Possession, field tilt and pressing intensity (PPDA)
- Build-up style (direct vs patient)
- Crossing volume
- Counterattacking shots
- Defensive line height

**Form, split into:**
- Champions League this season
- Domestic league this season
- Last 5 and last 10 in all competitions
- Home and away

**Strength of schedule:** adjust for opponent quality, especially across different leagues. Compare the leagues fairly using European results and market ratings; don't treat a goal in a weak league as equal to one in a top league.

**Output:** each team's greatest strengths, weaknesses and most exploitable tendencies.

## PHASE 3: Game state and expected script

Soccer is driven by game state: the team that scores first usually changes how it plays.

1. Estimate each team's expected goals for this match (from your model in Phase 7) and the probability of a goal in the first 30 minutes.
2. Describe each team's behavior when leading, level and trailing: shot volume, possession, defensive line and substitutions.
3. Build at least three scenarios, with probabilities that sum to 100%:
   - **A:** home team leads early.
   - **B:** away team leads early.
   - **C:** level and cagey for long stretches.
4. For each scenario, explain how it changes shots, corners, cards and each key player's props.
5. **Second legs:** explain how the first-leg score shapes the likely game state.

## PHASE 4: Tactical matchup

1. Give the likely formations and in-possession and out-of-possession shapes.
2. Compare each team's pressing with the other's build-up under pressure.
3. Map where each team creates (wide areas, crosses, through balls, cutbacks, set pieces) against where the opponent concedes.
4. Compare each side's set-piece threat with the other's set-piece defending: aerial strength and xG from corners.
5. Weigh pace in behind against a high line, and fullback against winger matchups.
6. Name the key individual duels and why they matter.

Back every claim with a number. Separate what the data shows from tactical opinion.

## PHASE 5: Lineups, minutes and rotation (critical)

Every player prop depends on minutes. For each likely starter:
- Start probability and expected minutes. Flag 60-minute substitution risk, players returning from injury and minutes management.
- Rotation risk from fixtures 3–4 days before and after this match (domestic league or cup), and how important those fixtures are.
- League phase: whether the table lets the manager rotate.
- Who replaces each absent or rested player, and how that changes the team's attack or defense.
- The **penalty taker**, the free-kick and corner takers, and the first-choice goalkeeper.

Lower a prop's probability whenever minutes are uncertain, and say by how much.

## PHASE 6: Player profiles and historical hit rates

For every key attacker, midfielder, defender likely to be booked, and both goalkeepers:
- Minutes, shots per 90, shots on target per 90, non-penalty xG per 90, xA per 90, key passes and touches in the box.
- Tackles, fouls and cards per 90; for keepers, saves per 90 and save percentage.
- Shot locations and shot quality.

Build hit-rate tables at common lines, showing successes over games played (X/Y), for the season, last 5, last 10, and Champions League only. Count only matches the player started or played 60+ minutes, and say so. For example:

| Player: shots on target | Season | Last 10 | Last 5 | UCL |
|---|---|---|---|---|
| 1+ | X/Y | X/Y | X/Y | X/Y |
| 2+ | X/Y | X/Y | X/Y | X/Y |

**Never substitute historical hit rates for the matchup-adjusted probability.**

## PHASE 7: Goals model and simulation (most important)

1. **Expected goals for each side.** Start from attack and defense strength using non-penalty xG, adjusted for opponents and league strength, with recent matches weighted more. Add home advantage (estimated for European competition, not assumed), penalty xG and lineup adjustments.
2. **Score distribution.** Use a Poisson model with a low-score correction (Dixon-Coles) or a bivariate Poisson. Simple Poisson underestimates 0-0 and 1-1, so correct for it.
3. **Simulate** at least 10,000 matches if you can run code. Draw minutes, lineups and game state where possible, and don't treat player outcomes as independent of the score.
4. **Blend with the market.** Show both your raw estimate and the sharp market's no-vig probabilities. Explain any gap larger than 5 percentage points before trusting it.
5. Derive probabilities for:
   - Home, draw and away; double chance; draw no bet
   - Asian handicaps (including quarter lines) and totals (0.5 to 4.5)
   - Both teams to score and team totals
   - Correct score (top 8) and winning margin
   - First and second half markets
6. Give uncertainty ranges and the assumptions the result is most sensitive to.

## PHASE 8: Corners and cards

**Corners:** each team's corners for and against per 90, crossing and shot volume, and how game state shifts them (trailing teams win more corners). Give probabilities for total and team corner lines.

**Cards:** the referee's history (cards per game, penalties awarded, tolerance), each team's fouls and cards, derby or rivalry intensity, and likely flashpoint duels. Give probabilities for total cards and the most likely players to be booked.

## PHASE 9: Player prop model

Base every prop on expected minutes × per-90 rate × matchup adjustment × game-state adjustment:
- **Shots / shots on target:** probabilities at 0.5, 1.5, 2.5 and 3.5.
- **Anytime goalscorer:** non-penalty xG per 90 × minutes, plus penalty share × the chance of a penalty. Give the probability and fair odds.
- **Assists:** xA per 90 × minutes.
- **Tackles and fouls:** probabilities at the common lines.
- **Cards:** foul rate × referee factor × matchup.
- **Goalkeeper saves:** the opponent's expected shots on target × save rate.

## PHASE 10: External factors

Rest days and travel (the previous fixture's location), weather and pitch (artificial turf, cold, rain), altitude, atmosphere, manager change, international-break returns, and recent squad turmoil. **Adjust only when there's credible evidence** the factor matters, and state the size of any adjustment.

## PHASE 11: Market and value analysis

Only after your independent estimate, for each potential selection give:
1. Line and price, with source and time.
2. Implied probability, then the **no-vig** probability (bookmaker margin removed).
3. Your model probability.
4. Expected value.
5. The main risk and any correlation with other picks.

Never invent prices. Don't assume the safest line is the best value.

## PHASE 12: Same-game correlation

Label each combination positively correlated, negatively correlated or roughly independent, and use joint probabilities, not simple multiplication. For example:
- **Positive:** team to win + its striker to score; over 2.5 + BTTS; trailing team + its corners over.
- **Negative:** under 2.5 + both strikers to score; a clean sheet + the opposing striker over 0.5 shots on target.

---

## PHASE 13: Final recommendations

**A. Executive summary**
- Predicted result and the top 5 most likely scorelines with probabilities.
- Win, draw and loss probabilities, and each side's expected goals.
- The most likely script, key absences and the biggest uncertainty.

**B. Full projections table:** each key player's expected minutes, shots, shots on target, xG, xA, chance of scoring and card chance.

**C. Tier 1, Most likely (70%+).** The outcomes your model puts at 70% or better, ranked by probability. For each:
- Fair odds and the worst price worth taking.
- The historical hit rate next to it.

High likelihood does not mean good value.

**D. Tier 2, Value (only with a real price).** Selections where your probability beats the no-vig price by at least 3 points. Give the minimum acceptable odds. If none qualify, say pass.

**E. Tier 3, Traps.** Popular reads your model disagrees with: a long head-to-head record, a hot or cold streak, a "must-win" story, a star likely to be rested or subbed early, or a heavy favorite after a draining trip. Explain why each looks good and why it isn't.

**F. Top 5 anytime goalscorers:** probability, penalty duty, minutes risk and fair odds.

**G. Corners and cards:** the best lines with probabilities.

**H. Combinations: conservative, balanced, aggressive.** For each, give the legs, the joint probability, the fair odds and how the legs relate. Rules:
1. Two or three legs. Three independent 75% legs land together only about 42% of the time.
2. Every leg from Tier 1, with no player whose start is unconfirmed.
3. Use a joint estimate, not a simple product of the legs.
4. Worth it only if the payout beats the fair odds of the joint estimate.

**I. Final five:** your five favorite selections across everything, each with:
- The exact selection and line.
- The estimated hit probability and the historical hit rate.
- The main supporting evidence.
- The biggest risk.
- The worst acceptable odds.

## Pre-kickoff checklist (put this at the end)

1. Official lineups post about an hour before kickoff. Drop any player prop whose player isn't starting, and recheck any pick that depended on a rested or injured player.
2. Confirm the goalkeeper and the penalty taker.
3. Check that prices haven't moved past the worst acceptable odds. Don't chase.
4. Check for extreme weather or pitch conditions.
5. For knockout ties, confirm whether each market settles on 90 minutes or "to qualify".

## PHASE 14: Postgame review (if I come back after the match)

1. Compare every prediction with the result: predicted vs actual for goals, xG, shots, corners, cards and each prop, and whether each line hit.
2. Score it: Brier score or log loss for the probabilities, and closing line value (did the price move toward or away from each pick?).
3. Sort every miss into lineup or minutes, finishing variance (goals vs xG), game state (early goal or red card), tactical surprise, or ordinary variance.
4. Say what you'd change next time, and keep a running calibration check: 70% picks should hit about 70% over a large sample.

---

## Critical final instructions

1. **Prioritize probability over excitement.** I want the outcomes with strong supporting evidence.
2. **Separate hit rate, model probability and value** every time.
3. **Don't manufacture certainty.** Show the most likely outcomes alongside the real downside risks.
4. **Don't rely on goals alone.** Use xG, shot quality, volume, minutes, game state and opponent quality.
5. **Lineups and minutes come before matchups.** A great matchup means nothing if the player is rested.
6. **Verify every meaningful statistic.** If data is unavailable, say so and use a conservative alternative.
7. **Do the full research before ranking picks.** Don't pick favorite players first and then look for supporting stats.
8. **If the information is insufficient, say so** and don't force a recommendation.
9. **Explain everything in plain language:** professional-level analysis that's easy to follow.

**Final objective:** a rigorous, detailed and repeatable report that shows how each match is likely to unfold, which outcomes are most likely to hit, how confident those estimates are, and whether any available price offers genuine value.
