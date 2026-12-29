import datetime as dt
import io
import pathlib
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build
import clubs
import fetch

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
            matches.append(build.Match(D(year, 1, 1), "A", "B", 0, 0))
            matches.append(build.Match(D(year, 2, 1), "B", "A", 0, 1))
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
        self.assertEqual(clubs.team("MGladbach"), clubs.team("M'gladbach"))
        self.assertEqual(clubs.team("Dusseldorf"), clubs.team("Fortuna Dusseldorf"))
        self.assertEqual(clubs.team("FSV Frankfurt"), clubs.team("Frankfurt FSV"))
        self.assertNotEqual(clubs.team("Leipzig"), clubs.team("RB Leipzig"))
        self.assertEqual(clubs.team("Preußen Münster"), clubs.team("Preussen Munster"))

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


class Downloads(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.out = self.folder / "out.csv"

    def respond(self, *answers):
        """Each request gets the next answer: a body, or an error to raise."""
        answers = [io.BytesIO(a) if isinstance(a, bytes) else a for a in answers]
        patch = mock.patch("urllib.request.urlopen", side_effect=answers)
        self.addCleanup(patch.stop)
        return patch.start()

    def test_a_page_that_is_not_results_is_not_saved(self):
        self.respond(b"<html>Not found</html>")
        with self.assertRaises(ValueError):
            fetch.save("https://example.org/a.csv", self.out, build.is_results)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_a_dropped_connection_is_tried_again(self):
        self.respond(ConnectionResetError(), b"Div,Date\n")
        fetch.save("https://example.org/a.csv", self.out, build.is_results, wait=0)
        self.assertEqual(self.out.read_bytes(), b"Div,Date\n")
        self.assertEqual(list(self.folder.iterdir()), [self.out])

    def test_a_missing_file_is_not_tried_again(self):
        urlopen = self.respond(urllib.error.HTTPError("https://example.org/a.csv", 404, "Not Found", {}, None))
        with self.assertRaises(OSError):
            fetch.save("https://example.org/a.csv", self.out, wait=0)
        self.assertEqual(urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
