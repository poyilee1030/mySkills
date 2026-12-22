# 三個檔的寫法

工作目錄長這樣：`<工作目錄>/engine/`（從 skill 的 `assets/engine/` 複製）、`<工作目錄>/<章>/`（一章一個資料夾）。
每章只寫 `narr.py`、`spec.js`、`scenes.js`；`figs.js` 與 `build/` 是產生的。最小的例子是 skill 的 `assets/example/`，每種版型各一場。

## narr.py：旁白就是時間軸

```python
REPO="~/path/to/repo"        # 來源檔的根目錄；DOC 與 spec 的 src 都相對於它。工作目錄就在 repo 底下時省略，會自己找到
STEP="Step 1"                # 左上角的標籤
DOC="docs/step01.html"       # 來源章；不是 HTML 時省略，就沒有圖可取
OUT="step01_complete.mp4"
VOICE="zh-TW-HsiaoChenNeural"; RATE="+9%"   # 可省略，這是預設
SAY=[("DTB","D T B")]        # 這一章的「字 → 念法」，先於 common.py 的 COMMON
FIG_REPLACE=[("舊字","新字")] # 取圖時順便替換圖上過期的字
PARTS=[("接線",[ ("board","麵包板接線",[
    ("第一步，SDA 接到 i25。","sda","第一步，S D A 接到 I 排的二十五號。"),   # (字幕, 提示, 念法)
    ("接著看 GND。","gnd"),                                                # 念法省略 = 字幕照 SAY + COMMON 替換
    ("PAUSE",4), ("這一句沒有提示。",None) ]) ]) ]
```

數字、單位、十六進位多的章:把場次寫成 `RAW`(格式同 `PARTS`),最後 `from saynum import raw; PARTS=raw(RAW,SAY)`,
沒寫念法的句子會自動換(`687 mA` → 六百八十七毫安)。沒有數字的單位(「多了幾 µs」)換不了,字幕直接寫「微秒」。

- 部分最多 9 個，名字兩個字（右上角的進度線放得下）。場名整支不重複，是 spec.js / scenes.js 的 key。
- 提示名在一場內不重複，值是「那一句開始念的秒數」，從這一場的 0 起算。停頓的頭尾是 `p0`、`p1`（一場只放一個停頓）。
- 一句字幕最多約 40 個中文字；太長就拆兩句。

## spec.js：版型

`const SPEC={場名:{t:版型,…}}`。`cue` 都是 narr.py 的提示名。

| t | 欄位 |
|---|---|
| `listing` | `title`、`src`（必填，見下）、`kind:'code'`（省略 = 終端機輸出）、`fs` 字級、`lh` 行高、`w` 框寬、`gap` 說明間距、`lines:[…]`、`marks:[{cue,n:'標題',d:'小字\n第二行',r:[[起行,迄行,起字,迄字],…]}]`。行從 1 數，字從 0 數、可省略（= 整行）。最多 9 個 mark。18 行大約用 `fs:25,lh:40` |
| `table` | `title`、`cols:[[x,'欄名'],…]`、`rows:[{cue,cells:[…],colors:[…]}]`、`rh` 列高、`y`、`ty`、`fs`、`mono:[欄號]`、`foot:{cue,s,y}`。有欄名時用 `y:250,ty:168` |
| `fig` | `fig:'f1'`（章裡第幾張 SVG）、`views:[{cue,box:[x,y,w,h],hl:[[x,y,w,h],…]}]`：鏡頭移到 `box`、框出 `hl`，都是圖自己的座標。先用 `figs.py <章> grid` 看座標格 |
| `qa` | `n`、`of` 總題數、`q`、`c` 結論、`r` 理由、`b` 邊界、`x` 對照（可省略）；提示名固定是 `c` `r` `b` `x`；`tag` 換掉「面試題」 |
| `quiz` | `n`、`of`、`q`、`a:[[提示,'答案','小字'],…]`、`first`（題目前面還有一句開場白時，寫那一句的提示）；旁白是 `q` → PAUSE → 答案 |
| `errata` | 章裡寫錯時用。`where` 哪一節、`wrong:['原句',…]`（一行一段，逐字引用，`check_src.py` 會和 DOC 比對）、`right`、`why` 根據（可省略）；提示名固定是 `w` 原句、`x` 劃掉、`r` 正確、`e` 根據 |

`src`：相對於 REPO 的路徑，`path@commit` 取舊版，多個用 `|` 分開。`check_src.py` 逐行比對，空白數量不計。

## scenes.js：專用動畫

```js
const CODE={loop:{src:'apps/x.cpp',lines:['for (;;) {','}']}};   // 動畫裡要出現的程式碼放這裡，check_src 才查得到
Object.assign(scenes,{ 場名(g,c){ /* 建元件 */ return t=>{ /* 只看 t 決定畫面 */ } } });
```

`t => 畫面` 一定要是純函式：同一個 t 永遠畫出同一格，不用 `Date`、`Math.random`、CSS 動畫、上一格留下的狀態（渲染是分段平行、可以從任何一格開始）。亂數用 `hash(n)`。

| 小工具（core.js） | 用途 |
|---|---|
| `G(p)` `T(p,x,y,字級,字,{…})` `M(…)` | 群組、文字、等寬文字。置中加 `...mid` |
| `card(p,x,y,w,h,色)` `node(p,x,y,w,h,標題,小字,色)` `arrow(p,x1,y1,x2,y2,色)` `P(p,d,色,粗)` | 方塊、帶字方塊（回傳 `{k,r}`）、箭頭、線 |
| `chars` `term` `typed(e,字串,t,起點)` `led(p,x,y,r)` | 保留空白的程式碼、終端機框、打字效果、會亮的燈（回傳 `on=>{}`） |
| `show(g,t,起點)` `draw(線,t,起點,秒)` `ez(t,起點,秒)` `cl(x)` `set(e,{…})` `fade(e,v)` | 淡入、把線畫出來、0→1 的緩動、夾在 0–1、設屬性、透明度 |
| `C.user` `C.hw` `C.boot` `KERN` `C.ok` `C.bad` `C.cop` `C.mut` | 色彩 = 執行者：userspace、硬體、開機、kernel、對、錯、重點、次要 |

`node` `arrow` `led` `fade` 不合用時，在自己的 scenes.js 宣告同名的 `const` 就會換成自己的；其他名字不能重複宣告。

畫布 1920×1080。內容放在 x 120–1800、y 130–900；字幕在 y 1010；文字最小 24px。
