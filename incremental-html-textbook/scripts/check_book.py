#!/usr/bin/env python3
"""隨 PR 共生教材的全書驗收：死鏈 + 前後章導覽鏈（頂部與底部各一組）+ 檔案健全。

用法: python3 check_book.py <docs_dir>

章節順序以 index.html 中章節連結的**出現順序**為準（不依賴檔名編號），
所以新增一章後必須先在 index.html 加卡片，這支腳本才驗得到它。
檢查項目：
  1. 所有指向本地 *.html 的 href 都存在
  2. 依 index.html 的順序，相鄰兩章互相連結，且每個方向至少出現 2 次
     （頁面頂部與底部各有一組 pagenav——只改一處是最常見的漏）
  3. 每章連回 index.html 至少 2 次；每檔以 </html> 結尾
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


def hrefs(html):
    return re.findall(r'href="([^"#]+\.html)(?:#[^"]*)?"', html)


# 1) 死鏈
bad = []
for f in sorted(DOCS.glob('*.html')):
    for href in hrefs(f.read_text(encoding='utf-8')):
        if not href.startswith('http') and href not in files:
            bad.append(f'{f.name} -> {href}')
if bad:
    failed = True
    print('壞連結:')
    for b in bad:
        print(' ', b)
else:
    print('壞連結: 無')

# 2) 章節鏈（依 index.html 出現順序推導）
chapters = []
index = DOCS / 'index.html'
if index.exists():
    seen = set()
    for href in hrefs(index.read_text(encoding='utf-8')):
        if href in files and href != 'index.html' and href not in seen:
            seen.add(href)
            chapters.append(href)
else:
    failed = True
    print('缺少 index.html，無法推導章節順序')

texts = {name: (DOCS / name).read_text(encoding='utf-8') for name in chapters}

for a, b in zip(chapters, chapters[1:]):
    for src, dst, direction in ((a, b, 'next'), (b, a, 'prev')):
        n = hrefs(texts[src]).count(dst)
        if n < 2:
            failed = True
            print(f'{src}: {direction} 連到 {dst} 只有 {n} 處（頂部與底部 pagenav 應各一）')
        else:
            print(f'{src}: {direction} -> {dst} OK ({n} 處)')

# 3) 回目錄連結與檔案結尾
for name in chapters:
    n = hrefs(texts[name]).count('index.html')
    if n < 2:
        failed = True
        print(f'{name}: 連回 index.html 只有 {n} 處（應 >= 2）')
    if not texts[name].rstrip().endswith('</html>'):
        failed = True
        print(f'{name}: 缺 </html> 結尾')

print('驗收結果:', '有問題，見上方' if failed else '全部通過')
sys.exit(1 if failed else 0)
