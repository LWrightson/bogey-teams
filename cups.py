"""England's FA Cup and League Cup, 1993-94 to 2024-25, joined from three GitHub collections.

Only meetings of two clubs that have league results here are kept. Coverage, known gaps and
licences are in SOURCES.md. The files are fixed copies (see SOURCES), so they never change.
"""
import csv
import datetime as dt
import re
import urllib.request

UNTIL = "May 2025"
FIRST_SEASON, LAST_SEASON = 1993, 2024
FIRST_OPEN = 2018  # openfootball has every season from here
# engsoccerdata's later seasons were copied or reworked from 11v11, which bars republishing.
ENG_FA_CUP = range(1993, 2017)
ENG_LEAGUE_CUP = range(1993, 1996)  # only to add round 1, which the goals files lack until 1996-97

GITHUB = "https://raw.githubusercontent.com/"
ENG = GITHUB + "jalapic/engsoccerdata/872c5c354161ace8408f3091b758c6af4cccca94/data-raw/"
GOALS = GITHUB + "schochastics/football-data/6ba5e7e8f8657b6ccdeb0e89778765423f8d5aaf/data/goals_time/"
OPEN = GITHUB + "openfootball/england/00cad7f57d557747f29980b0879f358a9386b89b/"


def season_name(season):
    return f"{season}-{(season + 1) % 100:02d}"


SOURCES = {  # file in raw/cups/ -> address
    "engsoccerdata-facup.csv": ENG + "facup.csv",
    "engsoccerdata-leaguecup.csv": ENG + "leaguecup.csv",
    "goals-eng-fa-cup.csv": GOALS + "eng-fa-cup.csv",
    "goals-eng-league-cup.csv": GOALS + "eng-league-cup.csv",
    **{f"{cup}-{season_name(s)}.txt": f"{OPEN}{season_name(s)}/{cup}.txt"
       for s in range(FIRST_OPEN, LAST_SEASON + 1) for cup in ("facup", "eflcup")},
}

# Name in the cup files, without a final FC or AFC -> name in the league files.
NAMES = {
    "Accrington Stanley": "Accrington", "Aldershot Town": "Aldershot", "AFC Bournemouth": "Bournemouth",
    "Birmingham City": "Birmingham", "Blackburn Rovers": "Blackburn", "Bolton Wanderers": "Bolton",
    "Boston United": "Boston", "Bradford City": "Bradford", "Brighton & Hove Albion": "Brighton",
    "Bristol Rovers": "Bristol Rvs", "Burton Albion": "Burton", "Cambridge United": "Cambridge",
    "Cardiff City": "Cardiff", "Carlisle United": "Carlisle", "Charlton Athletic": "Charlton",
    "Cheltenham Town": "Cheltenham", "Chester City": "Chester", "Colchester United": "Colchester",
    "Coventry City": "Coventry", "Crewe Alexandra": "Crewe", "Dagenham & Redbridge": "Dag and Red",
    "Dagenham and Redbridge": "Dag and Red", "Derby County": "Derby", "Doncaster Rovers": "Doncaster",
    "Exeter City": "Exeter", "Forest Green Rovers": "Forest Green", "Grimsby Town": "Grimsby",
    "Halifax Town": "Halifax", "Harrogate Town": "Harrogate", "Hartlepool United": "Hartlepool",
    "Hereford United": "Hereford", "Hereford Town": "Hereford", "Huddersfield Town": "Huddersfield",
    "Hull City": "Hull", "Ipswich Town": "Ipswich", "Kidderminster Harriers": "Kidderminster",
    "Leeds United": "Leeds", "Leicester City": "Leicester", "Lincoln City": "Lincoln", "Luton Town": "Luton",
    "Macclesfield Town": "Macclesfield", "Manchester City": "Man City", "Manchester United": "Man United",
    "Mansfield Town": "Mansfield", "Newcastle United": "Newcastle", "Northampton Town": "Northampton",
    "Norwich City": "Norwich", "Nottingham Forest": "Nott'm Forest", "Oldham Athletic": "Oldham",
    "Oxford United": "Oxford", "Peterborough United": "Peterboro", "Plymouth Argyle": "Plymouth",
    "Preston North End": "Preston", "Queens Park Rangers": "QPR", "Rotherham United": "Rotherham",
    "Rushden & Diamonds": "Rushden & D", "Salford City": "Salford", "Scunthorpe United": "Scunthorpe",
    "Sheffield Wednesday": "Sheffield Weds", "Shrewsbury Town": "Shrewsbury", "Southend United": "Southend",
    "Stevenage Borough": "Stevenage", "Stockport County": "Stockport", "Stoke City": "Stoke",
    "Sutton United": "Sutton", "Swansea City": "Swansea", "Swindon Town": "Swindon",
    "Torquay United": "Torquay", "Tottenham Hotspur": "Tottenham", "Tranmere Rovers": "Tranmere",
    "West Bromwich Albion": "West Brom", "West Ham United": "West Ham", "Wigan Athletic": "Wigan",
    "Wolverhampton Wanderers": "Wolves", "Wycombe Wanderers": "Wycombe", "Yeovil Town": "Yeovil",
    "York City": "York",
}
# These clubs closed. A new club with a similar name is not the same club.
CLOSED = {"Chester": 2010, "Darlington": 2012, "Halifax": 2008, "Hereford": 2014, "Macclesfield": 2020,
          "Scarborough": 2007}


