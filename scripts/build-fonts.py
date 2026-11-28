"""Build the self-hosted "Vo Text" woff2 files for learning-os (see docs/DESIGN.md, typography section).

"Vo Text" is a subset of SIL's Andika. The Fontsource subsets of Andika drop θ (U+03B8, used in English IPA),
so we subset the original TTFs from github.com/google/fonts ourselves.

Andika is licensed under the SIL Open Font License 1.1 with the Reserved Font Names "Andika" and "SIL".
A subset is a modified version, so it must not carry those names: this script renames the font family
inside the files to "Vo Text". The license text ships next to the fonts in public/fonts/OFL-Andika.txt.

Usage (needs network once):
    python -m pip install fonttools brotli
    python scripts/build-fonts.py
Output: public/fonts/vo-text-{regular,bold,italic}.woff2
"""
import os, tempfile, urllib.request
from fontTools import subset
from fontTools.ttLib import TTFont

BASE = "https://github.com/google/fonts/raw/main/ofl/andika/"
STYLES = {
    "regular": ("Andika-Regular.ttf", "Regular"),
    "bold": ("Andika-Bold.ttf", "Bold"),
    "italic": ("Andika-Italic.ttf", "Italic"),
}
FAMILY = "Vo Text"
# Latin + Latin-1 + Latin Ext-A/B (pinyin ǎ ǚ), IPA + spacing modifiers (ˈ ˌ ː), combining marks (ɛ̃),
# Greek θ, Vietnamese (U+1EA0–1EF9), general punctuation, đồng and euro signs, a few arrows and ✓.
UNICODES = "U+0000-00FF,U+0100-024F,U+0250-02FF,U+0300-036F,U+0391-03C9,U+1D00-1DBF,U+1E00-1EFF,U+2000-206F,U+20AB,U+20AC,U+2122,U+2190-2193,U+2212,U+2713"


def rename(path: str, style: str) -> None:
    """Replace the reserved family name in the name table (IDs 1, 3, 4, 6, 16, 17)."""
    font = TTFont(path)
    ps_family = FAMILY.replace(" ", "")
    values = {
        1: FAMILY if style in ("Regular", "Bold", "Italic") else f"{FAMILY} {style}",
        3: f"{ps_family}-{style};learning-os subset of Andika",
        4: f"{FAMILY} {style}" if style != "Regular" else FAMILY,
        6: f"{ps_family}-{style}",
        16: FAMILY,
        17: style,
    }
    name = font["name"]
    for rec in list(name.names):
        if rec.nameID in values:
            name.setName(values[rec.nameID], rec.nameID, rec.platformID, rec.platEncID, rec.langID)
    font.save(path)


out_dir = os.path.join(os.path.dirname(__file__), "..", "public", "fonts")
os.makedirs(out_dir, exist_ok=True)
tmp = tempfile.mkdtemp()
for key, (fname, style) in STYLES.items():
    src = os.path.join(tmp, fname)
    urllib.request.urlretrieve(BASE + fname, src)
    dst = os.path.join(out_dir, f"vo-text-{key}.woff2")
    subset.main([src, f"--unicodes={UNICODES}", "--flavor=woff2", "--layout-features=*", f"--output-file={dst}"])
    rename(dst, style)
    print(dst, os.path.getsize(dst), "bytes")
