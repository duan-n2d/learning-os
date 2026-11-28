"""Build self-hosted Andika woff2 files for learning-os (see docs/DESIGN.md, typography section).

Why: the Fontsource subsets of Andika drop θ (U+03B8, used in English IPA), so we subset
the original TTFs from github.com/google/fonts ourselves.

Usage (needs network once):
    python -m pip install fonttools brotli
    python scripts/build-fonts.py
Output: public/fonts/andika-{regular,bold,italic}.woff2
"""
import os, sys, tempfile, urllib.request
from fontTools import subset

BASE = "https://github.com/google/fonts/raw/main/ofl/andika/"
STYLES = {"regular": "Andika-Regular.ttf", "bold": "Andika-Bold.ttf", "italic": "Andika-Italic.ttf"}
# Latin + Latin-1 + Latin Ext-A/B (pinyin ǎ ǚ), IPA + spacing modifiers (ˈ ˌ ː), combining marks (ɛ̃),
# Greek θ, Vietnamese (U+1EA0–1EF9), general punctuation, currency, arrows not needed.
UNICODES = "U+0000-00FF,U+0100-024F,U+0250-02FF,U+0300-036F,U+0391-03C9,U+1D00-1DBF,U+1E00-1EFF,U+2000-206F,U+20AB,U+20AC,U+2122,U+2190-2193,U+2212,U+2713"

out_dir = os.path.join(os.path.dirname(__file__), "..", "public", "fonts")
os.makedirs(out_dir, exist_ok=True)
tmp = tempfile.mkdtemp()
for style, fname in STYLES.items():
    src = os.path.join(tmp, fname)
    urllib.request.urlretrieve(BASE + fname, src)
    dst = os.path.join(out_dir, f"andika-{style}.woff2")
    subset.main([src, f"--unicodes={UNICODES}", "--flavor=woff2", "--layout-features=*", f"--output-file={dst}"])
    print(dst, os.path.getsize(dst), "bytes")