def club(name, season):
    """The league files' name for a club in the cup files (or its own name, if not listed)."""
    name = re.sub(r" A?FC$", "", " ".join(name.split()))
    name = NAMES.get(name, name)
    if name == "Milton Keynes Dons" and season < 2004:
        name = "Wimbledon"  # as in the league files
    return f"{name} (new club)" if season >= CLOSED.get(name, 9999) else name


def download(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for file, url in SOURCES.items():
        path = folder / file
        if path.exists():
            continue
        request = urllib.request.Request(url, headers={"User-Agent": "bogey-teams"})
        with urllib.request.urlopen(request, timeout=60) as response:
            path.write_bytes(response.read())


# Every reader gives (season, date, home, away, home goals, away goals, neutral ground).
# Goals include extra time but not shoot-outs, so a tie settled on penalties is a draw.

def read_engsoccerdata(path, seasons):
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            season = int(row["Season"])
            if season in seasons:
                yield (season, dt.date.fromisoformat(row["Date"]), club(row["home"], season),
                       club(row["visitor"], season), int(float(row["hgoal"])), int(float(row["vgoal"])),
                       row.get("neutral") == "yes")


def read_goals(path, neutral_semis):
    """One row per goal, so matches without a goal are missing from this source."""
    matches = {}
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            season = int(row["season"][:4])
            if not FIRST_SEASON <= season < FIRST_OPEN:
                continue
            home, away = re.match(r"(.+?) vs\. (.+?) \d+:\d+", row["game"], re.S).groups()
            key = (season, dt.date.fromisoformat(row["date"]), club(home, season), club(away, season))
            # The last goal's score. The score in "game" counts shoot-out penalties.
            goals = (int(row["GH"]), int(row["GA"]))
            matches[key] = max(goals, matches.get(key, (0, 0)), key=sum)
    finals = {}
    for season, day, home, away in matches:
        finals.setdefault(season, []).append((day, {home, away}))
    for (season, day, home, away), (hg, ag) in matches.items():
        last_day, finalists = max(finals[season], key=lambda f: f[0])
        # A goalless final is missing, which leaves a January semi-final as the last match.
        neutral = last_day.month >= 2 and {home, away} == finalists and (last_day - day).days <= 21
        if neutral_semis and (last_day - day).days <= 45 and day.month >= 4:
            neutral = True
        yield season, day, home, away, hg, ag, neutral


FIXTURE = re.compile(r"^\s+(?:\d\d:\d\d\s+)?(\S.*?)\s+v (\S.*?)\s{2,}(\S.*)$")
DAY = re.compile(r"^\s+(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) ([A-Z][a-z]{2}) (\d+)(?: (\d{4}))?\s*$")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def open_score(text):
    """'3-5 pen. 2-2 a.e.t. (2-2, 0-0)' and '2-4 pen. (2-2, 1-1)' are both 2-2 draws."""
    scores = [(int(h), int(a)) for h, a in re.findall(r"(\d+)-(\d+)", text)]
    return scores[1 if "pen." in text else 0]


def read_openfootball(path, season, neutral_rounds):
    day, year, stage = None, season, ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("▪"):
            stage = line[1:].strip()
        elif found := DAY.match(line):
            year = int(found[3] or year)
            day = dt.date(year, MONTHS.index(found[1]) + 1, int(found[2]))
        elif found := FIXTURE.match(line):
            if found[3].startswith("["):  # cancelled or awarded: not played
                continue
            yield (season, day, club(found[1], season), club(found[2], season),
                   *open_score(found[3]), stage in neutral_rounds)
        elif " v " in line:
            raise ValueError(f"{path.name}: cannot read {line!r}")


def fa_cup(folder):
    main = list(read_engsoccerdata(folder / "engsoccerdata-facup.csv", ENG_FA_CUP))
    seen = {}
    for season, day, home, away, *_ in main:
        seen.setdefault((season, frozenset((home, away))), []).append(day)
    yield from main
    for match in read_goals(folder / "goals-eng-fa-cup.csv", neutral_semis=True):
        season, day, home, away = match[:4]
        days = seen.get((season, frozenset((home, away))), [])
        # Before 2017-18 this only fills in replays that engsoccerdata lacks.
        if not any(abs((day - other).days) <= 3 for other in days):
            yield match


def league_cup(folder):
    main = list(read_goals(folder / "goals-eng-league-cup.csv", neutral_semis=False))
    seen = {(season, home, away) for season, _, home, away, *_ in main}
    yield from main
    for match in read_engsoccerdata(folder / "engsoccerdata-leaguecup.csv", ENG_LEAGUE_CUP):
        season, _, home, away = match[:4]
        if (season, home, away) not in seen:
            yield match


def load(folder, clubs):
    """Cup matches between two of these clubs: (date, home, away, home goals, away goals, neutral)."""
    missing = [file for file in SOURCES if not (folder / file).exists()]
    if missing:
        raise ValueError(f"missing cup files: {', '.join(missing)}. Run: python3 build.py --download")
    found = list(fa_cup(folder)) + list(league_cup(folder))
    for season in range(FIRST_OPEN, LAST_SEASON + 1):
        name = season_name(season)
        found += read_openfootball(folder / f"facup-{name}.txt", season, {"Semifinals", "Final"})
        found += read_openfootball(folder / f"eflcup-{name}.txt", season, {"Final"})
    absent = clubs - {name for match in found for name in match[2:4]}
    if absent:
        raise ValueError(f"no cup matches for {', '.join(sorted(absent))}: check NAMES in cups.py")
    return sorted(match[1:] for match in found if match[2] in clubs and match[3] in clubs)
