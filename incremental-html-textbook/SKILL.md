---
name: incremental-html-textbook
description: Grow a self-contained dark-theme HTML textbook chapter-by-chapter ALONGSIDE development — each PR/step ships its code and its teaching chapter (docs/*.html) in the same PR, written by the same context that wrote the code. Use when the user asks to 為這個 PR/step 寫一章教學頁、邊實作邊產生 docs/*.html、隨開發更新教材. If the repo is already finished and needs a whole book generated at once, use completed-repo-to-html-textbook instead.
---

# 隨 PR 共生的 HTML 教材（一步一章）

教材跟著開發長：**一個 PR（step）＝ 一章**，程式碼與章節同一個 PR 交付。
核心優勢是「寫章的就是寫 code 的同一個 context」——踩過的坑、調過的參數、
真跑出來的輸出，都是第一手教材素材，批次流水線拿不到這些。
若 repo 已完成、要**事後一次成書**，改用姊妹 skill `completed-repo-to-html-textbook`。

## 時機與範圍

- 章節在**程式碼完成且驗證通過之後**才動筆（code 還在動就寫章＝全章返工）。
- 章名綁 step/PR 編號（如 `step7-detail.html`）；章末的「目前限制」就是下一章的預告。
- 每章的「常見錯誤」素材優先取自這次開發**真的踩過或差點踩**的坑——這是共生模式
  獨有的金礦，不要用泛泛的教科書條目填充。

## 模板策略：共用樣式表＋每章補充

樣式與姊妹 skill **共用同一份資產**（唯一來源，不複製到本 skill）：

- [`../completed-repo-to-html-textbook/assets/style.css`](../completed-repo-to-html-textbook/assets/style.css)——
  深色主題；class 名稱是與章節骨架的契約，不可改名。本 skill 用到的 hero／chips、
  常見錯誤格網、`hl-*` 語意色、判準清單、兩欄表、導讀卡、專案位置條都已經在裡面。
- [`../completed-repo-to-html-textbook/assets/enhance.js`](../completed-repo-to-html-textbook/assets/enhance.js)——
  Python／C／GAS／shell 上色、`data-hot` 行強調、`«N»` 標注、自動本章目錄。
- [`../completed-repo-to-html-textbook/scripts/inline_assets.py`](../completed-repo-to-html-textbook/scripts/inline_assets.py)——
  把上面兩個檔內嵌進每頁（冪等）。
- [`../completed-repo-to-html-textbook/assets/svg-figures.md`](../completed-repo-to-html-textbook/assets/svg-figures.md)——
  手繪 inline SVG 的畫法、契約 class 與驗收。

做法：

- **第一章動筆前**把 `style.css`、`enhance.js` 複製到 `docs/`（之後要調整就改 `docs/` 那份，
  值得全書共享的改良再回饋到 skill 的 assets）。頁面在 `<head>` 放 `<!-- INLINE-ASSETS -->`，
  `</body>` 前不用放東西。
- **每章交付前都跑一次** `inline_assets.py docs`：一個 PR 交出去的頁面就必須單檔自足
  （CSS／JS 全部 inline、無外部資源、離線單檔可讀），不像批次成書可以留到最後才內嵌。
  腳本冪等，改了 `docs/style.css` 重跑即可全書更新。
- **每章仍可為內容發明客製元件**（客製圖、互動 widget）——寫在該頁另一個 `<style>`
  （**不要**用 `id="inline-style"`，那是內嵌腳本的佔位，重跑會被覆蓋），不改共用契約。
  手工上色的 `pre` 加 `class="manual"` 讓 enhance.js 跳過。
- **新章複製「最近一章」的 HTML 骨架再改**，讓骨架的改良沿鏈傳承；複製後第一件事是
  刪掉上一章那個補充 `<style>` 裡本章用不到的元件（否則死 CSS 沿鏈累積）。
- **版面寬度 1080px**（`style.css` 的 `body { max-width: 67.5rem }`），`index.html` 與每一章
  都一樣。理由寫在 style.css 的註解裡：這類頁面不是純散文，終端長行、寬表格、
  `viewBox="0 0 900 …"` 的機制圖在 860px 下會被迫捲動或縮到看不清。某一章的圖因此顯得
  太重時，給那一章 `figure.fig svg { max-width: 900px; margin: 0 auto; }`，**不要**把整頁改窄。
- 全書固定的視覺語言不可漂移：「色彩＝執行者」legend（每個顏色固定代表一種執行者，
  如 CPU／組語 stub／C／外部硬體）、導覽列、hero、常見錯誤格網的樣式與語意全書一致。
  執行者的顏色是**這本書專屬**的，定義成 CSS 變數寫在每章的補充 `<style>`，
  或直接寫在 SVG 的 `style="stroke:…"`，不要加進共用 style.css。
- **散文裡的 `<b>` 疊三個語意色** `b.hl-ok`／`b.hl-bad`／`b.hl-key`（style.css 已定義，
  分別吃 `--ok`／`--bad`／`--accent`），直接掛在既有的 `<b>` 上，不是取代粗體。
  分類原則：**多數 `<b>` 維持不上色**——只挑「這句話是章節論點本身」「這是反覆
  出現、串起前後文的關鍵詞」「這是驗證段落裡明確的通過／失敗結果」三種才上色，
  比例抓五到六成算滿（全上色等於沒有重點）。同一個詞／同一句話在全章多處出現，
  上色要一致，不要這裡紅那裡不紅。**先在一章做出中度／高度兩版讓使用者選，
  確認滿版不會太雜再推廣到其他章**——直接對全書套用高強度版本、事後才發現太滿
  要逐章退回，比先問一次貴得多。
  ⚠ **只在既有 `<b>` 上加 `class`，不要動 `.pit`（常見錯誤格網）內部**——它的
  症狀／後果／正解已經有自己一套配色，疊加上去顏色種類會變多、反而更雜。
- **機制圖一律手繪 inline SVG**（資料流、層級、時序、狀態轉移、量值比較），
  配 `viewBox` + `width:100%`、`role="img"`、圖說寫結論，畫法見上面的 `svg-figures.md`。

頁面骨架（class 名稱是與 CSS 的契約）：

```html
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Step N　章名 — 教材名</title>
<!-- INLINE-ASSETS -->
</head>
<body>
<nav class="chapnav"><a href="index.html">↑ 目錄</a><span class="spacer"></span><a href="stepXX.html">← Step X</a><a href="stepYY.html">Step Y →</a></nav>
<header class="hero">
  <span class="badge">STEP N</span>
  <h1>章名</h1>
  <p class="lead">這一步做了什麼、為什麼重要。</p>
  <div class="chips"><span class="chip">src/a.c</span><span class="chip new">src/b.c</span></div>
</header>
<main> <h2>N.1　節標題</h2> … </main>
<nav class="chapnav bottom">（同上）</nav>
</body>
</html>
```

還沒有下一章時，next 寫成 `<span class="disabled">下一步 →</span>`，下一章上線時再改成連結。

## 章節骨架（實戰驗證過的形狀）

1. **hero**（`header.hero`）：step 徽章 `.badge`、一段 `.lead`（這一步做了什麼、為什麼
   重要）、`.chips` 列出動到的檔案（新增檔用 `.chip.new`）。需要時接一張導讀卡 `.tldr`
   與專案位置條 `.where`。
2. **為什麼需要這一步**：先講痛點與動機，再講機制。
3. **全景旅程圖**：一次典型事件經過的每一站（如「一個 tick 的完整旅程」），
   手繪 SVG、色彩＝執行者，方框可點跳到對應小節。
4. **分節深入**：「貼一段、講一段」，解釋 why 而非複述 code。概念值得的話為它
   發明**客製圖**（手繪 inline SVG）甚至**互動 widget**
   （如分頻計算機）——內容決定元件，不是元件庫決定內容。
   程式碼節錄用 `<figure class="listing"><figcaption>檔名:起–迄 — 說明</figcaption><pre class="py|…" data-hot="…">`，
   `data-hot` 寫**原始碼行號**（與 figcaption 同一套，JS 依起始行換算）。
5. **模組分工**：依賴方向圖、初始化順序、與上一步的關係。
6. **驗證：實測輸出逐行標注**：貼真跑出來的輸出，行尾寫 `«N»`（JS 轉成圓形標記），
   下方 `<ol class="notes"><li><span class="mk">N</span>…</li></ol>` 逐點對照解讀
   （每一點說明「這行證明了什麼」）。
   ⚠ **這一段是給讀者看的證據，不等於讀者能自己重現。** 章裡凡是出現「這件事可以
   自己驗證」「對照組要能重跑」的地方，就要另外給：**可貼可跑的指令**、需要的
   **起點狀態**（在哪個目錄、要不要先建置、要有哪些前置產物），以及
   **跑出來跟章裡不一樣時的說明** —— 教材是某個時間點的紀錄，code 會繼續走，
   讀者看到不同的數字第一反應是「我弄壞了」。
7. **常見錯誤格網**（`.pitfalls` 裡放多個 `.pit`）：每格 `<h4>` 標題加
   `<dl><dt>症狀</dt><dd>…</dd><dt>後果</dt><dd>…</dd><dt>正解</dt><dd class="fix">…</dd></dl>`。
8. **小結與下一步**（`div.recap`）＋自我測驗（`details.quiz` 摺疊題）。
9. **導覽列** `nav.chapnav`：頂部與底部（`.bottom`）各一組（↑ 目錄｜← 前章｜後章 →）。

## 真實性鐵律

- 程式碼快照允許**教學式節錄**（省略號、只留重點行），但留下的每一行都必須與
  repo 現碼一致，並標注出處檔名；重點行用行級強調（底色＋左邊條）釘住讀者視線。
- 終端輸出、映像大小、各種數字一律**實跑實算**，禁止手寫「應該長這樣」的想像輸出。
- 章內的行為宣稱（「順序反了會 X」）要嘛親測過，要嘛明確標示是推論。
- **叫讀者跑的指令也是宣稱。** 每一條要讀者執行的指令，都必須**照抄下來的樣子、
  從讀者的起點狀態**真的跑過一次 —— 不是從你那個已經 source 過、環境變數齊備、
  中間產物都在的 shell。跑出來跟你寫的不一樣就改指令，不是改敘述。
  （這條最容易破在「路徑不一樣」「少一個前置步驟」「你多打了一個旗標」上。）
- **指令塊與輸出塊要用不同的標記**：要讀者貼上執行的指令用 `<pre class="shell cmd">`
  （style.css 會加左邊條與「貼上執行」標籤），輸出用 `<pre class="shell">`。
  不要用裸 `<pre>` 放輸出——enhance.js 看到 `;{}()#` 這類符號會把它當 C 上色。這不只是排版：**分開標之後，
  「章裡到底有幾條要讀者跑的指令」才是可枚舉的**，上一條才有辦法被檢查，
  否則它只是良心話。全書用同一種標記，不要一章一個寫法。
- **凡是宣稱「某支測試有 N 條」，就要真的把測試跑起來數。** 別用 grep 數
  `def test_`——參數化、動態產生的案例數不出來。做法是在該元素上標註來源
  （如 `data-tests="<路徑>"`），另寫一支檢查器呼叫該 repo 真正的 runner
  去核。這支檢查器**必然是 repo 專屬的**（各語言 runner 不同），所以
  `scripts/check_book.py` 沒有內建它；要接就從 check_book 轉呼叫，
  而且**不要留 `--skip` 旗標** —— 量不出來一律以 2 結束，
  跳過之後的 0 跟真的全綠長得一模一樣。

## 冷讀（同一份 context 的盲點）

本 skill 的核心優勢是「寫章的就是寫 code 的同一個 context」。那份 context 同時是
最大的盲點：**它讓數字為真，也讓缺口隱形。** 這類洞**不會被「真實性鐵律」抓到** ——
它們與 repo 完全相符，只是讀者手上少東西。

**方法在姊妹 skill [`cold-read`](../cold-read/SKILL.md)** ——
兩支審閱者的完整 prompt、結構性隔離的做法、必要的防呆、以及回報要怎麼回核，
都在那裡。**寫完一章、上線之前跑一次。**

三件事是本 skill 特有的，那邊沒有：

- **過濾要用全書尺度，而且含 `index.html`。** 冷讀只看得到一章，但讀者是讀完前面
  幾章才到這裡的。規則是「在**全書**第一次出現的地方交代」——
  冷讀在第 9 章喊的詞，首見於第 6 章就補在第 6 章。目錄頁常扛著「這個專案是什麼」，
  而冷讀看不到它，據此回報的「不知道這在做什麼」要先打折再判。
- **渲染那一類**（一片空白、字與底同色）兩支都瞎 —— 見圖表契約裡的 breakout 與
  `fill` 兩條，能寫成檢查的就寫進 `check_book.py`。
- **這跟姊妹 skill「寫章不用 subagent」不衝突**：那條禁的是**代筆** ——
  沒有 context 的人寫章只會編。這裡剛好相反，**沒有 context 正是量具**。

## 快照同步（這個模式的死穴）

批次成書寫完就凍結；共生教材的 code 會**繼續演進**——之後每個改 code 的 PR
都有責任同步 docs 快照：

- 改了某函式 → `grep -l '函式名' docs/*.html` 找出引用它的章，逐一核對節錄、
  輸出、大小數字（例：`pit_init` 加了 clamp，該章的程式碼快照與 stage2 bytes
  都得跟著改）。
- 把這條寫進 repo 的 review checklist；review 一個動到「教材有引用的檔案」的 PR
  時，docs 沒動就是一個 finding。

## 收尾三處連動（新章上線 checklist）

1. **前一章**的 next 導覽補上本章連結——頂部與底部**兩處**（最常漏的一步）。
2. `index.html` 加本章卡片（卡片順序＝章節順序；驗收腳本依 index 的連結順序
   推導章節鏈，所以這步不能省）。
3. ROADMAP／進度檔勾選（若有）。

然後依序跑：

1. `python3 ../completed-repo-to-html-textbook/scripts/inline_assets.py <docs_dir>`
   （路徑相對於本 skill 目錄）——把 `docs/style.css`、`docs/enhance.js` 內嵌進每頁，
   本章與舊章一起更新。
2. `scripts/check_book.py <docs_dir>` 全書驗收：死鏈、相鄰章互連各 ≥2 處
   （頂部＋底部）、每章回目錄 ≥2 處、每檔以 `</html>` 結尾。

## 常見失誤（前車之鑑）

**這一節只放前面沒講過的**——把已寫成規則的再列一次，只會讓人分不出哪幾條是新的。

- 忘了回頭改前一章的 next——或只改了頂部忘了底部。`check_book.py` 抓得到。
- 複製上一章當樣板時，把該章補充 `<style>` 裡的特有元件一起帶著不刪。
- 把本章客製 CSS 寫進 `<style id="inline-style">`——下次跑 `inline_assets.py`
  就被共用樣式覆蓋掉了。客製 CSS 一律放另一個 `<style>`。
- 改了 `docs/style.css` 卻忘了重跑 `inline_assets.py`——頁面裡內嵌的還是舊樣式，
  單獨打開 HTML 看不到修改。
- **整章沒有一條讀者能跑的指令** ——「貼實測輸出」被誤當成「讀者可以重現」。
  尤其致命的是那些主題本身就是「這件事你可以自己驗證」的章。
- **指令不說在哪個目錄跑。** 冷讀七章有六章中這條，是全書最高頻的一個洞。
  相對路徑（`scripts/…`）只在某個目錄下成立，而作者永遠站在那個目錄裡，
  所以看不見。**選一種做法並全書一致**：要嘛每個指令塊前一句「在 repo 根目錄執行」，
  要嘛第一章給一次「第 0 步：clone 完 `cd` 進去」然後全書沿用。
- **腳本做的事比章裡說的多，而讀者分不出哪些要自己做。**
  也是三章共有。讀者卡在「我要不要先 source / 先 clone / 先起服務」，
  而答案通常是「不用，但沒人講」。有效的形狀是一張兩欄表：
  **「你可能以為要自己做 / 實際上」**，右欄附出處行號。
- 「怎麼用這個工具」寫得很細，「怎麼把它裝起來 / 抓下來」一句沒有 ——
  檢查器不是安裝器，寫了閘門要順手寫路。
- 名詞在第 9 章補交代，但它第一次出現在第 6 章 → 讀者早就卡過一次了。
