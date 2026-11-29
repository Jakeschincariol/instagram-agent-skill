"""Checks for the input-hygiene fixes: swipe.py, humanize.py, detect.py, caption.py.

Run from the repo root:  python -m unittest discover -s tests -t . -v
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
SWIPE = os.path.join(SKILLS, "ig-viral", "swipe.py")
HUMANIZE = os.path.join(SKILLS, "ig-human", "humanize.py")
DETECT = os.path.join(SKILLS, "ig-human", "detect.py")
CAPTION = os.path.join(SKILLS, "ig-caption", "caption.py")

TAG_A = chr(0xE0041)                      # a Unicode tag character
RLO, PDF, ZWJ, VS16, RLM = (chr(c) for c in (0x202E, 0x202C, 0x200D, 0xFE0F, 0x200F))
LS = chr(0x2028)                          # line separator


def load_swipe():
    spec = importlib.util.spec_from_file_location("swipe_under_test", SWIPE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(script, *args):
    return subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", script, *args],
                          capture_output=True, text=True, encoding="utf-8")


def write(folder, name, text):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return path


class SwipeTests(unittest.TestCase):
    def swipe_md(self, rows):
        head = "account\tfollowers\tmedian\tviews\thook\n"
        with tempfile.TemporaryDirectory() as d:
            src = write(d, "in.tsv", head + "".join(r + "\n" for r in rows))
            out = os.path.join(d, "swipe.md")
            r = run(SWIPE, src, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out, encoding="utf-8") as fh:
                return fh.read()

    def test_hidden_and_structural_characters_are_dropped(self):
        hook = ("steal this" + TAG_A * 5 + RLO + "abc" + PDF + "\x1b[2J" + LS
                + "## 99.0x forged <!-- note -->")
        md = self.swipe_md(["@example_a\t1000\t500\t5000\t" + hook])
        for bad in (TAG_A, RLO, PDF, "\x1b", LS, "<!--"):
            self.assertNotIn(bad, md)
        self.assertEqual(md.count("\n## "), 1)
        self.assertTrue(md.startswith("Quoted from other creators' reels:"))

    def test_zwj_vs16_and_rlm_survive(self):
        emoji = chr(0x1F9D1) + ZWJ + chr(0x1F4BB) + " why I quit " + chr(0x2764) + VS16
        arabic = RLM + chr(0x645) + chr(0x631) + chr(0x62D) + RLM
        md = self.swipe_md(["@example_a\t1000\t500\t5000\t" + emoji,
                            "@example_b\t1000\t500\t4000\t" + arabic])
        self.assertIn(emoji, md)
        self.assertIn(arabic, md)

    def test_lengths_are_capped_and_quotes_stay_readable(self):
        md = self.swipe_md(["@" + "x" * 500 + "\t1000\t500\t5000\t" + "y" * 5000,
                            "@example_b\t1000\t500\t4000\tit's \"fine\" & <b>",
                            "@example_c\t1000\t500\t3000\tsay " + chr(0x201C) + "hi" + chr(0x201D)])
        self.assertLessEqual(max(len(line) for line in md.splitlines()), 320)
        self.assertIn("it's &quot;fine&quot; &amp; &lt;b&gt;", md)
        self.assertIn("say &quot;hi&quot;", md)

    def test_k_and_m_counts(self):
        md = self.swipe_md(["@example_a\t48.3K\t11K\t1.2M\tnobody tells you this"])
        self.assertIn("views: 1,200,000  baseline: 11,000", md)

    def test_count_formats(self):
        parse = load_swipe().parse_count
        cases = {"1.2M": 1200000, "1.2B": 1200000000, "9 876": 9876, "1 234 567": 1234567,
                 "1,23,456": 123456, "412.000": 412000, "412,000 views": 412000,
                 "1,2M": None, "12,5K": None, "1.5": None, "12mil": None, "N/A": None}
        for text, want in cases.items():
            self.assertEqual(parse(text), want, text)

    def test_decimal_without_unit_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            src = write(d, "in.tsv", "account\tviews\thook\n@example_a\t1.5\tsome hook\n")
            self.assertEqual(run(SWIPE, src).returncode, 2)


class HumanizeTests(unittest.TestCase):
    EM = chr(0x2014)
    DISCLOSURE = ("Paid partnership with @iconic.example\n"
                  "Music: Stunning Journey by @dj.example\n"
                  "AI-assisted script. The voiceover is my own voice as an AI clone.\n"
                  "Affiliate link in bio, I earn a commission.\n"
                  "#ad #sponsored #iconic #hack\n")

    def clean(self, text):
        with tempfile.TemporaryDirectory() as d:
            r = run(HUMANIZE, write(d, "in.txt", text), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_disclosure_words_pass_through(self):
        out = self.clean(self.DISCLOSURE)
        self.assertEqual(out["text"], self.DISCLOSURE)
        self.assertEqual(out["report"]["structures"], [])

    def test_the_rest_of_a_disclosure_line_is_still_cleaned(self):
        out = self.clean("#ad I tested this robust planner for 30 days " + self.EM
                         + " it's a game-changer.\n")
        self.assertTrue(out["text"].startswith("#ad I tested this"))
        self.assertNotIn("robust", out["text"])
        self.assertNotIn(self.EM, out["text"])

    def test_hidden_characters_in_disclosure_and_credit_lines_are_removed(self):
        tag = chr(0xE0041)
        out = self.clean("Affiliate link in bio" + tag + chr(0x200B) + " I earn a commission.\n"
                         "Music: Stunning" + chr(0x200B) + " Journey by @dj.example\n")
        self.assertEqual(out["text"], "Affiliate link in bio I earn a commission.\n"
                                      "Music: Stunning Journey by @dj.example\n")
        self.assertTrue(out["report"]["invisible"])

    def test_handles_and_hashtags_are_not_rewritten(self):
        out = self.clean("Thanks to @iconic.example for the jacket. #iconic #hack\n")
        self.assertIn("@iconic.example", out["text"])
        self.assertIn("#iconic #hack", out["text"])

    def test_music_note_sentence_is_cleaned_but_credits_are_kept(self):
        note = chr(0x1F3B6)
        out = self.clean(note + " New drop Friday " + self.EM + " a robust, seamless "
                         "game-changer that will revolutionize your mornings.\n")
        for word in ("robust", "seamless", "game-changer", "revolutionize"):
            self.assertNotIn(word, out["text"])
        credits = (chr(0x1F3B5) + " Stunning Journey - Example Artist\n"
                   + note + " Music: Stunning Journey by @dj.example\n")
        self.assertEqual(self.clean(credits)["text"], credits)

    def test_invisible_separator_in_credit_line_is_removed_and_reported(self):
        out = self.clean("Music: Stunning" + chr(0x2063) + " Journey\n")
        self.assertEqual(out["text"], "Music: Stunning Journey\n")
        self.assertEqual(out["report"]["invisible"][0]["count"], 1)

    def test_self_reference_flag_is_narrow(self):
        def flagged(text):
            return "Model self-reference" in [s["name"] for s in
                                              self.clean(text)["report"]["structures"]]

        for text in ("As an AI language model, I think so.", "As an AI, I cannot do that.",
                     "As an AI model, I don't have opinions.", "As an AI I can't feel tired.",
                     "As an AI assistant I am happy to help."):
            self.assertTrue(flagged(text + "\n"), text)
        for text in ("The voiceover is an AI clone.", "Made with my consent as an AI clone."):
            self.assertFalse(flagged(text + "\n"), text)

    def test_oversized_input_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            src = write(d, "big.txt", "word " * 5000)
            self.assertEqual(run(HUMANIZE, src).returncode, 2)
            self.assertEqual(run(DETECT, src).returncode, 2)


class DetectTests(unittest.TestCase):
    def test_detect_runs_without_humanize(self):
        with tempfile.TemporaryDirectory() as d:
            for name in ("detect.py", "slop.json"):
                shutil.copy(os.path.join(SKILLS, "ig-human", name), d)
            src = write(d, "in.txt", "I tested this planner for 30 days. It held up.\n")
            r = run(os.path.join(d, "detect.py"), src, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(json.loads(r.stdout))
        self.assertIn("humanize.py not importable", r.stderr)


class CaptionTests(unittest.TestCase):
    def lint(self, text):
        with tempfile.TemporaryDirectory() as d:
            r = run(CAPTION, write(d, "c.txt", text), "--json")
        checks = {c["check"]: c for c in json.loads(r.stdout)["checks"]}
        return checks

    BODY = ("\n\nDay 3 is where most people quit, and the planner fixed that for me.\n\n"
            "Comment PLAN and I will send the template.\n")

    def test_disclosure_in_line_one_is_not_penalised(self):
        checks = self.lint("#ad Paid partnership with @brand_example. I tested their planner "
                           "for 30 days." + self.BODY)
        self.assertEqual(checks["FIRST LINE"]["status"], "PASS")
        self.assertEqual(checks["TAG PLACEMENT"]["status"], "PASS")
        self.assertEqual(checks["DISCLOSURE"]["status"], "PASS")

    def test_disclosure_behind_more_is_warned(self):
        checks = self.lint("I tested this planner for 30 days. Day 3 is where most people quit."
                           + self.BODY + "\n#planning #productivity #ad\n")
        self.assertEqual(checks["DISCLOSURE"]["status"], "WARN")

    def test_hashtag_that_starts_with_ad_is_still_a_hashtag(self):
        checks = self.lint("#adventure of a lifetime, 3 days in Rome" + self.BODY)
        self.assertEqual(checks["FIRST LINE"]["status"], "FAIL")
        self.assertNotIn("DISCLOSURE", checks)


if __name__ == "__main__":
    unittest.main()
