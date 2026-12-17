"""Regenerate the common PDF fonts with fonttools==4.69.1 (run in this directory)."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

# GB 2312 symbols and level-one ideographs, plus Latin, typography and fullwidth forms.
chars = {ord(c) for row in range(0xA1, 0xD8) for col in range(0xA1, 0xFF)
         for c in bytes([row, col]).decode('gb2312', errors='ignore')}
for lo, hi in [(32, 0x250), (0x2000, 0x2070), (0x3000, 0x3040), (0xFF01, 0xFFEF)]:
    chars.update(range(lo, hi))
coverage = set()
for weight in ('regular', 'bold'):
    font = TTFont(weight + '.ttf', recalcTimestamp=False)
    options = subset.Options()
    options.hinting = False
    options.layout_features = ['kern', 'liga', 'locl', 'mark', 'mkmk']
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=chars)
    sub.subset(font)
    font.flavor = 'woff'
    path = weight + '-common.woff'
    font.save(path)
    cmap = set(TTFont(path).getBestCmap())
    assert len(cmap) > 4000 and cmap <= set(TTFont(weight+".ttf").getBestCmap())
    coverage.update(set(TTFont(weight+'.ttf').getBestCmap()) - cmap)
    print(weight, len(cmap), Path(path).stat().st_size)
# Only fall back for characters the original fonts can actually render.
ranges = []
for cp in sorted(coverage):
    if ranges and ranges[-1][1] + 1 == cp:
        ranges[-1][1] = cp
    else:
        ranges.append([cp, cp])
import json
Path('extended.json').write_text(json.dumps(ranges, separators=(',', ':'))+'\n')
