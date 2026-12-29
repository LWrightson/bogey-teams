# Bogey Teams: version 1 spec

**Goal:** a personal site, for phone and laptop, showing who each team struggles to beat.

**Bogey team:** an opponent not beaten in N or more meetings (default 6), since 1993. Each leg counts; draws, including shoot-outs, do not end the run.

## MVP scope

- Leagues: the top tier in France, Scotland, Netherlands, Italy and Spain; England’s top four tiers.
- Domestic cups, play-offs and European ties (same-country clubs), each with an off switch.
- All pairings ranked by winless matches or time, with the **last win date** prominent.
- Filters: league, venue, minimum, current rivals.
- Team page (current and past bogeys, longest gaps), “coming up” fixtures, weekly update.

**Not in v1:** other lower divisions, live scores, accounts, app. **Later:** a European table with cross-country pairs (5+ meetings).

## Acceptance criteria

1. All six leagues load, one name per team.
2. Five pairings I choose match an independent source.
3. Filters, switches and team pages give correct results.
4. The main table shows each last win date, if any.
5. The weekly update runs unaided and shows its date.
6. It works on a phone without sideways scrolling.

**Approach:** a script turns result files (football-data.co.uk for leagues, other sources for cups, play-offs and Europe) into data for plain web pages on GitHub. Check coverage and terms first, then build England’s leagues, then add the rest.

## Risks to check

- Fixture data may be short-range or incomplete.
- On a free GitHub account, Pages needs a public repository, so anyone with the link could see the site.
