"""Regression tests for hookscore.py.  Run: python3 -m unittest discover -s tests -v"""

import json
import pathlib
import subprocess
import sys
import unicodedata
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REEL = ROOT / "skills" / "ig-reel"
sys.path.insert(0, str(REEL))

import hookscore            # noqa: E402
import hookscore_tr as tr   # noqa: E402

BASELINE = json.loads((ROOT / "tests" / "fixtures" / "english_baseline.json")
                      .read_text(encoding="utf-8"))

# Each row is one sentence written different ways. All must score identically.
EQUIVALENT = {
    "abdullah": ["Bu hata bana 5000 dolara mal oldu.",
                 "Bu hata bana beş bin dolara mal oldu.",
                 "Bu hata bana 5.000 dolara mal oldu.",
                 "Bu hata bana 5 bin dolara mal oldu.",
                 "Bu hata bana $5000'a mal oldu.",
                 "Bu hata bana 5000$'a mal oldu."],
    "percent": ["Yüzde elli zam yaptık.", "%50 zam yaptık.",
                "50% zam yaptık.", "yüzde 50 zam yaptık."],
    "millions": ["İki buçuk milyon lira kaybettim.", "2,5 milyon TL kaybettim.",
                 "2.500.000 ₺ kaybettim.", "₺2.500.000 kaybettim.",
                 "İKİ VİRGÜL BEŞ MİLYON LİRA kaybettim."],
    "suffix": ["On iki bin beş yüz TL'lik hata.", "12.500 liralık hata.",
               "12500 TL'lik hata."],
    "no currency": ["Beş bin müşteri kaybettik.", "5000 müşteri kaybettik.",
                    "5.000 müşteri kaybettik."],
    "long line": ["Bu ay yirmi beş bin dört yüz lirayı yanlış bir reklam yüzünden kaybettim.",
                  "Bu ay 25.400 lirayı yanlış bir reklam yüzünden kaybettim."],
}


