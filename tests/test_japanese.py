"""일본어판 회귀 검사. JAPANESE=1 ./build.sh 를 돌린 뒤에 돈다.

    JETBATANG_JP_FONTS=build/preview-fonts python3 -m unittest tests.test_japanese
"""
import os
import unittest
from pathlib import Path

import pathops
import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from jetbatang import scanline, weight
from tests.test_build import section

ROOT = Path(__file__).resolve().parent.parent
FONTS = (ROOT / os.environ.get("JETBATANG_JP_FONTS", "fonts-jp")).resolve()
BUILT = sorted(FONTS.glob("JetBatangJPNF-*.ttf"))
CELL = 600


def jisx0208(first, last):
    for lead in range(first, last):
        for trail in range(0xA1, 0xFF):
            try:
                yield bytes([lead, trail]).decode("euc_jp")
            except UnicodeDecodeError:
                pass


KANA = [*jisx0208(0xA4, 0xA6), "ー", "ゝ", "ゞ", "ヽ", "ヾ"]
KANJI = [*jisx0208(0xB0, 0xF5), "々", "〇"]


def ink(font, ch):
    glyphs = font.getGlyphSet()
    pen = BoundsPen(glyphs)
    glyphs[font.getBestCmap()[ord(ch)]].draw(pen)
    return pen.bounds


def area(font, ch):
    glyphs = font.getGlyphSet()
    pen = AreaPen(glyphs)
    glyphs[font.getBestCmap()[ord(ch)]].draw(pen)
    return pen.value


def outline(font, ch, transform=(1, 0, 0, 1, 0, 0)):
    glyphs = font.getGlyphSet()
    path = pathops.Path()
    glyphs[font.getBestCmap()[ord(ch)]].draw(TransformPen(path.getPen(glyphSet=glyphs), transform))
    return pathops.simplify(path, clockwise=True)


def painted(font, ch):
    return weight.ink(outline(font, ch))


def lost_strokes(before, after):
    lost = []
    for contour in before.contours:
        if not contour.clockwise:
            continue
        stroke = pathops.Path()
        contour.draw(stroke.getPen())
        original = weight.ink(pathops.op(stroke, before, pathops.PathOp.INTERSECTION, clockwise=True))
        remaining = weight.ink(pathops.op(stroke, after, pathops.PathOp.INTERSECTION, clockwise=True))
        if remaining < original * 0.25:
            lost.append(contour.bounds)
    return lost


def shape(path, text):
    face = hb.Face(hb.Blob.from_file_path(str(path)))
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(hb.Font(face), buffer)
    return ([info.codepoint for info in buffer.glyph_infos],
            sum(position.x_advance for position in buffer.glyph_positions))


