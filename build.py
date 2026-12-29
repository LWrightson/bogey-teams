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
import urllib.request

import cups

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
STORE_FROM = 3  # shortest run kept; the page's "minimum" filter cannot go below this
# Finished seasons that are short on purpose (2019-20 was cut short).
SHORT_SEASONS = {(div, 2019) for div in ("E2", "E3", "SC0", "F1", "N1")}
ALIASES = {  # other spelling in the results files -> usual spelling in them
    "Roda": "Roda JC",
    "Sparta": "Sparta Rotterdam",
    "Villareal": "Villarreal",
    "Dusseldorf": "Fortuna Dusseldorf",
    "FSV Frankfurt": "Frankfurt FSV",
    "M'Gladbach": "M'gladbach",
    "MGladbach": "M'gladbach",
    "Preußen Münster": "Preussen Munster",
    "RW Essen": "Essen",
}
DISPLAY = {  # shorthand in the results files -> name shown on the site
    "Bristol Rvs": "Bristol Rovers",
    "Dag and Red": "Dagenham & Redbridge",
    "Milton Keynes Dons": "MK Dons",
    "Peterboro": "Peterborough",
    "Rushden & D": "Rushden & Diamonds",
    "Sheffield Weds": "Sheffield Wednesday",
    "Inverness C": "Inverness CT",
    "Raith Rvs": "Raith Rovers",
    "Paris SG": "Paris Saint-Germain",
    "Den Haag": "ADO Den Haag",
    "For Sittard": "Fortuna Sittard",
    "Graafschap": "De Graafschap",
    "Nijmegen": "NEC Nijmegen",
    "Waalwijk": "RKC Waalwijk",
    "Ath Bilbao": "Athletic Bilbao",
    "Ath Madrid": "Atlético Madrid",
    "Espanol": "Espanyol",
    "La Coruna": "Deportivo La Coruña",
    "Sociedad": "Real Sociedad",
    "Sp Gijon": "Sporting Gijón",
    "Vallecano": "Rayo Vallecano",
    "CZ Jena": "Carl Zeiss Jena",
    "Ein Frankfurt": "Eintracht Frankfurt",
    "Ein Trier": "Eintracht Trier",
    "Essen": "Rot-Weiss Essen",
    "F Koln": "Fortuna Köln",
    "FC Koln": "Köln",
    "Fortuna Dusseldorf": "Fortuna Düsseldorf",
    "Frankfurt FSV": "FSV Frankfurt",
    "Greuther Furth": "Greuther Fürth",
    "Gutersloh": "Gütersloh",
    "Leipzig": "VfB Leipzig",
    "Lubeck": "Lübeck",
    "M'gladbach": "Borussia Mönchengladbach",
    "Munich 1860": "1860 Munich",
    "Nurnberg": "Nürnberg",
    "Osnabruck": "Osnabrück",
    "Preussen Munster": "Preußen Münster",
    "Saarbrucken": "Saarbrücken",
    "Stuttgarter K": "Stuttgarter Kickers",
    "TB Berlin": "Tennis Borussia Berlin",
    "Wurzburger Kickers": "Würzburger Kickers",
}


def season_of(day):
    return day.year if day.month >= 7 else day.year - 1


def file_name(div, season):
    return f"{div}_{season % 100:02d}{(season + 1) % 100:02d}.csv"


def fetch(url, path):
    request = urllib.request.Request(url, headers={"User-Agent": "bogey-teams"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
    if not body.lstrip(b"\xef\xbb\xbf").startswith(b"Div,"):
        raise ValueError(f"{url} did not return a results file")
    path.write_bytes(body)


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
                fetch(url, path)
            except (OSError, ValueError):
                # A new season's file may not exist yet in July and August.
                if season == now and today.month in (7, 8):
                    continue
                raise
    fetch(base + "fixtures.csv", raw / "fixtures.csv")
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


def team(name):
    name = name.strip()
    return ALIASES.get(name, name)


def season_size(div, teams):
    """Matches in a full season. Scotland's clubs have met three or four times."""
    if div == "SC0":
        return {10: 180, 12: 228}.get(teams)
    return teams * (teams - 1)


def load(raw, today):
    """Return (matches sorted by date, {team: current division}, {team: country})."""
    matches, current, countries, problems = [], {}, {}, []
    now = season_of(today)
    for div, (country, _, first) in DIVISIONS.items():
        present = [s for s in range(first, now + 1) if (raw / file_name(div, s)).exists()]
        if not present:
            problems.append(f"no files for {div}")
            continue
        latest = max(present)
        if latest < now and today.month not in (7, 8):
            problems.append(f"missing file {file_name(div, now)}")
        for season in range(first, latest + 1):
            path = raw / file_name(div, season)
            if not path.exists():
                problems.append(f"missing file {path.name}")
                continue
            found, teams = 0, set()
            for row in read_rows(path):
                home, away = team(row["HomeTeam"]), team(row["AwayTeam"])
                matches.append((parse_date(row["Date"]), home, away, int(row["FTHG"]), int(row["FTAG"])))
                teams |= {home, away}
                found += 1
            for name in teams:
                if countries.setdefault(name, country) != country:
                    problems.append(f"{name} appears in both {countries[name]} and {country}")
            if season == latest:
                current.update({name: div for name in teams})
            finished = season < latest and (div, season) not in SHORT_SEASONS
            if finished and found != season_size(div, len(teams)):
                problems.append(f"{path.name}: {found} matches for {len(teams)} teams")
    if problems:
        raise ValueError("results are incomplete:\n" + "\n".join(problems))
    matches.sort()
    return matches, current, countries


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


def summarise(matches, names=None):
    """Runs for every (team, opponent), for all meetings, home only and away only.

    A cup match has a sixth value: True on neutral ground, which counts as neither home nor away.
    """
    pairs = {}
    for day, home, away, hg, ag, *neutral in matches:
        at_home, at_away = (None, None) if any(neutral) else (True, False)
        pairs.setdefault((home, away), []).append((day, hg, ag, at_home))
        pairs.setdefault((away, home), []).append((day, ag, hg, at_away))
    names = names or sorted({name for pair in pairs for name in pair})
    index = {name: number for number, name in enumerate(names)}
    views = {}
    for view, keep in (("all", (True, False, None)), ("home", (True,)), ("away", (False,))):
        current, past = [], []
        for (a, b), meetings in sorted(pairs.items()):
            ended, running = winless_runs([m[:3] for m in meetings if m[3] in keep])
            for length, first, won in ended:
                if length >= STORE_FROM:
                    past.append([index[a], index[b], length, first.isoformat(), won.isoformat()])
            if running and running["length"] >= STORE_FROM:
                win = running["last_win"]
                current.append([index[a], index[b], running["length"], running["since"].isoformat(),
                                running["draws"], running["losses"],
                                [win[0].isoformat(), win[1], win[2]] if win else None])
        views[view] = {"current": current, "past": past}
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
    league = [match for match in matches if match[1] in english]
    _, with_cups = summarise(sorted(league + cups.load(raw / "cups", english)), names)
    data = {
        "built": today.isoformat(),
        "resultsTo": matches[-1][0].isoformat(),
        "matches": len(matches),
        "divisions": {code: [country, league] for code, (country, league, _) in DIVISIONS.items()},
        "teams": [[DISPLAY.get(name, name), current.get(name), countries[name]] for name in names],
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
