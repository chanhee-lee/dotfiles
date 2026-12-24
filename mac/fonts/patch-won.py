#!/usr/bin/env python3
"""Build "JetBrainsMono NF Won": JetBrainsMono Nerd Font with a ₩ (U+20A9) glyph added.

JetBrains Mono has no ₩, so macOS borrows a wider one from another font and Alacritty draws it
over the next character. This copies the ₩ from Maple Mono NF (same 1000-unit em and 600-unit
cell) into each JetBrains style and renames the family so it doesn't clash with the brew cask.

Both fonts come from the Brewfile casks (font-jetbrains-mono-nerd-font, font-maple-mono-nf), both
licensed under the SIL OFL 1.1, which allows modified copies under a new name.

Rebuild after either cask updates:
    uvx --from fonttools python ~/dotfiles/mac/fonts/patch-won.py
    (or any python with fonttools installed)
Then re-run the install step: ~/dotfiles/mac/bootstrap.sh --only=fonts
"""
import os
import sys

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

FONTS = os.path.expanduser("~/Library/Fonts")
OUT = os.path.dirname(os.path.abspath(__file__))
STYLES = ["Regular", "Bold", "Italic", "BoldItalic"]
WON = 0x20A9


def patch(style):
    src = TTFont(os.path.join(FONTS, f"MapleMono-NF-{style}.ttf"))
    dst = TTFont(os.path.join(FONTS, f"JetBrainsMonoNerdFont-{style}.ttf"))
    assert src["head"].unitsPerEm == dst["head"].unitsPerEm == 1000
    assert WON not in dst.getBestCmap(), "JetBrains already has ₩: patch no longer needed"

    # Draw Maple's ₩ into a plain TrueType glyph (components are flattened).
    pen = TTGlyphPen(None)
    src.getGlyphSet()[src.getBestCmap()[WON]].draw(pen)
    glyph = pen.glyph()
    dst["glyf"]["won"] = glyph  # also appends to the glyph order
    glyph.recalcBounds(dst["glyf"])
    width = dst["hmtx"][dst.getBestCmap()[ord("A")]][0]
    dst["hmtx"]["won"] = (width, glyph.xMin)
    for table in dst["cmap"].tables:
        if table.isUnicode():
            table.cmap[WON] = "won"

    # New family name so it installs next to the original without clashing.
    for rec in dst["name"].names:
        s = rec.toUnicode()
        s = s.replace("JetBrainsMonoNF-", "JetBrainsMonoNFWon-")
        s = s.replace("JetBrainsMono Nerd Font", "JetBrainsMono Nerd Font Won")
        s = s.replace("JetBrainsMono NF", "JetBrainsMono NF Won")
        rec.string = s

    out = os.path.join(OUT, f"JetBrainsMonoNFWon-{style}.ttf")
    dst.save(out)
    print(out)


if __name__ == "__main__":
    for style in sys.argv[1:] or STYLES:
        patch(style)