@unittest.skipUnless(BUILT, f"{FONTS} 에 일본어판이 없어요. JAPANESE=1 ./build.sh 를 먼저 돌리세요")
class JapaneseEditionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.faces = [(path, TTFont(path)) for path in BUILT]

    @classmethod
    def tearDownClass(cls):
        for _, font in cls.faces:
            font.close()

    def test_draws_every_jis_x_0208_kana_and_kanji_in_two_cells(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                cmap = font.getBestCmap()
                wrong = [ch for ch in KANA + KANJI if ord(ch) not in cmap or font["hmtx"][cmap[ord(ch)]][0] != 2 * CELL]
                self.assertEqual(wrong, [])

    def test_kanji_stay_inside_the_line(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                os2 = font["OS/2"]
                tall = [ch for ch in KANJI
                        if ink(font, ch)[1] < -os2.usWinDescent or ink(font, ch)[3] > os2.usWinAscent]
                self.assertEqual(tall, [])

    def test_halfwidth_katakana_take_one_cell(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                cmap = font.getBestCmap()
                wrong = [chr(cp) for cp in range(0xFF61, 0xFFA0) if cp not in cmap or font["hmtx"][cmap[cp]][0] != CELL]
                self.assertEqual(wrong, [])

    def test_kanji_and_kana_wind_like_latin(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                latin = area(font, "H")
                for ch in "一口鬱あヴパ、！ｱ":
                    self.assertGreater(area(font, ch) * latin, 0, ch)

    def test_kanji_strokes_are_as_thick_as_hangul_strokes(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                cmap, glyphs = font.getBestCmap(), font.getGlyphSet()

                def thickness(ch, at, swap):
                    name = cmap[ord(ch)]
                    x0, y0, x1, y1 = ink(font, ch)
                    low, high = (x0, x1) if swap else (y0, y1)
                    start, end = section(glyphs, name, low + (high - low) * at, swap)[0]
                    return end - start

                self.assertAlmostEqual(thickness("十", 0.3, False), thickness("ㅣ", 0.5, False), delta=6)
                self.assertAlmostEqual(thickness("一", 0.3, True), thickness("ㅡ", 0.4, True), delta=6)

    def test_no_character_is_skipped_or_ruined_by_reweighing(self):
        changes = {"Regular": (1.05, 1.45), "Bold": (0.60, 0.95)}
        for path, font in self.faces:
            suffix = path.stem.split("-")[1]
            if suffix.endswith("Italic"):
                continue
            source = ROOT / "build" / f"BIZUDMincho-{suffix}.ttf"
            if not source.exists():
                self.skipTest(f"{source.name} 가 없어요")
            with self.subTest(font=path.stem), TTFont(source) as original:
                scale = 1000 / original["head"].unitsPerEm
                low, high = changes[suffix]
                ratios = {ch: painted(font, ch) / painted(original, ch) / scale ** 2 for ch in KANA + KANJI}
                self.assertEqual({ch: round(ratio, 2) for ch, ratio in ratios.items() if not low < ratio < high}, {})

    def test_reweighing_leaves_no_fragments_between_strokes(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                torn = [ch for ch in KANA + KANJI
                        if any(contour.clockwise and scanline.SPECK <= abs(contour.area) < 400
                               for contour in outline(font, ch).contours)]
                self.assertEqual(torn, [])

    def test_reweighing_keeps_every_separate_stroke(self):
        for path, font in self.faces:
            suffix = path.stem.split("-")[1]
            if suffix.endswith("Italic"):
                continue
            source = ROOT / "build" / f"BIZUDMincho-{suffix}.ttf"
            if not source.exists():
                self.skipTest(f"{source.name} 가 없어요")
            with self.subTest(font=path.stem), TTFont(source) as original:
                scale = 1000 / original["head"].unitsPerEm
                self.assertEqual([ch for ch in KANA + KANJI
                                  if lost_strokes(outline(original, ch, (scale, 0, 0, scale, 100, -14)),
                                                  outline(font, ch))], [])

    def test_kanji_sit_on_the_center_line_of_hangul(self):
        def middle(font, text):
            return sum(ink(font, ch)[1] + ink(font, ch)[3] for ch in text) / 2 / len(text)

        for path, font in self.faces:
            with self.subTest(font=path.stem):
                hangul = middle(font, [chr(cp) for cp in range(0xAC00, 0xD7A4, 97)])
                self.assertAlmostEqual(middle(font, KANJI[::50]), hangul, delta=12)

    def test_decomposed_kana_shape_like_composed_kana(self):
        for path, _ in self.faces:
            with self.subTest(font=path.stem):
                for composed, decomposed in (("が", "か\u3099"), ("パ", "ハ\u309A"), ("ヴ", "ウ\u3099"), ("ゞ", "ゝ\u3099")):
                    self.assertEqual(shape(path, decomposed), shape(path, composed))
                    self.assertEqual(shape(path, composed)[1], 2 * CELL)

    def test_combining_marks_sit_on_the_upper_right_of_the_previous_kana(self):
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                for mark in "\u3099\u309A":
                    self.assertEqual(font["hmtx"][font.getBestCmap()[ord(mark)]][0], 0)
                    x0, y0, x1, _ = ink(font, mark)
                    self.assertGreater(x0, -CELL)
                    self.assertLess(x1, 0 if font["post"].italicAngle == 0 else 100)
                    self.assertGreater(y0, 400)

    def test_installs_beside_the_basic_edition_as_a_japanese_font(self):
        styles = {"Regular": "Regular", "Italic": "Italic", "Bold": "Bold", "BoldItalic": "Bold Italic"}
        for path, font in self.faces:
            with self.subTest(font=path.stem):
                suffix = path.stem.split("-")[1]
                name = font["name"].getDebugName
                self.assertEqual((name(1), name(2), name(6)),
                                 ("JetBatang JP NF", styles[suffix], f"JetBatangJPNF-{suffix}"))
                self.assertIn("BIZ UDMincho", name(0))
                self.assertTrue(font["OS/2"].ulCodePageRange1 & (1 << 17))


if __name__ == "__main__":
    unittest.main()
