"""check_excerpt.py：動畫頁裡的程式節錄（CODE 物件的某一份）和原始檔的那一段是否逐字一致
屬於 concept-animation skill。

用法：python check_excerpt.py <動畫頁.html> <CODE 的鍵> <原始檔> <開頭那一行的文字> [<第二段的開頭> ...]
  例：python check_excerpt.py docs/anim/step18-void-hold.html v2 bsp/capture_calc.c "bool capture_hold_event("
      python check_excerpt.py docs/anim/step11-ringbuf.html v2 bsp/ringbuf.c "bool rb_push(" "bool rb_pop("
  CODE 只有一份（const CODE = [ ... ];）時，鍵寫 -。節錄了幾個函式就給幾個開頭，照節錄的順序。

比法：原始檔每一段從「開頭那一行」到它之後第一個只有 } 的行，幾段接起來；兩邊都拿掉 /* */ 與 // 註解，再拿掉所有空白，必須完全相同。
所以允許的只有「空白與換行」：斷行、縮排、把大括號挪到同一行；改名、刪字、加字都會被抓到。
結束碼：0 = 一致，1 = 不一致（印出第一個不同的位置），2 = 找不到東西。
"""
import re
import sys


def strip(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return re.sub(r"\s+", "", text)


def code_lines(page, key):
    if key == "-":
        m = re.search(r"const CODE = \[\n(.*?)\n\];", page, re.S)
    else:
        m = re.search(r"^\s*" + re.escape(key) + r": \[\n(.*?)\n\s*\],", page, re.S | re.M)
    if not m:
        return None
    # 每一行是一個 JS 字串："..." 或 `...`，行尾逗號可有可無
    return [s.encode().decode("unicode_escape") for s in re.findall(r'^\s*"(.*)",?\s*$', m.group(1), re.M)]


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    page_path, key, src_path, heads = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    page = open(page_path, encoding="utf-8").read()
    src = open(src_path, encoding="utf-8").read()
    lines = code_lines(page, key)
    if not lines:
        print(f"{page_path}: 找不到 CODE 的 {key!r}")
        return 2
    parts = []
    for head in heads:
        start = src.find(head)
        if start < 0:
            print(f"{src_path}: 找不到 {head!r}")
            return 2
        end = re.compile(r"^}\s*$", re.M).search(src, start)
        if not end:
            print(f"{src_path}: {head!r} 之後沒有只有 }} 的行")
            return 2
        parts.append(src[start:end.end()])
    a, b = strip("\n".join(parts)), strip("\n".join(lines))
    if a == b:
        print(f"一致：{len(lines)} 行（{page_path} 的 {key}）＝ {src_path} 的 {len(parts)} 段 {heads}（不計註解與空白）")
        return 0
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
    print(f"不一致：第 {i} 個非空白字元起不同")
    print(f"  原始檔：…{a[max(0, i - 30):i + 30]}…")
    print(f"  動畫頁：…{b[max(0, i - 30):i + 30]}…")
    return 1


if __name__ == "__main__":
    sys.exit(main())
