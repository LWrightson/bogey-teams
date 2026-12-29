#!/usr/bin/env python3
"""Turn football-data.co.uk result files into site/data.js (seven countries, see DIVISIONS).

    python3 build.py --download   fetch new files into raw/, then build
    python3 build.py              build from the files already in raw/
"""
import argparse
import csv
import datetime as dt
import json
import pathlib
import sys
from typing import NamedTuple

import cups
import fetch
from clubs import display, team

ROOT = pathlib.Path(__file__).parent
BASE = "https://football-data.co.uk/"
# code in the files -> (country, league, first season available)
DIVISIONS = {
    "E0": ("England", "Premier League", 1993),
    "E1": ("England", "Championship", 1993),
    "E2": ("England", "League One", 1993),
    "E3": ("England", "League Two", 1993),
    "SC0": ("Scotland", "Premiership", 1994),
    "F1": ("France", "Ligue 1", 1993),
    "N1": ("Netherlands", "Eredivisie", 1993),
    "I1": ("Italy", "Serie A", 1993),
    "SP1": ("Spain", "La Liga", 1993),
    "D1": ("Germany", "Bundesliga", 1993),
    "D2": ("Germany", "2. Bundesliga", 1993),
}
FIRST_SEASON = min(first for _, _, first in DIVISIONS.values())
SUMMER = (7, 8)  # months when a new season's file may not exist yet
STORE_FROM = 3  # shortest run kept; the page's "minimum" filter starts here
# Finished seasons that are short on purpose (2019-20 was cut short).
SHORT_SEASONS = {(div, 2019) for div in ("E2", "E3", "SC0", "F1", "N1")}


class Match(NamedTuple):
    day: dt.date
    home: str
    away: str
    home_goals: int
    away_goals: int
    neutral: bool = False  # only cup matches can be on neutral ground


def season_of(day):
    return day.year if day.month >= 7 else day.year - 1


def file_name(div, season):
    return f"{div}_{season % 100:02d}{(season + 1) % 100:02d}.csv"


def is_results(body):
    return body.removeprefix(b"\xef\xbb\xbf").startswith(b"Div,")


def download(raw, today, base=BASE):
    """Older seasons are fetched once; the last two seasons and fixtures every time."""
    raw.mkdir(exist_ok=True)
    now = season_of(today)
    for season in range(FIRST_SEASON, now + 1):
        for div, (_, _, first) in DIVISIONS.items():
            path = raw / file_name(div, season)
            if season < first or (path.exists() and season < now - 1):
                continue
            url = f"{base}mmz4281/{path.stem.split('_')[1]}/{div}.csv"
            try:
                fetch.save(url, path, is_results)
            except (OSError, ValueError):
                if season == now and today.month in SUMMER:
                    continue
                raise
    fetch.save(base + "fixtures.csv", raw / "fixtures.csv", is_results)
    cups.download(raw / "cups")


def read_rows(path):
    data = path.read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    for row in csv.DictReader(text.splitlines()):
        if (row.get("HomeTeam") or "").strip() and (row.get("AwayTeam") or "").strip():
            yield row


def parse_date(text):
    day, month, year = (int(part) for part in text.strip().split("/"))
    if year < 100:
        year += 1900 if year >= 90 else 2000
    return dt.date(year, month, day)


def season_size(div, teams):
    """Matches in a full season. Scotland's clubs have met three or four times."""
    if div == "SC0":
        return {10: 180, 12: 228}.get(teams)
    return teams * (teams - 1)


def read_season(path):
    return [Match(parse_date(row["Date"]), team(row["HomeTeam"]), team(row["AwayTeam"]),
                  int(row["FTHG"]), int(row["FTAG"])) for row in read_rows(path)]


def load(raw, today):
    """Return (matches sorted by date, {team: current division}, {team: country}).

    Raises ValueError listing every missing file, short season and club found in two countries.
    """
    matches, current, countries, problems = [], {}, {}, []
    now = season_of(today)
    for div, (country, _, first) in DIVISIONS.items():
        present = [s for s in range(first, now + 1) if (raw / file_name(div, s)).exists()]
        if not present:
            problems.append(f"no files for {div}")
            continue
        latest = max(present)
        if latest < now and today.month not in SUMMER:
            problems.append(f"missing file {file_name(div, now)}")
        for season in range(first, latest + 1):
            path = raw / file_name(div, season)
            if season not in present:
                problems.append(f"missing file {path.name}")
                continue
            played = read_season(path)
            matches += played
            teams = {name for match in played for name in (match.home, match.away)}
            for name in teams:
                if countries.setdefault(name, country) != country:
                    problems.append(f"{name} appears in both {countries[name]} and {country}")
            if season == latest:
                current.update(dict.fromkeys(teams, div))
            finished = season < latest and (div, season) not in SHORT_SEASONS
            if finished and len(played) != season_size(div, len(teams)):
                problems.append(f"{path.name}: {len(played)} matches for {len(teams)} teams")
    if problems:
        raise ValueError("results are incomplete:\n" + "\n".join(problems))
    return sorted(matches), current, countries


