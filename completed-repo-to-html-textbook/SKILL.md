---
name: completed-repo-to-html-textbook
description: Turn a COMPLETED source-code repository into a multi-chapter HTML textbook under docs/ (one chapter per HTML file, each designed artifact-style as a self-contained dark-theme 1080px page but saved locally, never published to claude.ai, no cold-read), written sequentially chapter-by-chapter by this session itself (no subagent ghost-writing, no fan-out of the writing), pausing after every chapter for the user to confirm before continuing, with verbatim-verified code quotes. Use when the repo is already done and the user asks to 把（寫好的）repo 做成教材/教學文件、generate an HTML tutorial book from an existing codebase, or 產生 docs/*.html 教材. If the user instead wants chapters written alongside ongoing PRs, use step-execution (it writes one chapter per step).
---

# 完成的 repo → HTML 教材產生法（事後逐章成書）

把一個**已完成**的程式碼 repo 變成一套「每章一個 HTML、深色主題、自成一體、程式碼引用逐字可驗證」的繁體中文教材。
每一頁用 **artifact 的做法**設計（設計指引來自 `Artifact` 工具的 quickstart），但**不發佈到 claude.ai**，
寫成完整的單檔 HTML 存在 `docs/`；**不跑 `cold-read`**。
定位：repo 已經寫完，**由目前這個 session 自己按章節順序一章一章寫**，每寫完一章就停下來讓使用者確認再繼續。
若教材要**跟著開發一 PR 一章地長**，請改用 `step-execution`（它在每個 step 的 PR 裡寫一章 `docs/stepNN.html`）。

**不要派 subagent**：本 skill 全程單一 context 執行，不用 Agent／Task／Workflow fan-out，也不做並行。
理由：跨章一致性（同一個常數、同一套術語、同一種圖例語意）由同一個 context 從頭寫到尾最可靠；
而且每章之間的確認點，讓使用者能在方向走偏時只損失一章，而不是整批返工。

整個流程分五個階段，**順序不可顛倒**：大綱先核可 → 基礎建設定死模板 → 逐章撰寫（每章一停） → 查驗一致性 → 收尾工程。

本 skill 目錄附帶的資產：
- `assets/svg-figures.md` — 手繪 inline SVG 圖的畫法與驗收（圖表的唯一來源）。
  圖內的 class 名稱（`.s-lbl` `.s-sm` `.s-mono` `.s-box` `.s-key`）**照舊沿用**，樣式由本書頁面自己定義
  （每個文字 class 都要寫 `fill`）。畫法與防呆（`viewBox`、`role`、圖內不放 HTML-only 標籤）照舊適用
- `scripts/check_links.py` — 內部連結、prev/next 導覽鏈、單檔自足的驗收
- `assets/style.css`、`assets/enhance.js`、`scripts/inline_assets.py` — 舊版共用樣式與內嵌腳本，
  **本 skill 與 `incremental-html-textbook` 都不再使用**；保留給用舊做法寫成的書
  （它們改了共用樣式後要重新內嵌時用）

## Phase 0　探勘與大綱（先做，等使用者核可才動工）

1. 探勘 repo：`find` 列檔案、`wc -l` 算行數、讀 README 與最近 git log、grep 出 operation tables／關鍵結構。目標是回答「這個 repo 能教什麼」。
2. 設計大綱的原則：
   - **每一章必須對應真實的檔案與函式**，不寫空中樓閣；章名旁標注「對應原始碼：xxx.c」。
   - **具象先於抽象**：先讓讀者用 userspace 工具（hexdump、strace）「親眼看過」資料結構，再進入抽象層（例：先磁碟格式與 mkfs，後 kernel 內部）。
   - 教學價值最高的子系統給最重的篇幅。
   - 主動找「文件與程式碼不一致」之處——這是教材的黃金素材（「讀 code 不盡信文件」專欄、修正練習題）。
   - 固定收尾：最後一章是總結章，含三級實作題庫（入門／進階／挑戰）、名詞對照與速查表。**不寫附錄**（不產出 `appendix.html`）。
3. 把大綱呈給使用者核可後，同時存成 `docs/outline.html`（與教材同模板）。

## Phase 1　基礎建設先行（模板定死，才能逐章複製）

**在產生任何章節內容之前**，先把全書的頁面樣板設計好並凍結：

1. **取得設計指引**：用 `Artifact` 工具的 `action: "quickstart"`（`intent: "other"`）
   取得頁面設計指引（或載入 `artifact-design` skill），照它為**這本書的主題**設計配色與字型。
   **不要呼叫 publish**，頁面只存在 `docs/`。以下幾點以本 skill 為準、蓋過那份指引：
   - **只做暗色主題**：`:root` 直接放暗色 token、`color-scheme: dark`，
     不寫亮色主題與 `prefers-color-scheme` 切換。
   - **以桌面瀏覽器閱讀為準**，不要求手機寬度可讀。
   - **頁面寬度統一 1080px**：最外層容器 `max-width: 67.5rem`、置中，左右各留 `1.25rem`。
     正文段落、終端輸出、寬表格、機制圖都用滿這個寬度，**段落不另外限寬**
     （限在約 70ch／46rem 時右邊空掉三分之一，讀者回報過）。
   - 外部資源只用 Google Fonts（要有 fallback 字型）；其餘 CSS / JS 全部 inline，離線也能讀。
   - 因為不經過平台包裝，每頁都寫成**完整的 HTML 文件**：`<!DOCTYPE html>`、`<html lang="zh-Hant">`、
     `<head>`（charset、viewport、`<title>`）、`<body>`。
2. **先做樣板頁**：把設計落成 `docs/index.html`（課程總覽：目標、預備知識、章節目錄、
   學習路徑、版本聲明——記下教材對應的 commit hash）。它的 `<style>`、配色 token、
   字型、元件 class 與小段 JS（如需要）就是全書樣板，**之後每章複製這一份，不各自重新設計**。
   改樣板要全書一起改。
3. 檔名規則：`ch00.html` … `chNN.html`，沒有 `appendix.html`。
4. 每章都要有的結構：
   - 頂部與底部各一組導覽 `<nav class="chapnav">`：`index.html`、前一章、後一章
     （`check_links.py` 只看這個 class 裡的連結，首末章例外）。
   - 章首：書名、`第 N 章　章名`、兩三句導言。
   - 正文以 `<h2>N.1　節標題</h2>` 分節；頁尾放出處聲明。
5. 樣板要提供的元件（名稱由你定，全書一致即可）：
   - **程式碼引用**：外框標 `檔名:起–迄行 — 函式名()`，內文逐字取自 repo；
     教學重點行要有行級強調（底色＋左邊條）。
   - **程式碼引用顯示原始碼行號**：第 i 行（0 起算）的行號＝外框標的起始行＋i，和行級強調用同一個規則，
     讀者看到的行號就是原始檔的行號。行號用 `::before { content: attr(data-n) }` 畫、加
     `user-select: none`，複製程式碼時不會帶到行號；行號欄寬依最大行號的位數（`ch`）定。
     用小段 JS 在 `DOMContentLoaded` 時加（排在上色與行級強調之後，強調行的 span 要包住行號）。
   - **指令與輸出分開標**：「讀者要貼上執行的指令」和「輸出」用兩種不同的樣式，
     章裡要讀者跑的指令才數得出來。
   - **標注版終端輸出**：輸出行尾放圓形編號，下方逐點解讀「這行證明了什麼」；輸出必須是真跑出來的。
   - **機制圖一律手繪 inline SVG**（資料流、層級、時序、狀態轉移、量值比較），
     畫法見 [`assets/svg-figures.md`](assets/svg-figures.md)。全書統一「**色彩 = 執行者**」
     語意（如 CPU／組語 stub／C／外部硬體各一色），附圖例。目錄樹這類純文字排列用等寬 pre 就好。
   - 提示框（說明／警告／動手做／重點回顧）、表格（外包橫向捲動容器）、
     並排小卡、自我測驗（`<details>` 摺疊題）。
6. 每章固定收尾三段：重點回顧 → 自我測驗（3–5 題）→ 延伸閱讀（真實存在的資源）。
7. **重章升級出口**：教學價值最高的一兩章，允許替核心概念設計客製圖（可點擊跳小節的 SVG）
   甚至互動 widget（如分頻計算機、狀態模擬器）。客製 CSS/JS 寫在該頁裡，不改全書樣板；
   模擬元件要在頁面上標明「模擬」，不能看起來像實機輸出；頁面仍須通過連結驗收。
   這種章寫起來慢得多，動工前先向使用者說明會多花的時間。

## Phase 2　逐章依序撰寫（一章一停）

由**目前這個 session 自己**從第一章寫到最後一章：不 spawn subagent、不並行、不跳章。
順序就是大綱順序（`ch00` → `chNN`）。

每一章跑同一個循環：

1. **先讀原始碼**：動筆前 `Read` 該章對應的檔案與函式（Phase 0 大綱已指定），不憑印象、不憑 README。
2. **一次寫完整章**：整章一次 `Write` 成單一 `chNN.html`，寫到 `</html>` 為止才算完成，不留半成品。
3. **當場查驗**：跑 Phase 3 的每章查驗清單（用腳本，不是目視），並跑 `scripts/check_links.py docs`。
4. **記錄查證到的事實**：結構大小、版本分界、實名 API、發現的 bug，累積成一份清單（見 Phase 3），後續章節不得與之矛盾。
5. **停下來，回報並等使用者確認**——這是本 skill 的核心節奏：
   - 一行摘要：檔名、節數、字數、引用了哪些原始碼與行號、查驗結果。
   - 新名詞是否都在**全書第一次出現**的地方交代了；若首見處在前面的章，說明補在哪一章的哪一處。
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
- 新名詞在**全書第一次出現**的那一章交代，不要等到後面才補。

## Phase 3　查驗與一致性（教訓最多的階段）

**渲染要請人眼看**：腳本只能驗結構，一片空白的圖、與底同色的字它看不出來。
沒在瀏覽器裡看過就在回報裡明講「請打開看一眼」，不要寫成自己驗過了。

**中斷韌性**（session limit 或 context 壓縮會打斷寫作，這是常態不是意外）：
- 因為一章一停、且整章一次寫完，中斷最多只損失「正在寫的那一章」。
- 續寫前先盤點進度：`grep -L '</html>' docs/*.html` 找出截斷的半成品——這種檔**整份重寫**，不要接在斷點後面續。
- 已通過查驗的章視為凍結，續寫時不動它們；只從下一章接手。
  ⚠ **「凍結」擋的是「重寫」，不是「回頭補一句話」。** 寫後面的章時常會發現
  需要**回填**——詞彙要補在它**全書第一次出現**的那一章，而那一章通常已經凍結了。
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

## Phase 4　收尾工程（全書驗收）

最後一章經使用者確認後才進入本階段。

1. **全書驗收**：跑 `scripts/check_links.py <docs_dir>`——內部連結無死鏈、prev/next 導覽鏈完整、
   每檔單檔自足（沒有外部樣式表或外部腳本，Google Fonts 除外）、以 `</html>` 結尾。
2. 確認全書仍是同一份樣板：各頁 `<style>` 的共用部分一致（例如 diff 掉每章客製段落後比對）。
3. 最終報告：檔案清單與大小、驗收結果、寫作過程發現的 repo 問題清單、哪些頁還沒人眼看過；
   並問使用者 `docs/FACTS.md` 要保留當維護筆記還是刪除。

## 常見失誤（前車之鑑）

- 先寫內容後定模板 → 每章長相不一，返工。樣板（`index.html` 的樣式與元件）必須在第一章動筆前凍結。
- 每章各自重新設計一次頁面 → artifact 的指引鼓勵為主題設計，但一本書要的是同一個樣子；設計只在 Phase 1 做一次。
- 把頁面發佈到 claude.ai → 本 skill 的產出只存在 `docs/`。
- 相信任務說明或 README 的數字 → 一律以程式碼實算為準（sizeof、巨集展開、版本分界都要驗）。
- **手癢派 subagent 併發趕工** → 本 skill 明令不派；並行省下的時間，會在跨章矛盾與風格拼貼上加倍還回去。
- **一口氣連寫好幾章不停** → 使用者發現方向錯時已經返工一大片；每章停一次的成本，遠低於重寫五章。
- 一章分成好幾次寫 → 中斷後留下截斷的半成品，難以判斷與續寫；整章一次寫完。
- 只顧眼前這章 → 同一常數在兩章出現兩個數字最傷公信力；事實清單與回頭修正不可省。
