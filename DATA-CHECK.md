# Data check

Checked 29 December 2026. No site has been built.

## Short answer

- **League results are good.** All six countries are free from football-data.co.uk.
- **Cups, play-offs and Europe are patchy.** In the free sources I could read, none goes back to 1993. The furthest is England, from 1998-99, in a file whose reuse rights are doubtful.
- **Recommendation:** make version 1 league matches only, and say so on the site.
- **Ask football-data.co.uk before publishing.** Its terms are for private individuals and object to bots and AI.

**Decided:** version 1 is league matches only. The spec has been updated to match.

## Where I looked

| Source | What it has | Reuse terms |
|---|---|---|
| [football-data.co.uk](https://football-data.co.uk/data.php) | League results, short fixture list | Free, with limits (see "Reuse terms") |
| [openfootball](https://github.com/openfootball) on GitHub | Some cups, some play-offs, recent Europe, season fixtures | CC0: free to use for anything |

I also checked [Kaggle](https://www.kaggle.com), a site where people upload datasets (see "Kaggle" below).

Two other GitHub collections might fill gaps: `jalapic/engsoccerdata` and `schochastics/football-data`. This session was not permitted to open them, so **I have not checked their coverage or terms**.

## Leagues (football-data.co.uk)

Season "1993-94" means the season starting in 1993. All run to the current season.

| Country | Divisions | From | League matches |
|---|---|---|---|
| England | Top four tiers | 1993-94 | 67,848 |
| Scotland | Top tier | **1994-95** | 7,076 |
| France | Top tier | 1993-94 | 11,973 |
| Netherlands | Top tier | 1993-94 | 10,175 |
| Italy | Top tier | 1993-94 | 11,886 |
| Spain | Top tier | 1993-94 | 12,876 |

That is 121,834 matches.

- Match counts are complete for every finished season, except 2019-20 where seasons were cut short (France, Netherlands, Scotland, England's third and fourth tiers).
- **Scotland 1993-94 is missing.**
- These files hold league matches only. Play-offs are not in them.
- For 2024-25, the top-tier scorelines in all six countries tally with openfootball's. This compares how often each score occurred, not match by match, and the two may share an original source.
- The files vary in layout over the years (two date styles, some uneven rows, two text encodings). A script can handle this.

## Cups, play-offs and Europe (openfootball, CC0)

### Domestic cups

| Country | Competitions | Seasons found |
|---|---|---|
| England | FA Cup, League Cup | 2018-19 to 2024-25 |
| Spain | Copa del Rey | 2020-21 to 2024-25 |
| Italy | Coppa Italia | 2020-21 to 2024-25 |
| France | Coupe de France | 2024-25 only |
| Netherlands | KNVB Cup | 2024-25 only |
| Scotland | None | None |

No 2025-26 or current-season cup files were there, so a weekly update could not keep cups current.

### Play-offs

| Country | What was found |
|---|---|
| England, Championship | 2021-22 to 2025-26 |
| England, League One and Two | 2023-24 only, in a separate text file |
| Scotland, France, Netherlands | None. This includes the Dutch play-offs for European places. |
| Italy, Spain | No top-tier play-off files found |

### Europe

| Competition | Seasons found |
|---|---|
| Champions League | 2011-12 to 2025-26 |
| Europa League | 2020-21 to 2024-25 |
| Conference League | 2021-22 to 2024-25 |
| Qualifying rounds | Champions and Europa League 2024-25 and 2025-26 (Conference too) |
| UEFA Cup, Cup Winners' Cup, anything before 2011 | None |

Meetings between two clubs from the same country, in those files: Spain 14, England 7, Italy 6, France 2, Netherlands and Scotland none.

## Kaggle: longer histories, weaker rights

I searched by competition name and opened the most promising files. A search is not a complete survey.

| Dataset | What I counted in it | Licence shown by uploader | Where it came from |
|---|---|---|---|
| [andritar](https://www.kaggle.com/datasets/andritar/association-football-games-since-19981999) | England: top four tiers **with play-offs**, FA Cup, League Cup, 1998-99 to part of 2024-25 | MIT | soccer24.com, a commercial site |
| [willfitzhugh](https://www.kaggle.com/datasets/willfitzhugh/european-soccer-data) | Main cup of England, Spain, Italy, France from 2002-03; Champions League from 2002-03; Europa League from 2009-10; ends early in 2022-23 | CC0 | Not stated in what I read |
| [mattcrawforddata](https://www.kaggle.com/datasets/mattcrawforddata/world-football-historical-match-results) | No domestic cups; Europe from 2011-12 | CC BY 4.0 | openfootball and similar |

- The andritar league scores tally well with football-data: of 52,672 matches from 1998-99 to 2023-24, only 9 scorelines had no counterpart (same comparison method as above).
- Some cup seasons in willfitzhugh are clearly incomplete (France 2002-03 has 3 matches; Italy 2002-03 and 2003-04 have 14).
- Neither has Scottish or Dutch cups.
- An uploader can only licence what they own. A copy of a commercial site's results with an "MIT" label does not clearly give us the right to reuse it.
- Neither file is being updated in step with the season.

### Why partial cup data is a problem

A missing match can make the site wrong, not just incomplete. If a team beat an opponent in a cup tie we do not hold, the site would show them as still not having beaten that opponent, with the wrong "last win" date.

## Fixtures ("coming up")

**football-data.co.uk** has one [fixtures file](https://football-data.co.uk/fixtures.csv), updated twice a week: Fridays for the weekend, Tuesdays for midweek.

- It only looks a few days ahead. Today's file covers 29 and 30 December.
- Today it lists 46 matches from England's top four tiers and 6 from Scotland's top tier.
- It lists none for France, Netherlands, Italy or Spain today. I have not checked whether that is only because they have no matches on those dates.
- It has no cup or European matches today. It is described as covering league divisions.

**openfootball** has longer, full-season lists for some leagues:

| League | 2026-27 list |
|---|---|
| England top two tiers, Spain, Italy | 380 to 552 matches each, full season |
| France, Netherlands | 306 each, full season |
| Scotland | 156 matches, not a full season |
| England third and fourth tiers | No file |

Its results lag well behind (for example Italy has 50 scores against football-data's 160), and I have not checked how quickly it picks up date changes.

## Team names

- **Within football-data**, names are mostly consistent. Cases to fix or keep apart:

| Names | What to do |
|---|---|
| Roda / Roda JC | Merge |
| Sparta / Sparta Rotterdam | Merge |
| Boston / Boston Utd | Merge |
| Villareal / Villarreal | Merge (a typo) |
| Telford United / AFC Telford United | Decide: the second is a re-formed club |
| Wimbledon, AFC Wimbledon, Milton Keynes Dons | Keep separate (recommended) |
| Ajaccio / Ajaccio GFCO | Keep separate: different clubs |
| Chester (before and after 2010) | Decide: one name covers an old club and its successor |

This list comes from reading the names, so it may not be complete.

- **Between sources** it is a bigger job. football-data writes "Man United" or "Inter"; openfootball writes "Manchester United FC" or "FC Internazionale Milano", and spells the same club several ways across seasons. Every extra source needs a hand-checked lookup table.

## Reuse terms

**football-data.co.uk**, in its own words: the data is free, "however its use is intended for private individuals only, NOT commerical or data training products using automated bots/scrapers/AI."

- A personal, non-commercial site seems in the spirit of this.
- It does not say whether you may republish results or statistics on a public site.
- A weekly script is arguably an "automated bot".
- Its [robots.txt](https://football-data.co.uk/robots.txt) blocks several AI crawlers, including Anthropic's. **You should know that I, an AI, downloaded 327 of its results files with a script for this check**, plus a few of its pages. I saw these terms only after starting.
- Email the owner before going public: say it is a personal site, shows derived records, and fetches a few files weekly. Do not copy their raw files into the public repository.

**openfootball** is CC0, so there is no restriction.

I have not taken legal advice, and this is not it.

## Other websites

You allowed five sites during this check. What I found:

| Website | Result |
|---|---|
| `www.kaggle.com` | Checked: see above |
| `www.11v11.com` | Terms allow private use only, with no republishing. Its home page refused my script. **You** can use it in a browser to check your five pairings. |
| `www.fotmob.com` | Terms forbid automated collection and reuse. Not usable. |
| `www.worldfootball.net` | Its crawling rules bar Claude. I read only those rules, so coverage is unknown. |
| `fixturedownload.com` | The same: its crawling rules bar Claude. Coverage unknown. |

Still blocked, and worth having:

| Website | Why |
|---|---|
| `en.wikipedia.org` | Play-offs and cup finals; spot checks |
| `www.rsssf.org` | Long-run cup and play-off results |

Access does not mean we may reuse what is there.

## What to cut or defer

**Keep for version 1**

- League matches for all six countries (Scotland from 1994-95).
- All the pairings, filters, team pages and last-win dates.
- "Coming up" from football-data, labelled as the next few days only.
- The weekly update, once the terms question is settled.

**Defer**

- **Domestic cups**, with their off switch.
- **European ties**, with their off switch. Very few matches, and nothing before 2011.
- **Play-offs**, with their off switch.
- **Full-season fixtures.**

**Changes to the spec**

- Say "league matches only" on the site, next to the definition of a bogey team.
- Say "since 1994" for Scotland.
- Pick your five test pairings knowing that the outside source must be filtered to league matches.

**A possible second step:** England's cups and play-offs from 1998-99, using the andritar file. I would do this only if you accept its doubtful rights, and with "cups from 1998" shown on the site. It would also need a way to add new results.

**Otherwise, bring cups back** only when a source covers a whole competition from 1993, or show it with a clear start year and accept that records may be wrong.

## Added source: Club Football Match Data

[xgabora/Club-Football-Match-Data](https://github.com/xgabora/Club-Football-Match-Data), added at your request. Credits and licence are in [SOURCES.md](SOURCES.md).

- One table of results (plus Elo ratings), copied from football-data.co.uk. League matches only.
- It runs from July 2000 to 3 September 2026, so it has nothing from 1993 to 2000 and nothing recent.
- For our divisions up to that date, 92,128 matches agree with football-data on date, teams and score, ignoring apostrophes in names. No score differs.
- It lacks 3,469 matches that football-data has, mostly in 2000-01 to 2004-05, plus all of Spain's top tier for 2006-07.
- It spells some names differently (for example "Nottm Forest").

**Use:** football-data stays the main source. This one is a cross-check and backup. Because it is a copy, it does **not** count as the independent source for your five test pairings.

Its MIT licence covers what its author can grant. It does not clearly override football-data's terms, so the permission question is unchanged.

## Added later: Germany

Checked 29 December 2026, same source (football-data.co.uk).

- Bundesliga and 2. Bundesliga, both from 1993-94: 20,540 matches so far. Every finished season is complete.
- Against Club Football Match Data, 15,331 matches are in both and one differs: Union Berlin v Bochum, 14 December 2024. It finished 1-1 and was later awarded 2-0 to Bochum. We use the awarded result, as football-data does.
- VfB Leipzig (1990s) and RB Leipzig are different clubs and are kept apart.

## Still open

1. Should the two GitHub collections be checked before cups are revisited? This session was not permitted to open them.

**Permission (decided 29 December 2026):** football-data.co.uk will not be asked. The owner of this project says it is for personal use and will not be rerun often. This replaces the advice above to email first.
