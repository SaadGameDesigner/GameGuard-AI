import unittest

from src.preprocessor import preprocess


class PreprocessorTests(unittest.TestCase):
    def test_abbreviations(self):
        self.assertEqual(preprocess("GG! wp glhf afk brb nt ggwp")[0],
                         "good game! well played good luck have fun away from keyboard "
                         "be right back nice try good game well played")

    def test_boundaries_and_context(self):
        for text in ("egg waypoint rent brb2 my_gg", "noob camper rush clutch carry",
                     "It's not your fault! 👩‍💻", "1v1, 2v2, round 3."):
            self.assertEqual(preprocess(text), (text, []))
        self.assertEqual(preprocess("GG EZ 10-2")[0], "good game EZ 10-2")

    def test_unicode_formatting_and_whitespace(self):
        self.assertEqual(preprocess("  cafe\u0301\tst\u200b0pid \n"),
                         ("café stupid", ["Unicode NFC", "invisible formatting",
                                          "whitespace", "number substitution"]))

    def test_recognized_spellings_only(self):
        for spelling in ("st*pid", "st0pid", "stuuuuupid"):
            self.assertEqual(preprocess(spelling)[0], "stupid")
        for spelling in ("1diot", "i   d i o t"):
            self.assertEqual(preprocess(spelling)[0], "idiot")
        self.assertEqual(preprocess("soooo good, st0p!"), ("soooo good, st0p!", []))

    def test_empty(self):
        for value in (None, "", "  ", "\u200b"):
            with self.assertRaises(ValueError):
                preprocess(value)
