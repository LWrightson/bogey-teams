# bogey-teams
A visualisation of footballs biggest bogey teams

England's top four tiers, Germany's top two and the top divisions of Scotland, France, the Netherlands, Italy and Spain. League matches, with a switch (off by default) that adds England's FA Cup and League Cup to May 2025. See [SPEC.md](SPEC.md).

## Build

Needs Python 3, nothing else.

```bash
python3 build.py --download
```

Run the same command again whenever you want new results and fixtures. Then open `site/index.html`. Result files go in `raw/` and the summary in `site/data.js`; neither is committed.

Read "Reuse terms" in [DATA-CHECK.md](DATA-CHECK.md) before downloading or publishing.

## Publish

1. Once, in the repository: Settings > Pages > Source: **GitHub Actions**.
2. Each time you want fresh results: Actions > **Update and publish** > Run workflow.

The site is public: anyone with the link can see it.

## Add a section

The menu is built from `SECTIONS` in `site/app.js`. Write a view, then add an entry with its address, heading, intro and the filters it uses. It does not have to be about bogey teams.

Badge colours are in `site/colours.js`. A club missing from that list gets a plain badge, so add new clubs there.

Club spellings and display names are in `clubs.py`. The cup files' names are in `cups.py`.

## Test

```bash
python3 -m unittest discover tests
```

Data sources and credits: [SOURCES.md](SOURCES.md)
