#!/usr/bin/env python3
"""Build a static hybrid font: Maple Mono Latin/punctuation + LXGW Mono CJK."""
from copy import deepcopy
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent

ROOT = Path(__file__).parent
MAPLE = ROOT / "build/MapleMono-Regular.ttf"
LXGW = ROOT / "build/LXGWWenKaiMono-Regular.ttf"
OUT = ROOT / "MapleWenKaiMono-Regular.ttf"
FAMILY = "Maple WenKai Mono"

base = TTFont(MAPLE)
donor = TTFont(LXGW)
base_glyf, donor_glyf = base["glyf"], donor["glyf"]
base_order = base.getGlyphOrder()
donor_order = donor.getGlyphOrder()
name_map = {n: "lwk_" + n for n in donor_order if n not in (".notdef", ".null", "nonmarkingreturn", "space")}

# Copy all donor glyphs needed for CJK codepoints, plus their composite dependencies.
def cmap_for(font):
    result = {}
    for table in font["cmap"].tables:
        if table.isUnicode():
            result.update(table.cmap)
    return result

base_cmap, donor_cmap = cmap_for(base), cmap_for(donor)
# CJK scripts and punctuation. Maple remains authoritative for ASCII/Latin,
# typographic dashes and other shared Western punctuation.
def is_cjk(cp):
    return (0x2E80 <= cp <= 0x2FFF or 0x3000 <= cp <= 0x30FF or
            0x3100 <= cp <= 0x31BF or 0x3200 <= cp <= 0x33FF or
            0x3400 <= cp <= 0x4DBF or 0x4E00 <= cp <= 0x9FFF or
            0xF900 <= cp <= 0xFAFF or 0xFE30 <= cp <= 0xFE4F or
            0xFF01 <= cp <= 0xFFEF or 0x20000 <= cp <= 0x2FA1F)
dash_union = {0x2010, 0x2011, 0x2012, 0x2013, 0x2014, 0x2015, 0x2212, 0x2E3A, 0x2E3B}
chosen = {cp: gn for cp, gn in donor_cmap.items()
          if (is_cjk(cp) or cp in dash_union) and cp not in base_cmap}
# For Chinese codepoints already present in Maple, prefer LXGW, except shared
# punctuation explicitly reserved for Maple's Latin style.
maple_first = set(range(0x2000, 0x2070)) | set(range(0x20A0, 0x2100))
for cp, gn in donor_cmap.items():
    if is_cjk(cp) and cp not in maple_first:
        chosen[cp] = gn

needed = set(chosen.values())
dash_glyphs = {gn for cp, gn in chosen.items() if cp in dash_union}
pending = list(needed)
while pending:
    gn = pending.pop()
    if gn not in donor_glyf:
        continue
    glyph = donor_glyf[gn]
    if glyph.isComposite():
        for comp in glyph.components:
            if comp.glyphName not in needed:
                needed.add(comp.glyphName)
                pending.append(comp.glyphName)

for gn in needed:
    if gn in (".notdef", ".null", "nonmarkingreturn", "space"):
        continue
    new_name = name_map.get(gn, "lwk_" + gn)
    glyph = deepcopy(donor_glyf[gn])
    if glyph.isComposite():
        for comp in glyph.components:
            comp.glyphName = name_map.get(comp.glyphName, comp.glyphName)
    base_glyf[new_name] = glyph
    advance, lsb = donor["hmtx"].metrics[gn]
    # Western dash characters use Maple's one-cell Latin advance, even when
    # the source dash glyph came from LXGW.
    if gn in dash_glyphs:
        advance = 600
    base["hmtx"].metrics[new_name] = (advance, lsb)
    if new_name not in base_order:
        base_order.append(new_name)

base.setGlyphOrder(base_order)
for table in base["cmap"].tables:
    if table.isUnicode():
        for cp, gn in chosen.items():
            if table.format == 4 and cp > 0xFFFF:
                continue
            table.cmap[cp] = name_map.get(gn, gn)

# Keep Maple's stylistic/layout tables, but update metadata and recalculate bounds.
name = base["name"]
for nid, value in {1:FAMILY, 2:"Regular", 3:"1.000;Hybrid;MapleWenKaiMono", 4:FAMILY+" Regular", 6:"MapleWenKaiMono-Regular", 16:FAMILY, 17:"Regular"}.items():
    name.setName(value, nid, 3, 1, 0x409)
    name.setName(value, nid, 1, 0, 0)
base["OS/2"].usWeightClass = 400
base["head"].fontRevision = 1.0
base["maxp"].numGlyphs = len(base_order)
base["hhea"].numberOfHMetrics = len(base_order)
base.recalcBBoxes = True
base.recalcTimestamp = False
base.save(OUT)
print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes), grafted {len(needed)} glyphs; mapped {len(chosen)} CJK codepoints")
