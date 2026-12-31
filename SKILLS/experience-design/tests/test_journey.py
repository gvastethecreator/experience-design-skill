"""What must never break. Run: python -m unittest discover -s tests"""
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import journey  # noqa: E402

HEAD = "---\ntitle: T\nlang: es\n---\nDo it.\n"
PATH = "# path Today\n## One | ok\nGuess: g\n```sketch\n[Go]\n```\n"
TEST = "# test\nBetter: b | 1/12 | 40%\nWorse: w | 10%\nIntent: i\n"


class JourneyTests(unittest.TestCase):
    def build(self, text):
        head, answer, parts, test, checks = journey.read(text)
        return journey.page(head, answer, parts, test), checks

    def test_the_example_of_the_guide_builds_without_checks(self):
        text = (ROOT / "references" / "page.md").read_text(encoding="utf-8")
        page, checks = self.build(re.search(r"````text\n(.*?)````", text, re.S)[1])
        self.assertEqual(checks, [])
        self.assertEqual(page.count('class="path"'), 2)

    def test_text_cannot_become_markup(self):
        bad = "<img src=x onerror=alert(1)>"
        page, _ = self.build(HEAD + PATH.replace("One", bad).replace("[Go]", "- " + bad) + TEST.replace("b |", bad + " |"))
        self.assertNotIn("<img", page)

    def test_a_change_needs_a_test_and_a_test_needs_a_harm(self):
        _, checks = self.build(HEAD + PATH + PATH)
        self.assertTrue(any("# test" in c for c in checks))
        for missing in ("Worse: w | 10%\n", "Intent: i\n"):
            with self.subTest(missing), self.assertRaises(journey.Stop):
                self.build(HEAD + TEST.replace(missing, ""))

    def test_errors_name_the_problem(self):
        for text in ("x", HEAD, HEAD + "# path A\n## One | great\n", HEAD + "## One | ok\n", HEAD + PATH.replace("\n```\n", "\n"), HEAD + TEST.replace("40%", "a lot"), HEAD + TEST.replace("1/12", "12/1")):
            with self.subTest(text[-20:]), self.assertRaises(journey.Stop):
                self.build(text)

    def test_every_principle_names_known_sources(self):
        load = lambda name, key: json.loads((ROOT / "assets" / name).read_text(encoding="utf-8"))[key]
        known = {s["id"] for s in load("sources.json", "sources")}
        for card in load("principles.json", "principles"):
            self.assertTrue(set(card["sources"]) <= known, card["id"])


if __name__ == "__main__":
    unittest.main()
