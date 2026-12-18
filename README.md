# Ask Yi Hexagram Icons

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25368709.svg)](https://doi.org/10.5281/zenodo.25368709) [![npm](https://img.shields.io/npm/v/ask-yi-hexagram-icons)](https://www.npmjs.com/package/ask-yi-hexagram-icons)

All 64 I Ching hexagrams, the 8 trigrams, and the yin/yang monograms and digrams, drawn two ways, plus a web font, **Ask Yi Brush**, that renders the same characters as text.

- **Brush**: the dry-brush stroke used on [askyi.app](https://askyi.app/), single ink colour `#271C0C`.
- **Line**: a clean 24 × 24 icon on the pixel grid, using `currentColor` only.
- **Ask Yi Brush font**: TTF + WOFF2 covering U+4DC0–4DFF, U+2630–2637 and U+268A–268F.

Browse, copy and download every icon at **[askyi.app/i-ching-hexagram-icons](https://askyi.app/i-ching-hexagram-icons/)**, or open `index.html` for the full specimen.

## Reading order

Lines are counted **from the bottom up**: line 1 is the lowest line. Every glyph follows the Unicode code chart and the hexagram pages on askyi.app. `glyphs.json` lists each code point with its lines bottom-up (`1` = yang, solid; `0` = yin, broken).

## Files

```
svg/brush/   78 brush icons   viewBox 0 0 960 960, fill #271C0C, each under 8 KB
svg/line/    78 line icons    viewBox 0 0 24 24, fill currentColor
font/        AskYiBrush-Regular.ttf, AskYiBrush-Regular.woff2, OFL.txt
glyphs.json  code point → file name → lines (bottom-up)
index.html   specimen page
build/       build scripts and the source stroke
licenses/    CC-BY-4.0.txt
```

File names:

| Range | Files |
|---|---|
| U+4DC0–4DFF | `hexagram-01.svg` … `hexagram-64.svg` (King Wen order) |
| U+2630–2637 | `trigram-heaven`, `-lake`, `-fire`, `-thunder`, `-wind`, `-water`, `-mountain`, `-earth` |
| U+268A–268F | `monogram-yang`, `monogram-yin`, `digram-greater-yang`, `digram-lesser-yin`, `digram-lesser-yang`, `digram-greater-yin` |

## Install

```
npm install ask-yi-hexagram-icons
```

Or download the ZIP from the [latest release](https://github.com/manpoai/ask-yi-hexagram-icons/releases/latest).

## Cite

manpo (2026). *Ask Yi Hexagram Icons and the Ask Yi Brush font*. Zenodo. https://doi.org/10.5281/zenodo.25368709

## Usage

Line icons take the surrounding text colour when inlined:

```html
<button style="color:#271C0C">
  <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><!-- paste svg/line/hexagram-01.svg --></svg>
  Hexagram 1
</button>
```

The font only needs to cover the hexagram characters. `unicode-range` keeps it from touching the rest of your text:

```css
@font-face {
  font-family: "Ask Yi Brush";
  src: url(font/AskYiBrush-Regular.woff2) format("woff2");
  unicode-range: U+2630-2637, U+268A-268F, U+4DC0-4DFF;
  font-display: swap;
}
body { font-family: "Ask Yi Brush", Georgia, serif; }
```

Then write the characters directly: `The Creative ䷀ doubles Heaven ☰.`

In the font, the hexagrams use a separate text design: thinner lines, wider spacing, and the full body height from descender to ascender, so the six lines stay countable at 16–18 px. Trigrams, monograms and digrams sit at cap height.

## Attribution

Please credit:

> Ask Yi Hexagram Icons by manpo, askyi.app

## Licenses

- Icons (`svg/`, `glyphs.json`, the source stroke): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), see `licenses/CC-BY-4.0.txt`
- Font (`font/`): [SIL Open Font License 1.1](https://openfontlicense.org), no Reserved Font Name, see `font/OFL.txt`
- Build scripts (`build/*.py`): MIT

See `LICENSE.txt` for details.

## Rebuilding

```sh
pip install fonttools brotli skia-pathops svgpathtools shapely
python build/build.py     # svg/, font/, glyphs.json
python build/preview.py   # index.html
```

---

### 中文说明

全部 64 卦、八卦、爻与四象，每个都有两种画法：笔触版（askyi.app 的干笔风格）和线面版（24 × 24、currentColor）。另附 Ask Yi Brush 字体，可以直接把卦符当文字用。卦象一律自下而上读，第 1 爻在最下面。

图标以 CC BY 4.0 授权，字体以 SIL OFL 1.1 授权（不设保留字体名）。使用时请署名：**Ask Yi Hexagram Icons by manpo, askyi.app**。
