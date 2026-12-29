# bogey-teams
A visualisation of footballs biggest bogey teams

England's top four tiers and the top divisions of Scotland, France, the Netherlands, Italy and Spain. League matches only. See [SPEC.md](SPEC.md).

## Build

Needs Python 3, nothing else.

```bash
python3 build.py --download
```

Run the same command again whenever you want new results and fixtures. Then open `site/index.html`. Result files go in `raw/` and the summary in `site/data.js`; neither is committed.

Read "Reuse terms" in [DATA-CHECK.md](DATA-CHECK.md) before downloading or publishing.

## Test

```bash
python3 -m unittest discover tests
```

Data sources and credits: [SOURCES.md](SOURCES.md)