def winless_runs(meetings):
    """Split one team's meetings with one opponent into stretches without a win.

    meetings: (date, goals_for, goals_against), oldest first.
    Returns (ended, open): ended is a list of (length, first_date, winning_date);
    open is None or a dict for the stretch still running.
    """
    ended, run, last_win = [], [], None
    for day, scored, conceded in meetings:
        if scored > conceded:
            if run:
                ended.append((len(run), run[0][0], day))
            run, last_win = [], (day, scored, conceded)
        else:
            run.append((day, scored == conceded))
    if not run:
        return ended, None
    draws = sum(drawn for _, drawn in run)
    return ended, {"length": len(run), "since": run[0][0], "draws": draws,
                   "losses": len(run) - draws, "last_win": last_win}


def current_row(run):
    win = run["last_win"]
    return [run["length"], run["since"].isoformat(), run["draws"], run["losses"],
            [win[0].isoformat(), win[1], win[2]] if win else None]


def summarise(matches, names=None):
    """Runs for every (club, opponent), for all meetings, home only and away only.

    A match on neutral ground counts as neither home nor away.
    """
    pairs = {}  # (club, opponent) -> view -> meetings
    for day, home, away, home_goals, away_goals, neutral in matches:
        for club, opponent, venue, meeting in (
                (home, away, "home", (day, home_goals, away_goals)),
                (away, home, "away", (day, away_goals, home_goals))):
            meetings = pairs.setdefault((club, opponent), {"all": [], "home": [], "away": []})
            meetings["all"].append(meeting)
            if not neutral:
                meetings[venue].append(meeting)
    names = names or sorted({club for club, _ in pairs})
    index = {name: number for number, name in enumerate(names)}
    views = {view: {"current": [], "past": []} for view in ("all", "home", "away")}
    for (club, opponent), by_view in sorted(pairs.items()):
        pair = [index[club], index[opponent]]
        for view, meetings in by_view.items():
            ended, running = winless_runs(meetings)
            views[view]["past"] += [pair + [length, first.isoformat(), won.isoformat()]
                                    for length, first, won in ended if length >= STORE_FROM]
            if running and running["length"] >= STORE_FROM:
                views[view]["current"].append(pair + current_row(running))
    return names, views


def load_fixtures(path, names, today):
    index = {name: number for number, name in enumerate(names)}
    fixtures = []
    if not path.exists():
        return fixtures
    for row in read_rows(path):
        if row["Div"] not in DIVISIONS:
            continue
        day = parse_date(row["Date"])
        home, away = team(row["HomeTeam"]), team(row["AwayTeam"])
        if day < today:
            continue
        unknown = [name for name in (home, away) if name not in index]
        if unknown:
            print(f"warning: no results for fixture team {', '.join(unknown)}", file=sys.stderr)
            continue
        fixtures.append([day.isoformat(), row.get("Time", ""), row["Div"], index[home], index[away]])
    return sorted(fixtures)


def build(raw, out, today):
    matches, current, countries = load(raw, today)
    names, views = summarise(matches)
    english = {name for name in names if countries[name] == "England"}
    league = [match for match in matches if match.home in english]
    _, with_cups = summarise(sorted(league + [Match(*tie) for tie in cups.load(raw / "cups", english)]), names)
    data = {
        "built": today.isoformat(),
        "resultsTo": matches[-1].day.isoformat(),
        "matches": len(matches),
        "firstSeason": FIRST_SEASON,
        "shortestRun": STORE_FROM,
        "divisions": {code: [country, league] for code, (country, league, _) in DIVISIONS.items()},
        "teams": [[display(name), current.get(name), countries[name]] for name in names],
        "views": views,
        "cupsUntil": cups.UNTIL,
        "cupViews": with_cups,  # England only: league and cup matches together
        "fixtures": load_fixtures(raw / "fixtures.csv", names, today),
    }
    out.write_text("window.DATA=" + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--download", action="store_true", help="fetch result files first")
    parser.add_argument("--raw", type=pathlib.Path, default=ROOT / "raw")
    args = parser.parse_args()
    today = dt.date.today()
    if args.download:
        download(args.raw, today)
    data = build(args.raw, ROOT / "site" / "data.js", today)
    print(f"{data['matches']} matches, {len(data['teams'])} clubs, results to {data['resultsTo']}, "
          f"{len(data['fixtures'])} fixtures")


if __name__ == "__main__":
    main()
