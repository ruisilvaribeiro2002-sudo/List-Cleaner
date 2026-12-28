"""Run with: python3 -m unittest -v"""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class CleanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def run_script(self, content, name="list.csv"):
        """Run clean.py on a copy in a temporary folder."""
        self.input = self.folder / name
        self.input.write_bytes(content)
        return subprocess.run(
            [sys.executable, str(HERE / "clean.py"), str(self.input)],
            capture_output=True,
            text=True,
        )

    def test_sample(self):
        original = (HERE / "sample-prospects.csv").read_bytes()
        result = self.run_script(original)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout, "40 rows in, 29 firms out, 3 firms to review\n"
        )
        self.assertEqual(self.input.read_bytes(), original)
        self.assertEqual(len(read_csv(self.input)), 40)

        firms = {row["firm"]: row for row in read_csv(self.folder / "clean.csv")}
        review = read_csv(self.folder / "review.csv")
        self.assertEqual(len(read_csv(self.folder / "clean.csv")), 29)
        self.assertEqual(
            {row["firm"]: row["reason"] for row in review},
            {
                "Dunmore Legal Ltd": "email missing",
                "Copperfield Law": "email missing",
                "Vale & Co LLP": "email domain (valeandpartners.example) "
                "differs from website (valeandcollp.example)",
            },
        )
        self.assertEqual(len(review), 3)
        for row in review:
            self.assertIn(row["firm"], firms)

        self.assertEqual(firms["Ivybridge Legal"]["week"], "2026-11-09")
        self.assertEqual(firms["Ivybridge Legal"]["signal"], "displacement")

    def test_latest_week_wins_when_it_comes_first(self):
        result = self.run_script(
            b"week,firm,email,website\n"
            b"2026-11-16,New,a@firm.example,HTTP://WWW.firm.example//\n"
            b"2026-11-02,Old,a@firm.example,firm.example\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = read_csv(self.folder / "clean.csv")
        self.assertEqual([row["firm"] for row in rows], ["New"])

    def test_blank_websites_are_not_merged(self):
        self.run_script(
            b"week,firm,email,website\n"
            b"2026-11-02,One,a@one.example,\n"
            b"2026-11-02,Two,a@two.example,\n"
        )
        self.assertEqual(len(read_csv(self.folder / "clean.csv")), 2)
        reasons = [row["reason"] for row in read_csv(self.folder / "review.csv")]
        self.assertEqual(reasons, ["website missing", "website missing"])

    def test_refuses_to_overwrite_its_input(self):
        content = b"week,firm,email,website\n2026-11-02,One,a@one.example,one.example\n"
        result = self.run_script(content, name="clean.csv")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.input.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
