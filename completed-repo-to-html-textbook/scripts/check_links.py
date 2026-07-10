#!/usr/bin/env python3
"""教材全書驗收：內部連結無死鏈 + prev/next 導覽鏈完整 + 檔案結構健全。

用法: python3 check_links.py <docs_dir>

檢查項目：
  1. 所有指向本地 *.html 的 href 都存在
  2. 章節導覽鏈：ch00 → ch01 → … → chNN → appendix（若存在），
     每章上方 <nav class="chapnav"> 應含 index.html、前一章、後一章（首末章例外）
  3. 每檔恰好一組 <style id="inline-style"> 與 <script id="inline-js">、以 </html> 結尾
發現問題以非零狀態碼結束。
"""
import re
import sys
from pathlib import Path

DOCS = Path(sys.argv[1] if len(sys.argv) > 1 else 'docs')
if not DOCS.is_dir():
    sys.exit(f'找不到目錄: {DOCS}')

files = {f.name for f in DOCS.glob('*.html')}
failed = False

# 1) 死鏈
bad = []
for f in sorted(DOCS.glob('*.html')):
    html = f.read_text(encoding='utf-8')
    for href in re.findall(r'href="([^"#]+\.html)(?:#[^"]*)?"', html):
        if not href.startswith('http') and href not in files:
            bad.append(f'{f.name} -> {href}')
if bad:
    failed = True
    print('壞連結:')
    for b in bad:
        print(' ', b)
else:
    print('壞連結: 無')

# 2) 導覽鏈
chapters = sorted(n for n in files if re.fullmatch(r'ch\d+\.html', n))
if 'appendix.html' in files:
    chapters.append('appendix.html')
for i, name in enumerate(chapters):
    html = (DOCS / name).read_text(encoding='utf-8')
    m = re.search(r'<nav class="chapnav">(.*?)</nav>', html, re.S)
    if not m:
        failed = True
        print(f'{name}: 缺少 <nav class="chapnav">')
        continue
    links = set(re.findall(r'href="([^"]+)"', m.group(1)))
    expect = {'index.html'}
    if i > 0:
        expect.add(chapters[i - 1])
    if i < len(chapters) - 1:
        expect.add(chapters[i + 1])
    missing, extra = expect - links, links - expect
    if missing or extra:
        failed = True
        print(f'{name}: missing={sorted(missing)} extra={sorted(extra)}')
    else:
        print(f'{name}: 導覽 OK')

# 3) 檔案結構
for f in sorted(DOCS.glob('*.html')):
    html = f.read_text(encoding='utf-8')
    s = html.count('<style id="inline-style">')
    j = html.count('<script id="inline-js">')
    end = html.rstrip().endswith('</html>')
    if s != 1 or j != 1 or not end:
        failed = True
        print(f'{f.name}: style={s} js={j} end={"OK" if end else "缺 </html>"}')

print('驗收結果:', '有問題，見上方' if failed else '全部通過')
sys.exit(1 if failed else 0)
