---
name: completed-repo-to-html-textbook
description: Turn a COMPLETED source-code repository into a multi-chapter, self-contained, dark-theme HTML textbook under docs/ (one chapter per HTML file), written sequentially chapter-by-chapter by this session itself (no subagent ghost-writing, no fan-out of the writing), pausing after every chapter for the user to confirm before continuing, with verbatim-verified code quotes. Use when the repo is already done and the user asks to 把（寫好的）repo 做成教材/教學文件、generate an HTML tutorial book from an existing codebase, or 產生 docs/*.html 教材. If the user instead wants chapters written alongside ongoing PRs, use incremental-html-textbook.
---

# 完成的 repo → HTML 教材產生法（事後逐章成書）

把一個**已完成**的程式碼 repo 變成一套「每章一個 HTML、深色主題、自成一體、程式碼引用逐字可驗證」的繁體中文教材。
定位：repo 已經寫完，**由目前這個 session 自己按章節順序一章一章寫**，每寫完一章就停下來讓使用者確認再繼續。
若教材要**跟著開發一 PR 一章地長**，請改用姊妹 skill `incremental-html-textbook`。

**不要派 subagent**：本 skill 全程單一 context 執行，不用 Agent／Task／Workflow fan-out，也不做並行。
理由：跨章一致性（同一個常數、同一套術語、同一種圖例語意）由同一個 context 從頭寫到尾最可靠；
而且每章之間的確認點，讓使用者能在方向走偏時只損失一章，而不是整批返工。

整個流程分五個階段，**順序不可顛倒**：大綱先核可 → 基礎建設定死模板 → 逐章撰寫（每章一停） → 查驗一致性 → 收尾工程。

本 skill 目錄附帶可直接複用的資產：
- `assets/style.css` — 深色主題樣式表（所有 class 契約的唯一來源；姊妹 skill
  `incremental-html-textbook` 也共用這一份，所以改 class 名稱前要兩邊都查）
- `assets/svg-figures.md` — 手繪 inline SVG 圖的畫法、契約 class 與驗收（圖表的唯一來源）
- `assets/enhance.js` — Python/C/GAS/shell 語法上色、`data-hot` 行強調、`«N»` 標注、自動本章目錄
- `scripts/inline_assets.py` — 把 CSS/JS 內嵌進所有 HTML（冪等，可重跑）
- `scripts/check_links.py` — 內部連結與 prev/next 導覽鏈驗收

## Phase 0　探勘與大綱（先做，等使用者核可才動工）

1. 探勘 repo：`find` 列檔案、`wc -l` 算行數、讀 README 與最近 git log、grep 出 operation tables／關鍵結構。目標是回答「這個 repo 能教什麼」。
2. 設計大綱的原則：
   - **每一章必須對應真實的檔案與函式**，不寫空中樓閣；章名旁標注「對應原始碼：xxx.c」。
   - **具象先於抽象**：先讓讀者用 userspace 工具（hexdump、strace）「親眼看過」資料結構，再進入抽象層（例：先磁碟格式與 mkfs，後 kernel 內部）。
   - 教學價值最高的子系統給最重的篇幅。
   - 主動找「文件與程式碼不一致」之處——這是教材的黃金素材（「讀 code 不盡信文件」專欄、修正練習題）。
   - 固定收尾：總結章含三級實作題庫（入門／進階／挑戰）、附錄含名詞對照與速查表。
3. 把大綱呈給使用者核可後，同時存成 `docs/outline.html`（與教材同模板）。

## Phase 1　基礎建設先行（模板定死，才能逐章複製）

**在產生任何章節內容之前**，先建立：

1. `docs/style.css`、`docs/enhance.js`：直接從本 skill 的 `assets/` 複製，需要時再調整。
2. `docs/index.html`：課程總覽（目標、預備知識、章節目錄、學習路徑、版本聲明——記下教材對應的 commit hash）。
3. 檔名規則：`ch00.html` … `chNN.html` + `appendix.html`。
4. 頁面骨架（class 名稱是與 CSS 的契約，不可改）：

```html
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>第 N 章　章名 — 教材名</title>
<!-- INLINE-ASSETS -->
</head>
<body>
<nav class="chapnav"><a href="index.html">↑ 目錄</a><span class="spacer"></span><a href="chXX.html">← 第 X 章</a><a href="chYY.html">第 Y 章 →</a></nav>
<header class="chap-header">
  <p class="book-title">教材名</p>
  <h1>第 N 章　章名</h1>
  <p class="chap-lead">兩三句導言。</p>
</header>
<main> <h2>N.1　節標題</h2> … </main>
<nav class="chapnav bottom">（同上）</nav>
<footer class="chap-footer">出處聲明</footer>
</body>
</html>
```

5. 可用元件（皆已有樣式）：
   - 程式碼引用：`<figure class="listing"><figcaption>檔名.c:起–迄行 — 函式名()</figcaption><pre><code>…</code></pre></figure>`
   - **行級強調**：`<pre data-hot="3,5-7">` 把教學重點行加上底色與左邊條（JS 處理；
     原始碼在 source 保持純文字，逐字 diff 不受影響——請優先用這個，不要手寫 span）。
     在 `figure.listing` 裡，`data-hot` 寫**原始碼行號**，與 figcaption 的 `檔名:起–迄` 同一套
     （例：`train.py:99–117` 配 `data-hot="101,106"`），JS 依 figcaption 的起始行換算；
     沒有 `檔名:行號` 的 pre 才是區塊內第幾行（1 起算）
   - Python 程式碼 `<pre class="py">`、終端指令 `<pre class="shell">`、GAS 組語 `<pre class="asm">`（`.S` 檔一律用這個，
     不然 C 上色會誤傷）。要把「讀者要貼上執行的指令」和輸出分開標時，指令塊用
     `<pre class="shell cmd">`（多一條左邊條與「貼上執行」標籤）
   - 共生章的元件也可以用：hero（`.hero` `.badge` `.lead` `.chips` `.chip`）、常見錯誤格網
     （`.pitfalls` `.pit`）、粗體語意色（`b.hl-ok|hl-bad|hl-key`）、判準清單（`ul.criteria`）、
     兩欄表（`table.twocol`）、導讀卡（`.tldr`）。用法見 `incremental-html-textbook`
   - **機制圖一律手繪 inline SVG**：`<figure class="fig"><svg viewBox="0 0 900 H" role="img"
     aria-label="…">…</svg><figcaption>…</figcaption></figure>`。資料流、層級、時序、
     狀態轉移、量值比較都畫成 SVG——進得了 git、改得動、離線可讀、字級配色跟著全書走。
     畫法、契約 class（`.s-lbl` `.s-sm` `.s-mono` `.s-box` `.s-key`）與驗收指令見
     [`assets/svg-figures.md`](assets/svg-figures.md)。目錄樹這類純文字排列留給
     `<pre class="diagram">`
   - 公式／定義塊 `<div class="eq">`、並排小卡 `<div class="cardgrid"><div class="card">…`
   - **標注版終端輸出**：`pre.shell` 的行尾寫 `«1»`（JS 轉成圓形標記），下方配
     `<ol class="notes"><li><span class="mk">1</span>解讀…</li></ol>` 逐點對照——
     「實測輸出逐行解讀」是驗證章的招牌寫法，輸出必須是真跑出來的
   - 圖例 `<div class="legend"><span><i style="background:…"></i>說明</span>…</div>`；
     建議全書統一「**色彩 = 執行者**」語意（如 CPU／組語 stub／C／外部硬體各一色），
     讀者在任何一章的圖裡都能靠顏色認出「這一步是誰做的」
   - 提示框 `<div class="note|warn|lab|recap"><h4>標題</h4>…</div>`（lab＝動手做）
   - 表格包 `<div class="tablewrap"><table>…</table></div>`
   - 測驗 `<details class="quiz"><summary>題目</summary><p>詳解</p></details>`
6. 每章固定收尾三段：recap 框 → 自我測驗（3–5 題）→ 延伸閱讀（真實存在的資源）。
7. **重章升級出口**：教學價值最高的一兩章，允許跳出共用元件庫，替核心概念手工設計
   客製圖（可點擊跳小節的 SVG）甚至互動 widget（如分頻計算機）。規則：客製 CSS 放進該頁 `<style>` 補充（不改共用契約）、
   手工上色的 `pre` 加 `class="manual"` 讓 enhance.js 跳過、頁面仍須通過連結驗收。
   這種章寫起來慢得多，動工前先向使用者說明會多花的時間。

## Phase 2　逐章依序撰寫（一章一停）

由**目前這個 session 自己**從第一章寫到最後一章：不 spawn subagent、不並行、不跳章。
順序就是大綱順序（`ch00` → `chNN` → `appendix`）。

每一章跑同一個循環：

1. **先讀原始碼**：動筆前 `Read` 該章對應的檔案與函式（Phase 0 大綱已指定），不憑印象、不憑 README。
2. **一次寫完整章**：整章一次 `Write` 成單一 `chNN.html`，寫到 `</html>` 為止才算完成，不留半成品。
3. **當場查驗**：跑 Phase 3 的每章查驗清單（用腳本，不是目視）。
4. **冷讀這一章**（在停下來回報之前）：查驗抓的是「與 repo 不符」，
   抓不到「**讀者手上少東西**」——寫章的就是剛讀完那份原始碼的 context，
   那份 context 讓缺口隱形。方法見姊妹 skill
   [`cold-read`](../cold-read/SKILL.md)。⚠ **這不違反「不用 subagent」** ——
   那條禁的是**代筆**（沒讀過原始碼的人寫章只會編）；冷讀剛好相反，
   它**只讀已完成的 HTML、不寫任何一個字**，而沒有 context 正是它的量具。
   **逐章跑，不要累積到 Phase 3**：
   詞彙的洞會沿著章鏈擴散（第 2 章沒交代的名詞，第 3–20 章都在用它），
   而且「在全書第一次出現的地方交代」這條規則，寫到哪跑到哪最省事。
   把回核後成立的項目**在本章當場修掉**，修不了的寫進第 5 步的回報。
5. **記錄查證到的事實**：結構大小、版本分界、實名 API、發現的 bug，累積成一份清單（見 Phase 3），後續章節不得與之矛盾。
6. **停下來，回報並等使用者確認**——這是本 skill 的核心節奏：
   - 一行摘要：檔名、節數、字數、引用了哪些原始碼與行號、查驗結果。
   - **冷讀結果**：回核後成立幾項、當場修了什麼、哪幾項要補在**前面的章**
     （首見處不在本章時）。
   - 本章挖到的 repo 問題，或「大綱與 repo 不符」之處（以 repo 為準，並說明大綱該怎麼修）。
   - 下一章預告：章名、對應原始碼、預計重點。
   - **然後停住**，等使用者說「繼續」才寫下一章。使用者可能要改大綱、調寫法、換順序或收工，照辦。
   - 除非使用者明講「一路寫到底不用再問」，否則**不得自行連寫兩章**。

**內容規範**（每章都適用，這是品質關鍵）：
- **所有程式碼引用逐字取自 repo**，figcaption 標注 `檔名:行號`；禁止虛構程式碼。
- code 內 `< > &` 一律 escape（C 程式的 `->` 與 `#include` 是重災區，漏掉整頁會壞）。
- 「貼一段、講一段」，解釋 why 而非複述 code；每章正文 3,000+ 中文字。
- 專有名詞保留英文原文；行文用台灣慣用技術用語（記憶體／巨集／程式）。
- 涉及版本差異的敘述，一律以 repo 的條件編譯為準，**不要憑印象**。
- 導覽列的 prev/next 依 Phase 1 凍結的全書檔名清單填寫；後面的章還沒寫也照填，最後由 `check_links.py` 驗收。

## Phase 3　查驗與一致性（教訓最多的階段）

**冷讀在 Phase 2 逐章做**（見該處第 4 步），這裡只補三件本 skill 特有的：

- **過濾要用全書尺度，而且含 `index.html`**：在**全書**第一次出現的地方交代，
  不是就地補。目錄頁扛著「這本書是什麼」，而冷讀**結構上看不到它** ——
  據此回報的「讀完不知道這在講什麼」要先打折再判。
- **渲染那一類兩支都瞎**（一片空白、字與底同色）——
  見 [`assets/svg-figures.md`](assets/svg-figures.md)，能寫成檢查的就寫進腳本。
- ⚠ **這跟本 skill「不用 subagent」不衝突。** 那條禁的是**代筆** ——
  沒讀過原始碼的人寫章只會編。冷讀剛好相反：**沒有 context 正是量具**，
  而且它只讀已完成的 HTML、不寫任何一個字。

**中斷韌性**（session limit 或 context 壓縮會打斷寫作，這是常態不是意外）：
- 因為一章一停、且整章一次寫完，中斷最多只損失「正在寫的那一章」。
- 續寫前先盤點進度：`grep -L '</html>' docs/*.html` 找出截斷的半成品——這種檔**整份重寫**，不要接在斷點後面續。
- 已通過查驗的章視為凍結，續寫時不動它們；只從下一章接手。
  ⚠ **「凍結」擋的是「重寫」，不是「回頭補一句話」。** 冷讀（第 4 步）必然會產生
  **回填**——詞彙要補在它**全書第一次出現**的那一章，而那一章通常已經凍結了。
  那種點狀補充是允許的，規矩是：**只補、不重寫；補完把那一章重驗一次**
  （查驗清單 + 連結/錨點），並在回報裡寫明「動了第 N 章的哪一處」。
  回填**只會往前流**（首見處必定 ≤ 目前這一章），所以不會影響還沒寫的章。
- 額度重置時間會出現在錯誤訊息裡；使用者想控制節奏（今天只寫兩章）就照辦。

**每章查驗清單**（寫完當章立刻做，用腳本自動驗，不是目視）：
- HTML 標籤配對平衡；`pre/code` 內無裸露 `< > &`。
- 引用程式碼 unescape 後與 repo 原始碼**逐行 diff**；figcaption 行號正確。
- 導覽連結正確；結尾三段齊全。

**跨章一致性**（單一 context 也會忘——context 一壓縮，前幾章查證的數字就不在眼前了）：
- 維護一份**事實清單**（`docs/FACTS.md`，不進最終教材）：每章寫完就追加該章查證到的結構大小、版本分界、實名 API、發現的 bug。
- 下一章動筆前先讀這份清單，敘述**不得與之矛盾**；若新查證推翻舊事實，回頭修正舊章並在清單註明。
- 發現「大綱與 repo 不符」時以 repo 為準改寫，並在該章的確認回報裡告訴使用者大綱要怎麼跟著修。
- 撰寫過程挖出的 repo 真實 bug 是寶：化為教材的 warn 框與練習題，並在最終報告向使用者建議回饋上游。

## Phase 4　收尾工程（self-contained + 全書驗收)

最後一章（含 appendix）經使用者確認後才進入本階段。

1. **內嵌資產**：跑 `scripts/inline_assets.py <docs_dir>`，把 style.css 與 enhance.js 塞進每個 HTML。
   原因：使用者常單獨複製一個 HTML 打開，外部 `<link>` 載不到就變白底黑字。腳本冪等，改了 CSS/JS 重跑即可全書更新。
2. **全書驗收**：跑 `scripts/check_links.py <docs_dir>`——內部連結無死鏈、prev/next 導覽鏈完整；再確認每檔恰好一組內嵌 style/js、以 `</html>` 結尾。
3. 最終報告：檔案清單與大小、驗收結果、寫作過程發現的 repo 問題清單；並問使用者 `docs/FACTS.md` 要保留當維護筆記還是刪除。

## 常見失誤（前車之鑑）

- 先寫內容後定模板 → 每章長相不一，返工。模板與 class 契約必須在第一章動筆前凍結。
- 相信任務說明或 README 的數字 → 一律以程式碼實算為準（sizeof、巨集展開、版本分界都要驗）。
- **手癢派 subagent 併發趕工** → 本 skill 明令不派；並行省下的時間，會在跨章矛盾與風格拼貼上加倍還回去。
- **一口氣連寫好幾章不停** → 使用者發現方向錯時已經返工一大片；每章停一次的成本，遠低於重寫五章。
- 一章分成好幾次寫 → 中斷後留下截斷的半成品，難以判斷與續寫；整章一次寫完。
- 只顧眼前這章 → 同一常數在兩章出現兩個數字最傷公信力；事實清單與回頭修正不可省。
