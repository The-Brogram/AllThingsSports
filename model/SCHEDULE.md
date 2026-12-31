# Weekly cadence (Eastern time)

Scheduled tasks in the Claude app run these; each runs only while the app is open (a missed run starts on next launch).
The app adds a few minutes of delay to recurring tasks.

| Task | Runs at (with the app's delay) | Command |
|---|---|---|
| Tuesday review | Tue 9:13 AM | `slate.py review`, then `slate.py checkpoint`, republish hub |
| Wednesday hub refresh | Wed 10:14 AM | `slate.py hub refresh`, republish hub |
| Thursday TNF run | Thu 7:35 PM | `slate.py run <today>` if there is a game |
| Friday Sunday-slate run | Fri 10:14 AM | news check, `slate.py run <sunday>` |
| Sunday rerun after inactives | Sun 11:55 AM | news check, `slate.py run <today>` |
| Sunday late-game lines | Sun 3:55 PM | `slate.py odds` |
| Sunday night lines | Sun 8:13 PM | `slate.py odds` |
| Monday MNF run | Mon 7:31 PM | `slate.py run <today>` |

Every run and review task also republishes the season hub to the `hub` URL in `output/artifacts.json`.
| Five-week checkpoint (once) | Tue Dec 8, 9:45 AM | `slate.py checkpoint` after the Week 13 review |

All tasks exist in the app (Scheduled section) and were saved in Auto mode. Edit them there; the prompts below are copies.

## Keeping stats current

Stats, averages and ranks are rebuilt from fresh downloads after every round of games:

| Sport | When | What refreshes |
|---|---|---|
| NFL | Mon 9:24 AM, Tue 9:13 AM, Wed 10:14 AM | `fetch_data.py results` re-downloads nflverse player stats, play-by-play, snap counts, injuries, depth charts, rosters and weekly rosters, then `season.py` rebuilds Player lookup, WR/CB, Team vs position, Fantasy |
| CFB | Sun 10:13 AM (plus Thu and Sat runs) | `fetch_cfb.py` + `parse_cfb.py` pull every finished game's box score and plays; `season.py` rebuilds cfb.json (Team vs position, weeks) and cfbl.json (Season leaders, defense vs position) |
| NBA | Every day 9:48 AM (`nba-morning-grade`), 5:42 PM (`nba-evening-sim`), 9:25 PM (`nba-late-resim`) | `fetch_nba.py` (finals) + `parse_nba.py` + `shots_nba.py` + `review_nba.py`; `season.py` rebuilds Season leaders, matchup ranks, shot zones and the Track record. The morning and evening runs both do a full fetch and grade every forecast night that has no review yet, so one missed run is caught up by the next. |

Every `season.py` run ends with three `Data freshness` lines (OK / STALE); the tasks report any STALE line. A sport is STALE when a game that started long enough ago has no final score on file (NBA 8 hours, NFL 36 hours, college 60 hours), when player stats trail the finished games, or when a finished slate with saved forecasts was never graded.

**Auto mode matters.** A scheduled task only runs unattended if it was saved in Auto mode (the create result says so). The first three NBA tasks (Nov 10) were not, so every run paused at its first command and none ever finished; they were replaced on Nov 12. After creating any task, check the result says "saved in Auto mode", and check its first run finished.
NFL downloads now replace a file only when the download succeeds, so a failed or partial download keeps the last good copy.

## Task prompts

Each prompt is self-contained because every run starts fresh.

### Tuesday review (cron `0 9 * * 2`)
You run the weekly postgame review (Phase 15) for Josh's NFL prediction program at /Users/joshuacruz/Desktop/TheBrogram/program. Read README.md and PROMPT.md there first.
1. `cd /Users/joshuacruz/Desktop/TheBrogram/program && venv/bin/python slate.py review`. It refreshes nflverse results and scores every slate of the last finished week that has saved forecasts. If a slate has no results yet (Monday-night stats post some time Tuesday), say so and score the rest.
2. `venv/bin/python slate.py checkpoint` for running totals.
3. Report briefly in plain language: per slate, Brier vs base rate by market, calibration (did 70% calls hit about 70%?), and the Most likely tier's hit rate; the biggest misses sorted into volume, efficiency, game script, injury/inactive, or variance (check inactives first); closing line value where available; and any systematic problem, as a suggestion only.
Rules: never invent stats; separate facts from estimates; never say guaranteed. Do not change model code (changes go through factor_study.py and need Josh's OK) and do not commit. If a step fails, report the error output.

### Thursday TNF run (cron `30 19 * * 4`) and Monday MNF run (cron `30 19 * * 1`)
You run tonight's NFL game for Josh's prediction program at /Users/joshuacruz/Desktop/TheBrogram/program. Read README.md and PROMPT.md there first.
1. Get today's date (`date +%Y%m%d`) and check `venv/bin/python slate.py next` lists a game today; if not, stop.
2. Check confirmed inactives and QB or backfield news (ESPN or NFL.com). Add confirmed changes to slate.json under "slates" → today's date: "notes" by team (a key ending in "_" only shows the note) and "hold_rushing" for backfields with changing roles. Keep the JSON valid.
3. `venv/bin/python slate.py run <today>`.
4. Publish output/nfl_<today>_report.html with the Artifact tool if available, reusing the URL for today in output/artifacts.json if present (record it there); else give the file path.
5. Report: link, projected score and win chance, the Most likely tier, any Value picks with minimum price, any Traps, and questionable players.
Rules: never invent stats, odds or injuries; never say guaranteed. Do not change model code or commit. Report errors as they are.

### Sunday rerun after inactives (cron `45 11 * * 0`)
You rerun today's Sunday NFL slate after inactives for Josh's prediction program at /Users/joshuacruz/Desktop/TheBrogram/program. Read README.md and PROMPT.md there first.
1. Get today's date (`date +%Y%m%d`) and check `venv/bin/python slate.py next` lists games today; if not, stop.
2. Check confirmed inactives and late QB or backfield news. Add confirmed changes to slate.json under "slates" → today's date. Keep the JSON valid.
3. `venv/bin/python slate.py run <today>`. The first run's picks stay for closing line value; this writes picks_<date>_final.csv and logs a pre-kickoff odds snapshot.
4. Republish output/nfl_<today>_report.html, reusing the URL in output/artifacts.json for today if present; else publish and record it, or give the file path.
5. Report what changed since Friday (inactives, QB changes, line moves) and the updated Most likely picks for the 1 PM games, with picks to drop called out first. Skip a London game that has already started.
Rules as above.

### Sunday late-game lines (cron `45 15 * * 0`)
Run `cd /Users/joshuacruz/Desktop/TheBrogram/program && venv/bin/python slate.py odds` to log a line snapshot before the late-afternoon kickoffs. Report only the line it prints, or the error. Do not change any files.

### CLV checkpoint (one time, Tue Dec 8 2026 9:30 AM ET)
At /Users/joshuacruz/Desktop/TheBrogram/program run `venv/bin/python slate.py checkpoint` after the Tuesday review. Tell Josh whether, after about five live weeks, (1) the Most likely tier hits near its predicted rate and (2) first-run picks beat closing lines. If closing line value is positive and most picks moved his way, the Value tier has earned some trust and a paid odds feed with prop prices is worth considering; if not, keep using the Most likely tier and treat Value as leads only.

## The agent team (Nov 13, 2026)

Four agent definitions live in `~/.claude/agents/` and are called by the scheduled jobs (each job's SKILL.md ends with a "Team" block):
- `sports-news-desk` runs the lineup and injury check before every NFL, college and NBA simulation.
- `sports-data-checker` runs after each rebuild; a job does not publish if it answers "Do not publish".
- `sports-grader` does the grading in the review jobs and writes the report in a fixed order.
- `sports-skeptic` must rule on any claimed edge or improvement before a job reports it (Holds, Lead or Fails).
If an agent is unavailable in a run, the job does that part itself and says so.

## Public page and live scores (Nov 13, 2026)

The hub is also served at https://the-brogram.github.io/AllThingsSports/ from the public repository `The-Brogram/AllThingsSports` (local folder `../site`).
- `publish_site.py` copies the built hub there and pushes it; every scheduled job runs it after its rebuild. Only the built page, its data files and the Game Books go public, never model code or bet logs.
- On GitHub, the `scores` workflow runs `cloud_scores.py` every 10 minutes (no computer needed) and saves `scores.json` when a score changes. The hub page reads it on load and shows live scores and finals its own data does not have yet.
- The same `scores` run writes `reviews.json`: a post-game review of every final a few minutes after it ends (NFL, college and NBA kept three weeks; Champions League kept all season, with any final still missing one filled in 25 per run). Champions League reviews show as the first tab on a finished match: result price, total, both teams scoring, how the forecast did, goals and red cards, leaders.
- Premier League and La Liga (Dec 30, 2026): no run of their own. `hub_soccer.py` is part of every `season.py` build (here and in GitHub's runs), so their pages refresh whenever the hub rebuilds; live scores come from ESPN in the visitor's browser every 2 minutes. Since Dec 31, 2026 the `scores` run also reads both leagues (scores.json `epl`/`lal`), rebuilds a league's page when a match goes final (`model/hub_soccer.py <site> epl|lal`) and writes a post-game review of every final this season to `rev_epl.json` / `rev_lal.json` (their own files, loaded only on league match pages; 40 new per run), and the `lineups` run covers their matches too (every 5 minutes, 10:00-21:55 UTC, every day). Extra `scores` times: weekends 6-11 AM ET and Monday/Friday noon-5 PM ET.
- Champions League lineups (Dec 8, 2026): the `lineups` workflow runs `cloud_lineups.py` every 5 minutes, 10 AM to 4:55 PM ET (15:00-21:55 UTC), Tuesday to Thursday and Saturday. A match is first checked 55 minutes before kickoff and again every run until ESPN posts both starting XIs (about an hour before kickoff), then refreshed while it is played. It writes `ucll/<match id>.json` in the site (formation, XI, bench, changes from the last match, and each starter's last 5, season by competition and games against the opponent since 2024-25). The hub's match page shows it under Lineups. FotMob was the first choice, but its data feed refuses outside requests.
- Stats, grades and forecasts are still rebuilt by the jobs on this Mac. The push uses the GitHub token stored in the Mac keychain; when it expires, `publish_site.py` prints "push failed".

## NBA runs on GitHub (since Nov 13, 2026)

The NBA no longer needs this computer. The public site repository (`../site`, The-Brogram/AllThingsSports) holds the NBA code, data and
outputs under `model/nba`, and its "nba" workflow runs `cloud_nba.py` at 9:45 AM, 5:30 PM and 9:15 PM ET (fetch, parse, shots, grade, sim,
rebuild the NBA hub files, commit). Rules:

- NBA code is edited here; `publish_site.py` copies `nba/*.py` up on every push.
- Data and outputs follow "newest run wins": `season.py` and `publish_site.py` pull GitHub's copy down when GitHub ran last, and push this
  computer's copy up when a run here is newer. `model/nba/output/cloud_stamp.json` records GitHub's last run and any failed step.
- The NBA code and data are public in that repository. NFL and college code are not there.
- GitHub cannot publish to the Claude artifact link; that copy updates only when a job here runs.
- The three desktop NBA jobs stay on as a fallback until GitHub's schedule has fired on its own for a week.

## NFL and college on GitHub (switched on Nov 13, 2026)

`cloud_model.py` and the "football" workflow (written by `publish_site.py`) run the NFL and college jobs on GitHub on the same timetable
as the desktop jobs. Josh approved making the code, data and pick records public (`FOOTBALL_PUBLIC = True`). First run on GitHub:
Sunday slate in under 6 minutes, all 1,686 college game files downloaded in 21 seconds. Each run commits `model/logs/football.log`.
To run a job by hand without a GitHub login: put job names (one per line) in `site/model/run_once.txt` and publish.
Known limits: no lineup or quarterback news check on GitHub (slate.json and cfb/qb.json come from this computer), and the college sim
is skipped for a week already forecast when its simulation cache is not on GitHub (so started games keep their original forecasts).

College bowls and playoff (Dec 19, 2026): ESPN files every postseason game under one "week 1", so `fetch_cfb.py` makes each day its own slate
(that day's games in New York time, numbered YYMMDD, e.g. 261226; files `summary_w261226.json`, `cfb_w261226_report.html`, `qb.json` key "261226").
The cloud routine "College QB check" runs every day at 9 AM ET: in the regular season it works only Thursday and Saturday; in the postseason it checks
that day's in-scope games (Top 25 or SEC/ACC/Big Ten/Big 12) and pushes `cfb-run`, and does nothing on a day without one. GitHub's `cfb-day` job
(10:40 AM ET daily) is the backup: it runs only in the postseason and only when the day has an in-scope game with a line. A game already under way
gets no forecast. The hub shows every bowl and playoff game as the "Bowls" week (week 16 in cfb.json). Bowl player forecasts are not graded yet.
The score checker runs only in game hours, every 15 minutes (nightly 7 PM to 2 AM ET, weekend afternoons, two weekday catch-ups).

NFL post-game reviews: `nfl_reviews.py` builds `nflrev.json` for every finished game (kept in `output/nfl_reviews.json`, fetched once each).

Monday night game (since Nov 16, 2026): GitHub builds the Game Book Monday at about 9 AM ET (cron `55 13 * * 1`) and again at 7:30 PM with
inactives, news and line moves. The morning run is the first run, so its picks are the ones closing line value is measured from.

## NHL runs on GitHub (since Nov 20, 2026)

The site repository holds the NHL code, data and outputs under `model/nhl`. Its "nhl" workflow runs `cloud_nhl.py`:
- **10 AM ET** (`morning`): grade last night (`review_nhl.py`), simulate every game with a DraftKings line using ESPN's Expected goalies, then rebuild `nhl.json`.
- **Every 30 minutes, 11:15 AM to 10:45 PM ET** (`pregame`): re-simulate any game starting in the next 30-110 minutes with the starters as reported by then (ESPN + DailyFaceoff), and unlock goalie saves props for a Confirmed starter. A run with no game in that window changes nothing.
- A game that has started is never re-run. Picks are logged at the price on offer in `nhl/output/picks_<date>.json` and graded under DraftKings rules: a shootout adds a goal to the winner and the total; props exclude shootout goals; goalie props are void if the goalie does not start.
- The same "newest run wins" sync as the NBA applies (`nhl/output/cloud_stamp.json`).
- The morning run also adds last night's full box scores and shot locations to the Teams and Players history (`fetch_hub.py` -> `nhl/data/hub/<players|teams|shots>_<season>.csv.gz`, 2021-22 on; only the current season's files change). `hub_nhl.py` then builds the depth pages' files with `hub_nhldepth.py`: `nhlx.json`, `nhls.json`, `nhlp/<player id>.json` and `nhlsh/<team>.json` (Player and Goalie lookup, filtered Stat leaders, team pages with every game's box score and the injury report, Compare teams, Team vs position, Shot map). Facts for reading; the model does not use them.
- No desktop job: GitHub is the only scheduler. Check the workflow's first morning and pregame runs.

## MLB runs on GitHub (set up Dec 31, 2026)

The site repository holds the MLB code and data under `model/mlb`. Its "mlb" workflow runs `cloud_mlb.py`:
- **10 AM ET** (`morning`): last night's finals with closing prices (`fetch_history.py`), their box scores (`fetch_box.py`), then `hub_mlb.py` (prices, the run simulation, standings, teams, players, Player charts, injuries).
- **Every 30 minutes, 11:15 AM to 10:45 PM ET** (`pregame`): rebuilds only when a game starts in the next 3 hours, for moved prices, posted lineups (both teams, never projected) and DraftKings props.
- Off-season (no game within 7 days either way) only the Monday morning run rebuilds, for rosters and the injury report. MLB has been locked out since Dec 2, 2026; the note on the Games page is `mlb/status.json` (edit it by hand when that changes).
- The same "newest run wins" sync as the NBA and NHL applies (`mlb/output/cloud_stamp.json`; this computer's side is the date of `mlb/data/games.json` and `mlb/data/box/`).
- No picks and no model of our own: chances are DraftKings' no-vig prices; the simulation adds team totals, first five innings and extra innings.

## AllThingsInvesting (since Dec 3, 2026)

News: cloud routine "TheBrogram · Investing news", weekdays about 8:00 AM and 5:00 PM ET (cron `0 13,22 * * 1-5`
UTC, an hour later in summer time). It commits `invnews.json` at the site root after `news_check.py` passes; GitHub
Pages serves it directly. `publish_site.py` keeps a copy in `program/investing/data/news.json` for the preview and never
overwrites the site's copy.

Big Picture: cloud routine "TheBrogram · Investing Big Picture" (trig_017NmzjoTTi6NNLGDhrexBpA), Fridays about 6:30 PM
ET (cron `30 23 * * 5` UTC). It adds the week's major events, updates "Still in place" and the year and quarter recaps in
`invbig.json` at the site root after `big_check.py` passes, and commits only when something changed. The first fill
(2020 to Dec 2026) was written on this computer and seeded once by `publish_site.py`; after that the routine owns the
site copy and `publish_site.py` keeps `program/investing/data/big.json` for the preview.

Fed projections on Markets: `inv_macro.fed_projections` reads the latest Summary of Economic Projections table linked
from the Fed's meeting calendar on each `season.py` run (four times a year there is a new one).

Everything else: no job of its own yet. Every `season.py` run on this computer rebuilds the investing files (SEC data cached about 20
hours, fund names weekly), so they refresh whenever a sports job builds and publishes the hub. GitHub's runs do not
have `program/investing/` and keep the last published copy. A nightly GitHub job needs Josh to add an `SEC_CONTACT`
secret first. To add a well-known new listing, put its ticker in `program/investing/listings.json`.

## Site checks

- GitHub `site check` workflow: `site_check.py` against the live site every 3 hours (:20 past, UTC) and 3 minutes after each publish from this computer. Read only; a failed run is emailed to the owner.
- `site-daily-check` (this computer, 11 AM ET daily): the same script, then every page and tab on desktop and phone, fact spot-checks against ESPN and NHL.com, house-rule checks. Report in `output/site_check/<date>.md`; nothing is changed or published.
