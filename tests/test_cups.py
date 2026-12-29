import datetime as dt
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import build
import cups

D = dt.date


class Cups(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = pathlib.Path(folder.name) / "file"

    def test_club_names(self):
        self.assertEqual(cups.club("Arsenal FC", 2000), "Arsenal")
        self.assertEqual(cups.club("Queens Park Rangers", 2000), "QPR")
        self.assertEqual(cups.club("AFC Wimbledon", 2020), "AFC Wimbledon")
        self.assertEqual(cups.club("Milton Keynes Dons", 2003), "Wimbledon")
        self.assertEqual(cups.club("Chester City", 2009), "Chester")
        self.assertNotEqual(cups.club("Chester FC", 2014), "Chester")

    def test_shoot_outs_are_draws(self):
        self.assertEqual(cups.open_score("4-1 (1-3)"), (4, 1))
        self.assertEqual(cups.open_score("1-2 a.e.t. (1-1, 1-0)"), (1, 2))
        self.assertEqual(cups.open_score("3-5 pen. 2-2 a.e.t. (2-2, 0-0)"), (2, 2))
        self.assertEqual(cups.open_score("2-4 pen. (1-1, 0-0)"), (1, 1))

    def test_openfootball(self):
        self.path.write_text(
            "= English FA Cup 2019/20\n\n▪ Round 1\n  Fri Nov 8 2019\n"
            "    19:55  Dulwich Hamlet          v Carlisle United          1-4 (0-2)\n"
            "  Sat Jan 4 2020\n           Bury FC   v Arsenal FC   [cancelled]\n"
            "▪ Final\n  Sat Aug 1\n    17:30  Arsenal FC   v Chelsea FC   2-1 (1-1)\n", encoding="utf-8")
        self.assertEqual(list(cups.read_openfootball(self.path, 2019, {"Final"})), [
            (2019, D(2019, 11, 8), "Dulwich Hamlet", "Carlisle", 1, 4, False),
            (2019, D(2020, 8, 1), "Arsenal", "Chelsea", 2, 1, True)])

    def test_goals_file_uses_the_score_before_penalties(self):
        self.path.write_text(
            "GH,GA,game,date,season\n1,0,Everton FC vs. Fulham FC 4:3 i.E.,1999-10-01,1999-2000\n"
            "1,1,Everton FC vs. Fulham FC 4:3 i.E.,1999-10-01,1999-2000\n"
            "0,1,Everton FC vs. Reading FC 0:1,2000-02-27,1999-2000\n", encoding="utf-8")
        self.assertEqual(list(cups.read_goals(self.path, neutral_semis=False)), [
            (1999, D(1999, 10, 1), "Everton", "Fulham", 1, 1, False),
            (1999, D(2000, 2, 27), "Everton", "Reading", 0, 1, True)])

    def test_neutral_ground_is_neither_home_nor_away(self):
        matches = [build.Match(D(2000 + n, 1, 1), "A", "B", 0, 0) for n in range(3)]
        matches.append(build.Match(D(2004, 5, 1), "A", "B", 1, 0, neutral=True))
        names, views = build.summarise(matches)
        a_b = [names.index("A"), names.index("B")]
        self.assertFalse([r for r in views["all"]["current"] if r[:2] == a_b])
        self.assertEqual([r[2] for r in views["home"]["current"] if r[:2] == a_b], [3])


if __name__ == "__main__":
    unittest.main()
