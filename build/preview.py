#!/usr/bin/env python3
"""Write index.html, the specimen page for all 78 glyphs. Run after build.py."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build import GLYPHS, ROOT, line_svg

HEX_ZH = ("乾 坤 屯 蒙 需 讼 师 比 小畜 履 泰 否 同人 大有 谦 豫 随 蛊 临 观 噬嗑 贲 剥 复 无妄 大畜 颐 大过 坎 离 "
          "咸 恒 遯 大壮 晋 明夷 家人 睽 蹇 解 损 益 夬 姤 萃 升 困 井 革 鼎 震 艮 渐 归妹 丰 旅 巽 兑 涣 节 中孚 小过 既济 未济").split()
TRI_ZH = {'heaven': '乾', 'lake': '兑', 'fire': '离', 'thunder': '震', 'wind': '巽', 'water': '坎', 'mountain': '艮', 'earth': '坤'}
MONO_ZH = {'monogram-yang': '阳爻', 'monogram-yin': '阴爻', 'digram-greater-yang': '太阳',
           'digram-lesser-yin': '少阴', 'digram-lesser-yang': '少阳', 'digram-greater-yin': '太阴'}

def label(cp, slug):
    if slug.startswith('trigram-'):
        return TRI_ZH[slug[8:]], slug[8:].capitalize()
    if slug.startswith('hexagram-'):
        n = int(slug[9:]); return HEX_ZH[n - 1], str(n)
    return MONO_ZH[slug], slug.split('-', 1)[1].replace('-', ' ')

TRI = [g for g in GLYPHS if g[1].startswith('trigram')]
HEX = [g for g in GLYPHS if g[1].startswith('hexagram')]
MON = [g for g in GLYPHS if g[1].startswith(('monogram', 'digram'))]

def inline(bits):
    return line_svg(bits).strip().replace('<svg ', '<svg aria-hidden="true" ')

def brush_cells(gs, cls=''):
    out = []
    for cp, slug, bits in gs:
        zh, en = label(cp, slug)
        out.append(f'<figure class="b {cls}"><img src="svg/brush/{slug}.svg" alt="{zh}" loading="lazy">'
                   f'<figcaption><b>{zh}</b><span>{en} · U+{cp:04X}</span></figcaption></figure>')
    return ''.join(out)

def line_cells(gs):
    out = []
    for cp, slug, bits in gs:
        zh, en = label(cp, slug)
        s = inline(bits)
        out.append(f'<figure class="l"><div class="sizes"><i style="--s:16px">{s}</i><i style="--s:24px">{s}</i>'
                   f'<i style="--s:48px">{s}</i></div><figcaption><b>{zh}</b><span>U+{cp:04X}</span></figcaption></figure>')
    return ''.join(out)

def font_cells(gs):
    return ''.join(f'<div class="fc"><span class="g">{chr(cp)}</span><span class="c">U+{cp:04X}</span></div>' for cp, _, _ in gs)

EN = ('You cast The Creative ䷀ with no changing lines, so the reading stays put. Had the second line moved, '
      'it would become Gathering Together ䷬; the trigrams Heaven ☰ and Earth ☷ frame every reading. '
      'Water over Fire, After Completion ䷾, warns that order slips once the work feels done — and '
      'Before Completion ䷿ answers it.')
ZH = '你得到的是乾卦 ䷀，没有动爻。若第二爻变，就成了萃卦 ䷬。坎 ☵ 在上、离 ☲ 在下为既济 ䷾，提醒事成之后最易松懈；紧接着的未济 ䷿ 则说事情还在路上。'

def body_rows():
    out = []
    for px in (16, 17, 18):
        out.append(f'<div class="brow"><span class="px">{px}px</span><p class="en" style="font-size:{px}px">{EN}</p>'
                   f'<p class="zh" style="font-size:{px}px">{ZH}</p></div>')
    return ''.join(out)

HTML = '''<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ask Yi Hexagram Icons · 卦象图标与 Ask Yi Brush 字体</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;1,400&family=Noto+Serif+SC:wght@400;600&display=swap" rel="stylesheet">
<style>
@font-face{font-family:"Ask Yi Brush";src:url(font/AskYiBrush-Regular.woff2) format("woff2"),url(font/AskYiBrush-Regular.ttf) format("truetype");unicode-range:U+2630-2637,U+268A-268F,U+4DC0-4DFF;font-display:block}
:root{--ink:#271C0C;--paper:#F5F2EB;--muted:rgba(39,28,12,.58);--rule:rgba(39,28,12,.14)}
*{box-sizing:border-box}
body{margin:0;background:#FBFAF7;color:var(--ink);font:16px/1.6 "EB Garamond","Noto Serif SC",serif}
main{max-width:1320px;margin:0 auto;padding:56px 48px 80px}
header{display:grid;grid-template-columns:1fr auto;align-items:end;gap:24px;border-bottom:1px solid var(--rule);padding-bottom:24px}
h1{font:600 34px/1.2 "Noto Serif SC",serif;margin:0;letter-spacing:.02em}
h1 small{display:block;font:italic 400 19px "EB Garamond",serif;color:var(--muted);margin-top:6px;letter-spacing:0}
.meta{font-size:14px;color:var(--muted);text-align:right;line-height:1.55}
nav{display:flex;gap:22px;margin-top:18px;font-size:15px}
nav a{color:var(--ink);text-decoration:none;border-bottom:1px solid var(--rule)}
section{margin-top:56px}
h2{font:600 16px/1 "Noto Serif SC",serif;letter-spacing:.12em;margin:0 0 6px}
h3{font:500 12px/1 "EB Garamond",serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:26px 0 10px}
.note{color:var(--muted);font-size:15px;margin:0 0 14px;max-width:860px}
.grid{display:grid;border-radius:4px}
.g8{grid-template-columns:repeat(8,1fr)} .g6{grid-template-columns:repeat(6,1fr)}
.paper{background:var(--paper)} .white{background:#fff;box-shadow:inset 0 0 0 1px var(--rule)}
figure{margin:0;display:flex;flex-direction:column;align-items:center}
figure.b{padding:22px 6px 16px}
figure.b img{width:84px;height:84px;display:block}
figure.b.sm{padding:14px 4px 10px} figure.b.sm img{width:48px;height:48px}
figcaption{margin-top:8px;text-align:center;font-size:12.5px;line-height:1.3;color:var(--muted)}
figcaption b{display:block;font:600 14px "Noto Serif SC",serif;color:var(--ink)}
figure.b.sm figcaption{font-size:11.5px} figure.b.sm figcaption b{font-size:12.5px}
.lines{background:#fff;box-shadow:inset 0 0 0 1px var(--rule);border-radius:4px}
figure.l{padding:18px 4px 14px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.sizes{display:flex;align-items:flex-end;gap:12px;height:48px}
.sizes i{display:block;width:var(--s);height:var(--s);color:var(--ink)}
.sizes svg{display:block;width:100%;height:100%}
.dark{background:var(--ink)} .dark figure.l{border-color:rgba(245,242,235,.12)}
.dark .sizes i{color:var(--paper)} .dark figcaption,.dark figcaption b{color:rgba(245,242,235,.75)}
.spec{background:var(--paper);border-radius:4px;padding:8px 40px}
.brow{display:grid;grid-template-columns:56px 1fr 1fr;gap:36px;padding:26px 0;border-top:1px solid var(--rule)}
.brow:first-child{border-top:0}
.px{font:500 13px "EB Garamond";color:var(--muted);padding-top:4px}
.en{margin:0;font-family:"Ask Yi Brush","EB Garamond",serif;line-height:1.6}
.zh{margin:0;font-family:"Ask Yi Brush","Noto Serif SC",serif;line-height:1.85}
.fgrid{display:grid;grid-template-columns:repeat(13,1fr);background:#fff;box-shadow:inset 0 0 0 1px var(--rule);border-radius:4px}
.fc{display:flex;flex-direction:column;align-items:center;padding:14px 0 10px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.fc .g{font:40px/1.25 "Ask Yi Brush",serif} .fc .c{font-size:11px;color:var(--muted)}
.metrics{display:flex;gap:40px;align-items:flex-end;background:#fff;box-shadow:inset 0 0 0 1px var(--rule);border-radius:4px;padding:28px 36px;font:64px/1 "Ask Yi Brush","EB Garamond",serif}
.ui{display:flex;gap:12px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:8px;height:36px;padding:0 14px;border-radius:18px;border:1px solid var(--rule);background:#fff;font:500 15px "EB Garamond",serif;color:var(--ink)}
.btn.on{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.btn i{display:block;width:16px;height:16px} .btn svg{display:block;width:100%;height:100%}
pre{background:#fff;box-shadow:inset 0 0 0 1px var(--rule);border-radius:4px;padding:16px 20px;font:13px/1.6 ui-monospace,Menlo,monospace;overflow:auto;margin:0}
footer{margin-top:56px;color:var(--muted);font-size:13px;border-top:1px solid var(--rule);padding-top:16px}
</style></head><body><main>
<header><div><h1>Ask Yi 卦象图标<small>Ask Yi Hexagram Icons &amp; the Ask Yi Brush font — 78 glyphs, brush and line</small></h1>
<nav><a href="#brush">笔触版</a><a href="#line">线面版</a><a href="#text">正文混排</a><a href="#font">字体字符表</a><a href="#use">使用与授权</a></nav></div>
<div class="meta">64 卦 U+4DC0–4DFF · 八卦 U+2630–2637<br>爻与四象 U+268A–268F<br>所有卦象自下而上读：第 1 爻在最下面</div></header>

<section id="brush"><h2>笔触版 · Brush</h2>
<p class="note">全部取自 askyi.app 同一条干笔阳爻。每种爻 4 个变体按位置轮换；阴爻是一整笔从中间断开——左半留起笔，右半留收笔，左右两半取自不同变体。单色 #271C0C，viewBox 0 0 960 960，每个文件不超过 8KB。</p>
<h3>八卦 · 纸色底</h3><div class="grid g8 paper">%(tri_b)s</div>
<h3>六十四卦 · 纸色底（通行本卦序）</h3><div class="grid g8 paper">%(hex_b)s</div>
<h3>爻与四象 · 纸色底</h3><div class="grid g6 paper">%(mon_b)s</div>
<h3>白底</h3><div class="grid white" style="grid-template-columns:repeat(13,1fr)">%(all_w)s</div>
</section>

<section id="line"><h2>线面版 · Line</h2>
<p class="note">24×24 网格，按像素对齐，单色 currentColor。六爻卦线宽 2、间距 2（y = 1, 5, 9, 13, 17, 21），宽 22；三爻卦线宽 3、间距 4；阴爻缺口 3。每格依次为 16px、24px、48px。</p>
<div class="grid g6 lines">%(line_all)s</div>
<h3>深底反白（同一份 SVG，只换 color）</h3>
<div class="grid g8 dark" style="border-radius:4px">%(line_dark)s</div>
<h3>界面用法示意</h3>
<div class="ui"><span class="btn on"><i>%(b1)s</i>Hexagram 1</span><span class="btn"><i>%(b2)s</i>Hexagram 2</span><span class="btn"><i>%(b3)s</i>Water</span><span class="btn"><i>%(b4)s</i>After Completion</span><span class="btn"><i>%(b5)s</i>Lesser yin</span></div>
</section>

<section id="text"><h2>正文混排 · 16 / 17 / 18px</h2>
<p class="note">卦符是真正的 Unicode 字符，由 Ask Yi Brush 显示，正文是 EB Garamond 与 Noto Serif SC。六爻卦在字体里单独用一套正文字形：笔画更细、行距更大、高度用满字身，16px 下也能数出六条线；三爻卦与爻、四象沿用图标的比例，和大写字母等高。</p>
<div class="spec">%(body)s</div>
<h3>字形高度对照（64px）</h3>
<div class="metrics"><span>Hx ䷀ ䷁ ䷾ ☰ ☷ ⚊ ⚏ 乾坤</span></div>
</section>

<section id="font"><h2>字体字符表 · Ask Yi Brush</h2>
<p class="note">78 个字形，TTF 与 WOFF2，SIL Open Font License 1.1，无保留字体名。</p>
<div class="fgrid">%(font_all)s</div>
</section>

<section id="use"><h2>使用与授权</h2>
<p class="note">图标以 CC BY 4.0 发布，字体以 SIL OFL 1.1 发布。署名写作：Ask Yi Hexagram Icons by manpo, askyi.app</p>
<pre>&lt;!-- 线面版：颜色跟随文字 --&gt;
&lt;img src="svg/line/hexagram-01.svg" alt="Hexagram 1"&gt;   或把 SVG 内联，用 color 控制颜色

/* 字体：只接管卦符，不影响正文 */
@font-face {
  font-family: "Ask Yi Brush";
  src: url(font/AskYiBrush-Regular.woff2) format("woff2");
  unicode-range: U+2630-2637, U+268A-268F, U+4DC0-4DFF;
}
body { font-family: "Ask Yi Brush", Georgia, serif; }</pre>
</section>
<footer>Ask Yi Hexagram Icons by manpo, askyi.app · Icons CC BY 4.0 · Font SIL OFL 1.1</footer>
</main></body></html>
'''

def main():
    vals = dict(
        tri_b=brush_cells(TRI), hex_b=brush_cells(HEX), mon_b=brush_cells(MON),
        all_w=brush_cells(TRI + HEX + MON, 'sm'),
        line_all=line_cells(TRI + HEX + MON), line_dark=line_cells(TRI),
        b1=inline(HEX[0][2]), b2=inline(HEX[1][2]), b3=inline(TRI[5][2]), b4=inline(HEX[62][2]), b5=inline(MON[3][2]),
        body=body_rows(), font_all=font_cells(TRI + HEX + MON))
    html = HTML
    for k, v in vals.items():
        html = html.replace('%(' + k + ')s', v)
    open(os.path.join(ROOT, 'index.html'), 'w').write(html)
    print('index.html', len(html.encode()))

if __name__ == '__main__':
    main()