def spell(n):
    """Independent Turkish speller, so the parser is not testing itself."""
    ones = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
    tens = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş",
            "seksen", "doksan"]
    if n >= 1000000:
        return f"{spell(n // 1000000)} milyon {spell(n % 1000000)}".strip()
    if n >= 1000:
        head = "" if n // 1000 == 1 else spell(n // 1000)
        return f"{head} bin {spell(n % 1000)}".strip()
    hundred = "" if n < 100 else ("yüz" if n // 100 == 1 else f"{ones[n // 100]} yüz")
    return " ".join(w for w in (hundred, tens[n % 100 // 10], ones[n % 10]) if w)


def numbers(text):
    return [t["text"] for t in tr.parse(text)[0] if t["kind"] == "number"]


def snapshot(text, **kw):
    results, overall, verdict, flags = hookscore.run(text, **kw)
    return {"hook": text, "checks": {k: list(v) for k, v in results.items()},
            "overall": overall, "verdict": verdict, "flags": flags}


class English(unittest.TestCase):
    def test_output_identical_to_original_code(self):
        for expected in BASELINE:
            with self.subTest(expected["hook"]):
                self.assertFalse(tr.is_turkish(expected["hook"]))
                self.assertEqual(snapshot(expected["hook"]), expected)

    def test_equivalent_pair(self):
        for text in ("This mistake cost me 5000 dollars.",
                     "This mistake cost me five thousand dollars."):
            self.assertEqual(round(hookscore.run(text)[1], 1), 84.4, text)


class Turkish(unittest.TestCase):
    def test_equivalent_forms_score_the_same(self):
        for name, group in EQUIVALENT.items():
            first = hookscore.run(group[0])
            for text in group:
                with self.subTest(group=name, text=text):
                    self.assertTrue(tr.is_turkish(text))
                    results, overall, verdict, flags = hookscore.run(text)
                    self.assertEqual({k: v[0] for k, v in results.items()},
                                     {k: v[0] for k, v in first[0].items()})
                    self.assertEqual((overall, verdict, flags), first[1:])

    def test_spelled_and_digits_match_over_a_range(self):
        values = [*range(2, 1200, 7), 2026, 5000, 12500, 25400, 100000,
                  750000, 1000000, 3000000, 1250000]
        for n in values:
            digits = f"Bu reklamda {n} lira kaybettim."
            words = f"Bu reklamda {spell(n)} lira kaybettim."
            with self.subTest(n):
                self.assertEqual(numbers(words), [str(n)])
                self.assertEqual(hookscore.run(words)[1:], hookscore.run(digits)[1:])
                self.assertEqual(tr.spoken_length(n), len(spell(n).split()))

    def test_odd_input_does_not_crash(self):
        for text in ("", "%", "$", "₺", "yüzde", "virgül", "5 virgül", "yarım",
                     "... !!!", "$ %", "yüzde %", "5.000.", "TL"):
            with self.subTest(text):
                hookscore.run(text, lang="tr")
                hookscore.run(text)

    def test_number_values(self):
        cases = {"on iki bin beş yüz lira": ["12500"], "bir milyon": ["1000000"],
                 "yarım milyon": ["500000"], "altı ay": ["6"], "yedi gün": ["7"],
                 "bin lira": ["1000"], "yüz kişi": ["100"], "bir dolar": ["1"],
                 "beş altı kişi": ["5", "6"], "beşte": ["5te"],
                 "sıfır virgül sıfır beş": ["0,05"], "5k takipçi": ["5000"]}
        for text, expected in cases.items():
            with self.subTest(text):
                self.assertEqual(numbers(text), expected)

    def test_words_that_only_look_like_numbers(self):
        for text in ("Yüzüme bak.", "Arabaya bin.", "Paramı yedi.", "Masanın altında.",
                     "Bunu ona sor, onu bana ver.", "Bir gün anlarsın.", "Bir hata yaptım.",
                     "Güler bir yüz ifadesi.", "Altın aldım.", "Sıfırdan başladım.",
                     "Milyoner olmak.", "GPT-4 ve B2B"):
            with self.subTest(text):
                self.assertEqual(numbers(text), [])

    def test_spoken_length(self):
        cases = {5000: 2, 1000: 1, 1_000_000: 2, 2_500_000: 3, 12500: 5,
                 0.5: 1, 2.5: 2, 0: 1, 2026: 4}
        for value, expected in cases.items():
            self.assertEqual(tr.spoken_length(value), expected, value)

    def test_turkish_letters_do_not_split_words(self):
        line = "Şirketiniz için çığır açan ölçüm."
        self.assertEqual(tr.analyse(line)["words"], 5)
        nfd = unicodedata.normalize("NFD", line)
        self.assertEqual(tr.analyse(nfd)["words"], 5)

    def test_openers_and_dealbreakers(self):
        for text in ("Merhaba arkadaşlar, yeni bir şey var.",
                     "Kaydırmayı bırak ve bunu izle.",
                     "Bu videoda size yöntemi anlatacağım."):
            with self.subTest(text):
                self.assertTrue(hookscore.run(text)[3])
        self.assertEqual(tr.analyse("Bugün bunu öğrendim.")["opener"], "bugün")
        self.assertIsNone(tr.analyse("Sonunda bunu öğrendim.")["opener"])
        self.assertEqual(hookscore.run("Kaydırma yorgunluğu gerçek bir sorun.")[3], [])

    def test_address(self):
        cases = {"Teklifin neden reddediliyor, biliyor musun?": 100,
                 "Bunu yanlış yapıyorsunuz.": 100, "Bu ayarı hemen kapat, sonra kaydet.": 90,
                 "Bu hata bana pahalıya patladı.": 70, "Şirketler para kaybediyor.": 35}
        for text, expected in cases.items():
            with self.subTest(text):
                self.assertEqual(hookscore.run(text, lang="tr")[0]["ADDRESS"][0], expected)

    def test_no_stake_no_boost(self):
        results = hookscore.run("Bu dosya beş bin satır.", lang="tr")[0]
        self.assertEqual(results["STAKES"][0], 20)


class Cli(unittest.TestCase):
    def score(self, *args):
        out = subprocess.run(
            [sys.executable, "-X", "utf8", str(REEL / "hookscore.py"), "--json", *args],
            capture_output=True, text=True, encoding="utf-8")
        return json.loads(out.stdout)["score"]

    def test_abdullah_lines_and_lang_flag(self):
        for text in EQUIVALENT["abdullah"][:2]:
            self.assertEqual(self.score("--hook", text), 84.4)
        self.assertEqual(self.score("--lang", "en", "--hook", EQUIVALENT["abdullah"][1]), 30.0)


if __name__ == "__main__":
    unittest.main()
