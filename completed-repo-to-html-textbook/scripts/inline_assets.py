#!/usr/bin/env python3
"""將 docs 目錄中的 style.css 與 enhance.js 內嵌進所有 *.html（冪等，可重複執行）。

用法: python3 inline_assets.py <docs_dir>

<docs_dir> 需含 style.css 與 enhance.js（初次可從本 skill 的 assets/ 複製）。
支援三種插入點（依序嘗試）：
  1. 既有的 <style id="inline-style">…</style>（更新內容）
  2. <link rel="stylesheet" href="style.css">（替換）
  3. <!-- INLINE-ASSETS --> 佔位註解（替換）
腳本同理處理 <script id="inline-js">，插在 </body> 之前。
"""
import re
import sys
from pathlib import Path

DOCS = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs')
if not DOCS.is_dir():
    sys.exit(f'找不到目錄: {DOCS}')

css = (DOCS / 'style.css').read_text(encoding='utf-8')
js = (DOCS / 'enhance.js').read_text(encoding='utf-8')

# 內容若含結束標籤會破壞 HTML 結構，先擋下
assert '</style' not in css.lower(), 'style.css 不可含 </style'
assert '</script' not in js.lower(), 'enhance.js 不可含 </script'

style_block = '<style id="inline-style">\n' + css + '\n</style>'
script_block = '<script id="inline-js">\n' + js + '\n</script>'

style_re = re.compile(r'<style id="inline-style">.*?</style>', re.S)
script_re = re.compile(r'<script id="inline-js">.*?</script>', re.S)
link_re = re.compile(r'<link rel="stylesheet" href="style\.css"\s*/?>')

changed = []
for f in sorted(DOCS.glob('*.html')):
    html = f.read_text(encoding='utf-8')
    orig = html

    if style_re.search(html):
        html = style_re.sub(lambda m: style_block, html, count=1)
    elif link_re.search(html):
        html = link_re.sub(lambda m: style_block, html, count=1)
    elif '<!-- INLINE-ASSETS -->' in html:
        html = html.replace('<!-- INLINE-ASSETS -->', style_block, 1)
    else:
        print(f'{f.name}: 找不到樣式插入點，跳過樣式內嵌', file=sys.stderr)

    if script_re.search(html):
        html = script_re.sub(lambda m: script_block, html, count=1)
    elif '</body>' in html:
        html = html.replace('</body>', script_block + '\n</body>', 1)
    else:
        print(f'{f.name}: 找不到 </body>，跳過腳本內嵌', file=sys.stderr)

    if html != orig:
        f.write_text(html, encoding='utf-8')
        changed.append(f.name)

print('已更新:', ', '.join(changed) if changed else '（無變更）')
