import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build

D = dt.date


class Runs(unittest.TestCase):
    def test_draws_do_not_end_a_run_and_a_win_does(self):
        meetings = [(D(2000, 1, 1), 0, 1), (D(2001, 1, 1), 1, 1), (D(2002, 1, 1), 2, 0),
                    (D(2003, 1, 1), 0, 0), (D(2004, 1, 1), 1, 3)]
        ended, running = build.winless_runs(meetings)
        self.assertEqual(ended, [(2, D(2000, 1, 1), D(2002, 1, 1))])
        self.assertEqual((running["length"], running["draws"], running["losses"]), (2, 1, 1))
        self.assertEqual(running["last_win"], (D(2002, 1, 1), 2, 0))

    def test_never_won_and_just_won(self):
        _, running = build.winless_runs([(D(2000, 1, 1), 0, 1)])
        self.assertIsNone(running["last_win"])
        self.assertIsNone(build.winless_runs([(D(2000, 1, 1), 1, 0)])[1])

    def test_venues_are_counted_separately(self):
        # A never beats B at home but wins away.
        matches = []
        for year in range(2000, 2004):
            matches.append((D(year, 1, 1), "A", "B", 0, 0))
            matches.append((D(year, 2, 1), "B", "A", 0, 1))
        names, views = build.summarise(matches)
        a, b = names.index("A"), names.index("B")
        home = [r for r in views["home"]["current"] if r[:2] == [a, b]]
        self.assertEqual(home[0][2], 4)
        self.assertFalse([r for r in views["away"]["current"] if r[:2] == [a, b]])
        self.assertFalse([r for r in views["all"]["current"] if r[:2] == [a, b]])
        self.assertEqual([r[2] for r in views["all"]["current"] if r[:2] == [b, a]], [8])


class Files(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(build.parse_date("14/08/93"), D(1993, 8, 14))
        self.assertEqual(build.parse_date("01/02/2026"), D(2026, 2, 1))

    def test_german_spellings_become_one_club(self):
        self.assertEqual(build.team("MGladbach"), build.team("M'gladbach"))
        self.assertEqual(build.team("Dusseldorf"), build.team("Fortuna Dusseldorf"))
        self.assertEqual(build.team("FSV Frankfurt"), build.team("Frankfurt FSV"))
        self.assertNotEqual(build.team("Leipzig"), build.team("RB Leipzig"))
        self.assertEqual(build.team("Preußen Münster"), build.team("Preussen Munster"))

    def test_a_short_finished_season_stops_the_build(self):
        with tempfile.TemporaryDirectory() as folder:
            raw = pathlib.Path(folder)
            header = "Div,Date,HomeTeam,AwayTeam,FTHG,FTAG\n"
            for div, (country, _, first) in build.DIVISIONS.items():
                for season in range(first, 1995):
                    row = f"{div},14/08/93,{country} A,{country} B,1,0\n"
                    (raw / build.file_name(div, season)).write_text(header + row)
            with self.assertRaisesRegex(ValueError, "incomplete"):
                build.load(raw, D(1995, 3, 1))

    def test_full_season_sizes(self):
        self.assertEqual(build.season_size("E0", 20), 380)
        self.assertEqual(build.season_size("D1", 18), 306)
        self.assertEqual(build.season_size("SC0", 10), 180)
        self.assertEqual(build.season_size("SC0", 12), 228)

    def test_download_rejects_a_page_that_is_not_results(self):
        with tempfile.TemporaryDirectory() as folder:
            page = pathlib.Path(folder) / "page.html"
            page.write_text("<html>Not found</html>")
            with self.assertRaises(ValueError):
                build.fetch(page.as_uri(), pathlib.Path(folder) / "out.csv")


if __name__ == "__main__":
    unittest.main()
