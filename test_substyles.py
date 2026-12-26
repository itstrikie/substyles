import unittest

import substyles

STYLE = {"description": "d", "author": "a", "font": "Inter", "size": 60, "bold": True, "color": "#112233",
         "outline_color": "#00000080", "outline": 3, "shadow_color": "#000000", "shadow": 0, "box": False,
         "margin": 60}
ASS = """[Script Info]
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Arial,40,&H0,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1
Style: Main Top,Arial,40,&H0,&H0,&H0,&H0,0,-1,0,0,100,100,0,0,1,2,0,8,10,10,10,1
Style: Sign,Impact,30,&H0,&H0,&H0,&H0,0,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:02.00,Main,,0,0,0,,Hello, you
Dialogue: 0,0:00:01.00,0:00:02.00,Sign,,0,0,0,,{\\pos(1,2)}SHOP
Dialogue: 0,0:00:01.00,0:00:02.00,Sign,,0,0,0,,{\\pos(1,2)}SHOP
"""


class Test(unittest.TestCase):
    def test_all_styles_are_valid(self):
        for path in substyles.STYLES_DIR.iterdir():
            with self.subTest(path.name):
                self.assertEqual(path.suffix, ".json")
                substyles.load_style(path)

    def test_color(self):
        self.assertEqual(substyles.ass_color("#112233"), "&H00332211")
        self.assertEqual(substyles.ass_color("#11223300"), "&HFF332211")

    def test_restyles_dialogue_and_keeps_signs(self):
        before, after = ASS.split("\n"), substyles.restyle(ASS, STYLE).split("\n")
        self.assertIn("ScaledBorderAndShadow: yes", after)
        self.assertIn("Style: Main,Inter,40,&H00332211,&H0,&H7F000000,&H00000000,-1,0,0,0,"
                      "100,100,0,0,1,2,0,2,10,10,40,1", after)
        top = next(line for line in after if line.startswith("Style: Main Top,Inter")).split(",")
        self.assertEqual((top[8], top[18]), ("-1", "8"))  # still italic, still at the top
        self.assertEqual([x for x in before if "Sign" in x or "Dialogue" in x],
                         [x for x in after if "Sign" in x or "Dialogue" in x])

    def test_srt(self):
        ass = substyles.srt_to_ass("1\n00:00:01,500 --> 00:00:02,000\n<i>Hi</i>\nyou\n\n"
                                   "2\n00:00:03,000 --> 00:00:04,000\n\n"
                                   "3\n01:00:05,000 --> 01:00:06,000\n42\n")
        self.assertIn("0:00:01.50,0:00:02.00,Default,,0,0,0,,{\\i1}Hi{\\i0}\\Nyou\n", ass)
        self.assertIn("1:00:05.00,1:00:06.00,Default,,0,0,0,,42\n", ass)
        self.assertEqual(ass.count("Dialogue:"), 3)
        substyles.restyle(ass, STYLE)

    def test_not_subtitles(self):
        self.assertRaises(ValueError, substyles.restyle, "hello", STYLE)
        self.assertRaises(ValueError, substyles.srt_to_ass, "hello")


if __name__ == "__main__":
    unittest.main()
