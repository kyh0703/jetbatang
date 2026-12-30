"""일본어판에서 한자와 가나를 BIZ UDMincho 로 바꾼다."""
import pathops
from fontTools.misc.transform import Transform

from .kana import combining_kana
from .layout import Grid
from .outlines import glyph_path, outline, to_glyph
from .weight import embolden_ring, thin_copies, union_path

RANGES = [
    (0x3001, 0x303F),
    (0x3041, 0x30FF),
    (0x31F0, 0x31FF),
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xF900, 0xFAFF),
    (0xFF01, 0xFF9F),
    (0x20000, 0x3FFFF),
]
HALFWIDTH = range(0xFF61, 0xFFA0)

HANGUL_CENTER_OFFSET = -74

HANGUL_WEIGHT_CHANGE = {400: (12, 11), 700: (-23, -16)}
RETRY_REDUCTIONS = (0, 2, 4)
SMALLEST_STROKE_AREA = 400
CLEANUPS_AFTER_ROUNDING = 2


def replaced_characters(donor):
    return [cp for cp in sorted(donor.getBestCmap()) if any(first <= cp <= last for first, last in RANGES)]


def shifted(transform, dx):
    return Transform(*transform[:4], transform.dx + dx, transform.dy)


def without_fragments(path):
    kept = pathops.Path()
    pen = kept.getPen()
    for contour in path.contours:
        if not contour.clockwise or abs(contour.area) >= SMALLEST_STROKE_AREA:
            contour.draw(pen)
    return kept


def match_hangul_weight(glyph, change):
    """좁은 틈을 깎을 때 사본 사이가 빗살처럼 남지 않게 절반 거리에도 사본을 둔다."""
    for reduction in RETRY_REDUCTIONS:
        ex, ey = abs(change[0]) - reduction, abs(change[1]) - reduction
        ring = embolden_ring(ex, ey)
        if change[0] > 0:
            path = union_path(glyph, ring)
        else:
            path = thin_copies(glyph, sorted({*ring, *embolden_ring(ex / 2, ey / 2)}))
        if path is not None:
            matched = to_glyph(without_fragments(path))
            for _ in range(CLEANUPS_AFTER_ROUNDING):
                matched = to_glyph(without_fragments(pathops.simplify(glyph_path(matched), clockwise=True)))
            return matched
    return None


def add_japanese(merge, donor, options, max_err):
    """바꾼 글자 수를 준다. 굵기를 맞추지 못한 글자가 있으면 ValueError."""
    grid = Grid(merge.base, donor, options.scale, options.yshift + HANGUL_CENTER_OFFSET,
                options.shear_from_base, options.shear_pivot)
    change = HANGUL_WEIGHT_CHANGE[donor["OS/2"].usWeightClass]
    cmap, glyphs, hmtx = donor.getBestCmap(), donor.getGlyphSet(), donor["hmtx"]
    combining = combining_kana(glyphs, cmap, hmtx)
    characters = replaced_characters(donor)
    failed = []
    for cp in characters:
        if cp in combining:
            drawing, width, _ = combining[cp]
            transform, advance = shifted(grid.centered(width), -grid.wide), 0
        else:
            drawing, transform, advance = glyphs[cmap[cp]], grid.centered(hmtx[cmap[cp]][0]), grid.wide
            if cp in HALFWIDTH:
                transform, advance = shifted(transform, -grid.cell / 2), grid.cell
        glyph = outline(drawing, transform, max_err, reverse=False)
        if glyph.numberOfContours:
            glyph = match_hangul_weight(glyph, change)
            if glyph is None:
                failed.append(chr(cp))
                continue
        name = f"biz.u{cp:04X}"
        merge.put(name, glyph, advance)
        merge.added[cp] = name
    if failed:
        raise ValueError(f"한글 굵기에 맞추지 못한 글자가 있어요: {''.join(failed)}")
    return len(characters)
