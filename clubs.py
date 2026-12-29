"""Club names in the football-data.co.uk files. The cup files' names are in cups.py."""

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


def team(name):
    """One name per club, whichever way a results file spells it."""
    name = name.strip()
    return ALIASES.get(name, name)


def display(name):
    return DISPLAY.get(name, name)
