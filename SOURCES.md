# Data sources and credits

The site must show the credits below (the licence text can sit on a linked page).

## Club Football Match Data

Gábor, A. (2026). *Club Football Match Data*. Retrieved from https://github.com/xgabora/Club-Football-Match-Data/

- Author: Adam Gábor ([ORCID 0009-0001-9252-5976](https://orcid.org/0009-0001-9252-5976)), Faculty of Informatics and Information Technologies, Slovak University of Technology in Bratislava.
- Version checked: commit `25882a5`, 6 September 2026. Retrieved 29 December 2026.
- Used for: checking league results from 2000 onwards (`check.py`).
- Its match results come from Football-Data.co.uk. Its Elo ratings (from ClubElo) are not used.

Licence:

```text
MIT License

Copyright (c) 2025 xgabora

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Football-Data.co.uk

League results and fixtures from [Football-Data.co.uk](https://www.football-data.co.uk/).

This is a credit, not permission. Its terms say the data is for private individuals only, not bots or AI. See "Reuse terms" in [DATA-CHECK.md](DATA-CHECK.md).

## England's cups

Read by `cups.py` from fixed copies, for the "Include England's cups" switch. FA Cup from round 1 and League Cup, 1993-94 to 2024-25. Only ties between two clubs with league results here are used.

| Seasons | FA Cup | League Cup |
|---|---|---|
| 1993-94 to 1995-96 | engsoccerdata | schochastics, plus engsoccerdata for round 1 and goalless draws |
| 1996-97 to 2016-17 | engsoccerdata, plus schochastics for missing replays | schochastics |
| 2017-18 | schochastics | schochastics |
| 2018-19 to 2024-25 | openfootball | openfootball |

- **engsoccerdata:** James P. Curley (2016). *engsoccerdata: English Soccer Data 1871-2016*. R package version 0.1.5. [doi:10.5281/zenodo.13158](https://doi.org/10.5281/zenodo.13158), [GitHub](https://github.com/jalapic/engsoccerdata). Its README says free for non-commercial use, with credit; its package file says GPL (>= 2).
- **schochastics:** contains information from [schochastics/football-data](https://github.com/schochastics/football-data), which is made available under the [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/).
- **openfootball:** [openfootball/england](https://github.com/openfootball/england), CC0.

**Left out on purpose:** engsoccerdata's League Cup from 1996-97 and FA Cup from 2017-18. Its code shows results being copied from 11v11.com, whose terms bar republishing. The seasons used here were in engsoccerdata before that code was added, but it does not say where they came from. Nor does schochastics.

**Known gaps:**

- Nothing after May 2025, so a run shown with cups on may have ended since.
- Goalless draws are missing from the League Cup from 1996-97 to 2017-18 and from the 2017-18 FA Cup. Some runs are a match or so short. A missing 0-0 cannot change a last win.
- About a dozen League Cup second legs in 1993-94 to 1995-96 finished level over the two matches. Any extra-time goals in them may be missing.

A tie settled on penalties counts as a draw. Finals and FA Cup semi-finals count as neither home nor away.
