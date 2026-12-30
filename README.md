# Football Lineup & Fantasy Builder

A Python project that pulls real football data (squads, fixtures) to:
1. Show predicted lineups with depth options and tactical tweaks for clubs
2. Power a fantasy-football-style planner with a custom fixture difficulty ticker

**Status:** early setup / learning project — starting with a single league (Premier League) before expanding.

## Tech Stack

- **Language:** Python
- **Data source:** [football-data.org](https://www.football-data.org/) API (squads, fixtures, competitions)
- **Backend:** FastAPI
- **Front-end:** Plain HTML/CSS + Jinja2 templates (no JS framework) — chosen deliberately to actually learn front-end fundamentals rather than relying on a Python-only UI tool like Streamlit
- **Database:** SQLite (local file, simple for a solo project)
- **Env management:** `python-dotenv` for API keys

**Under evaluation (not decided) — a second source for minutes/starts, player stats and prices:**
- FPL's public data feed (unofficial, Premier League only)
- API-Football free tier (100 requests/day; free plan limits which seasons are available)
- See Open Questions for the checks to run first.

## Setup Instructions

1. Clone this repo:
```
   git clone <your-repo-url>
   cd football-lineup-app
```

2. Create and activate a virtual environment, then install the required packages:
```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
```
   (On Mac/Linux, activate with `source .venv/bin/activate` instead.)

3. Create a `.env` file in the project root (this file is git-ignored and never shared):
```
   FOOTBALL_API_KEY=your_actual_key_here
```
   Get your key by registering at [football-data.org](https://www.football-data.org/client/register).

4. Run the main script to fetch and store data:
```
   python main.py
```

5. Run the web app:
```
   python -m uvicorn app:app --reload
```
   Then visit `http://127.0.0.1:8000/squad/{club_id}` to view a club's squad on a pitch (e.g. `/squad/65` for Manchester City).

**Never commit your `.env` file or share your API key.** The included `.gitignore` (Python template) already excludes it, along with `football.db` and `__pycache__`.

## Roadmap

- [x] Fetch one club's squad from the API and print it
- [x] Design `players` and `clubs` database schema
- [x] Store squad data in SQLite
- [x] Loop over all Premier League clubs
- [x] Build a basic FastAPI + Jinja2 page showing one club's squad as a list
- [x] Lay players out positionally on an actual pitch graphic
- [ ] Homepage listing all clubs as links, so URLs don't have to be typed by hand
- [ ] Settle where minutes/starts data comes from (FPL feed checked, see Open Questions; API-Football free tier still untested)
- [ ] Add predicted lineup logic (based on minutes played / starts; until a source is found, I pick the predicted XI by hand)
- [ ] Add tactical formation tweaks (custom formation picker; a "most-used formation" option would need real lineup data, so it depends on the minutes/starts source)
- [ ] Add depth chart / bench alternates
- [ ] Player faces on the pitch (images are named by FPL id, so this needs an FPL-id mapping: match on date of birth + name + club)
- [ ] Build fixture difficulty ticker (custom difficulty ratings I set)
- [ ] Build fantasy team planner: fully user-editable player prices, budget, free transfers and chips (including custom chips), planned against custom fixtures. Build in layers:
  - [ ] Squad, budget and editable prices
  - [ ] Transfers and free-transfer counts
  - [ ] Chips
- [ ] Expand beyond one league (a few top leagues at most, not every division)

## Decisions Made

- Using SQLite, not Postgres, for now — simpler for a solo beginner project
- Starting with one league only to avoid API rate-limit/data-volume issues
- Not aiming for every division: football-data.org's free tier covers about 12 top competitions and lacks lower divisions (per third-party pages, not confirmed against the official site). A few top leagues at most.
- Commenting style: comment non-obvious concepts (e.g. what a cursor is, why a foreign key matters) rather than every single line — balances learning value against readability
- SQLite connection uses `check_same_thread=False` — needed because FastAPI runs request handlers in background threads, and SQLite otherwise locks a connection to the thread that created it. Fine for a solo local project; would need a different approach (e.g. a fresh connection per request) if this ever handled concurrent users.
- Using a virtual environment (`.venv`) so this project's packages stay isolated from the global Python install; `requirements.txt` records the exact versions. Re-run `pip freeze > requirements.txt` after installing anything new.
- No betting odds: the fixture difficulty ticker uses custom ratings I set myself (from past games or my own opinion), and predicted lineups use minutes/starts. Odds are a paid add-on on football-data.org.
- Fantasy planner is fully user-controlled and uses no external price data, so it also works if I pivot to another fantasy game. Prices, budget, squad size, free transfers per week, max banked transfers, transfer-hit cost and chips are all editable settings, not hardcoded rules (FPL changes its rules between seasons).
- Chips are a configurable list. Each chip has: unlimited transfers (yes/no), ignores the budget (yes/no), reverts after one week (yes/no), uses allowed per season. Wildcard = unlimited transfers, permanent. Free Hit = unlimited transfers, reverts after the week. Custom "limitless" chip = unlimited transfers and ignores the budget, reverts after the week. More chips can be added without code changes.
- Bench Boost and Triple Captain are only tracked as used/unused — no points scoring, since there is no points data. This is a planning tool for my own fixture ratings and opinions, not a points optimizer (I use Solio for that).
- Setting ~500 prices by hand is tedious, so plan for default prices by position that I override individually, plus a CSV import.
- Free tools only unless a paid option is clearly worth it. Any second data source gets cached in SQLite, called sparingly, and kept private.
- Players with no position in the API go into a separate "No position listed" group instead of being dropped, so squad counts always add up. The route sends the template data already grouped by position; the template only loops and displays.

## Open Questions

- **Where do minutes and starts come from?** Checks to run, in order:
  1. Open `https://fantasy.premierleague.com/api/bootstrap-static/` in a browser. If a big block of text loads, search it for `minutes`, `starts`, `expected_goals` and `now_cost`. It is unofficial and undocumented, covers the Premier League only, and its terms are unread. **Done:** the feed includes `minutes`, `starts`, `expected_goals`, `now_cost` and `birth_date` (season totals per player, not per match).
  2. Make one API-Football call for 2026 Premier League player stats and see whether the current season is available on the free plan. Failed calls count against the 100/day limit, so don't loop.
  3. Check whether football-data.org's match response includes lineups/substitutions on my key (third-party pages say the free tier doesn't).
- Player IDs and name spellings differ between sources, so players will need matching by name and club. Best key found so far: date of birth (`date_of_birth` in my database, `birth_date` in the FPL feed, same YYYY-MM-DD format), plus name and club. FPL club ids also differ from football-data.org's (e.g. Man City is 15 in FPL, 65 here), so a small 20-club lookup is needed.
- Player faces: a shared Drive folder of player images (made by an FPL community account, one folder per club, files named like `391-Gvardiol.webp` where the number is the FPL id). The creator has given permission for free use. Keep the images out of git (`.gitignore`) and re-confirm before any public deployment.
- Scraping libraries like `soccerdata` (Understat, Sofascore, WhoScored) are fragile and a terms-of-service gray area — only a fallback if the options above fail.
- A paid plan is a last resort (API-Football Pro is quoted at roughly $19/month on vendor pages — unverified).
- (Resolved earlier: API does represent position per player via a `position` field; competition's `/teams` endpoint does include full squad data per club.)

## Future Project Ideas (not started)

- **Match outcome predictor** (pandas, scikit-learn/XGBoost) — predict win/draw/loss from historical results. Just a fun project, not meant to beat bookmaker odds. Free historical results exist from football-data.co.uk (columns unverified). Might be scrapped later.
- **Player value analyzer** (pandas, scikit-learn/XGBoost) — my own formula (age, position, and performance stats if available), compared against a crowd-opinion value like Transfermarkt to flag "overrated/underrated" (meaning: differs from crowd opinion, not objectively wrong). Needs player stats and a market-value source; public Transfermarkt datasets exist but license/freshness are unchecked.
- **AI player scout** (pandas + an AI API) — send my own data (squad, ages, depth chart, team playstyle tags I set by hand, budget) to an AI model and ask which positions are thin and who might fit. A hobby project costs very little per call. The AI's talk about real players comes from its training memory, so suggestions are labeled unverified. Could become a later feature of this project.
- **Role-based player rater** (parked, may merge with the player value analyzer) — stat-profile score per role vs. same-position peers, from effectiveness stats (duels won, pass completion, etc.), not positional data. Role weights are my own judgment. It would be the middle layer for the scout: stats → role scores → team needs → AI explanation. Free stats are coarse, so role fit will be rough.
- Possibly combine the analytics ideas into one project later, once this project is more mature.

## Session Log

Paste a short summary here at the end of each working session (what got done, what's next). If you ever start a fresh AI chat with no memory of this project, paste this whole README back to it first — that's enough context to pick up right where you left off.

**Sept 14 —** Project created. Repo set up, `.env` configured, planning done. Next: fetch first club's squad.

**Sept 16 —** First successful API call (Man City squad fetched, status 200). Decided against Streamlit in favor of FastAPI + plain HTML/CSS, specifically to learn real front-end skills for the pitch visual. Next: design SQLite schema for `players` and `clubs`.

**Sept 16 —** Created `database.py`, separate from `main.py`, to keep fetching and storage logic apart. Built `clubs` and `players` tables with a foreign key linking players to their club. Verified both tables exist in `football.db` with a temporary check query (since removed). Next: write insert logic so fetched squad data actually gets saved into these tables.

**Sept 22 —** Added `insert_club`, `insert_player`, and `get_all_players` functions to `database.py`, using `INSERT OR REPLACE` so re-running the script keeps data current instead of erroring on duplicates. Wired `main.py` to call these with the real Man City API response. Confirmed working — all 25 players saved to `football.db` with correct club linkage. Next: loop over all Premier League clubs instead of just one hardcoded team.

**Sept 22 —** Replaced the hardcoded single-team fetch with the `/v4/competitions/PL/teams` endpoint, which turned out to include full squad data per club already — no extra per-team requests needed. Looped over all 20 clubs and their squads, saving everything to the database in one run. Verified the club list against the actual current (2026-27) season lineup. Next: build a simple UI showing one club's squad on a pitch.

**Oct 4 —** Built the first FastAPI route (`/squad/{club_id}`) and Jinja2 template (`squad.html`) rendering a club's squad as a plain list. Added `get_players_by_club` and `get_club_name` to `database.py`. Fixed two bugs: SQLite's single-thread restriction (`check_same_thread=False`) and a library version mismatch in how `TemplateResponse` takes arguments. Confirmed working end-to-end at `/squad/65`. Next: lay players out positionally on an actual pitch graphic.

**Oct 23 —** Set up a virtual environment (`.venv`), reinstalled packages inside it, and generated `requirements.txt`. Updated README setup steps, fixed leftover odds wording in the intro, and recorded the custom-ratings decision in Decisions Made. Pitch graphic not started yet. Next: group players by position in `app.py` (Step 1 of the pitch work).

**Oct 24 —** Planning session, no code. Decided the fantasy planner is fully user-editable (prices, budget, free transfers, configurable chips including a custom limitless chip) and needs no external price data. Dropped "every division" as a goal. Researched free sources for minutes/starts and player stats (FPL public feed, API-Football free tier, `soccerdata` scraping) — none confirmed yet. Predicted lineups use hand-picked XIs until a source is found. Refined future project ideas (predictor, value analyzer, AI scout, role rater). Next: continue the pitch graphic; when ready, run the data-source checks listed in Open Questions.

**Dec 30 —** Built the pitch graphic: players grouped by position in `app.py` (plus a "No position listed" group so nobody is dropped), rendered as four flex rows in `squad.html`, styled as a green pitch with white name tags. Looked at the FPL feed and a shared player-image folder: image filenames use FPL ids and the feed has `birth_date` to match on. Next: settle the minutes/starts data source, then pick an XI and bench with a formation.