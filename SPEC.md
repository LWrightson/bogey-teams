# Bogey Teams: version 1 spec

**Goal:** a personal site, for phone and laptop, showing who each team struggles to beat.

**Bogey team:** an opponent not beaten in N or more meetings (default 6), in league matches since 1993 (Scotland since 1994). Draws do not end the run. The site says “league matches only”.

## MVP scope

- Leagues: the top tier in France, Scotland, Netherlands, Italy and Spain; England’s top four tiers; Germany’s top two.
- All pairings ranked by winless matches or time, with the **last win date** prominent.
- Filters: league, venue, minimum, current rivals.
- Team page (current and past bogeys, longest gaps), “coming up” fixtures, updates run by hand.

**Added after v1:** an “Include England’s cups” switch, off by default: FA Cup and League Cup, 1993-94 to May 2025. England only, because no usable source covers the other countries (see SOURCES.md).

**Not in v1:** other domestic cups, play-offs and European ties (see DATA-CHECK.md), other lower divisions, live scores, accounts, app. **Later:** a European table with cross-country pairs (5+ meetings).

## Acceptance criteria

1. All seven countries load, one name per team.
2. Five pairings I choose match an independent source.
3. Filters and team pages give correct results.
4. The main table shows each last win date, if any.
5. An update run by hand brings in new results, and the page shows its date.
6. It works on a phone without sideways scrolling.
7. It shows the source credits in SOURCES.md.

**Approach:** a script turns result files (football-data.co.uk, checked against [Club Football Match Data](SOURCES.md)) into data for plain web pages on GitHub. Check coverage and terms first, then build England’s leagues, then add the rest.

## Risks to check

- Fixture data may be short-range or incomplete.
- On a free GitHub account, Pages needs a public repository, so anyone with the link could see the site.
