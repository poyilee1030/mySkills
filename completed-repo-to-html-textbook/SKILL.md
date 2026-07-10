---
name: completed-repo-to-html-textbook
description: Turn a COMPLETED source-code repository into a multi-chapter, self-contained, dark-theme HTML textbook under docs/ (one chapter per HTML file), written by parallel subagents with verbatim-verified code quotes — a batch, after-the-fact pipeline. Use when the repo is already done and the user asks to 把（寫好的）repo 一次做成教材/教學文件、generate an HTML tutorial book from an existing codebase, or 產生 docs/*.html 教材. If the user instead wants chapters written alongside ongoing PRs, use incremental-html-textbook.
---

# 完成的 repo → HTML 教材產生法（事後批次成書）

把一個**已完成**的程式碼 repo 變成一套「每章一個 HTML、深色主題、自成一體、程式碼引用逐字可驗證」的繁體中文教材。
定位：這是**事後一次成書**的批次生產線——repo 已經寫完，用平行 agent 快速覆蓋全部章節。
若教材要**跟著開發一 PR 一章地長**，請改用姊妹 skill `incremental-html-textbook`。

整個流程分五個階段，**順序不可顛倒**：大綱先核可 → 基礎建設定死模板 → 並行撰寫 → 查驗一致性 → 收尾工程。

本 skill 目錄附帶可直接複用的資產：
- `assets/style.css` — 深色主題樣式表（所有 class 契約的唯一來源）
- `assets/enhance.js` — C/GAS/shell 語法上色、`data-hot` 行強調、`«N»` 標注、自動本章目錄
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

## Phase 1　基礎建設先行（模板定死，才能並行）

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
     原始碼在 source 保持純文字，逐字 diff 不受影響——請優先用這個，不要手寫 span）
   - 終端指令 `<pre class="shell">`、GAS 組語 `<pre class="asm">`（`.S` 檔一律用這個，
     不然 C 上色會誤傷）、ASCII 圖 `<pre class="diagram">`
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
   客製圖（HTML/CSS grid/flex 版面圖優於 ASCII，可以做成可點擊跳小節）甚至互動
   widget（如分頻計算機）。規則：客製 CSS 放進該頁 `<style>` 補充（不改共用契約）、
   手工上色的 `pre` 加 `class="manual"` 讓 enhance.js 跳過、頁面仍須通過連結驗收。
   這種頁交給單一 agent 精雕，不進批次流水線。

## Phase 2　並行撰寫（Agent fan-out）

以 **每個 agent 負責 1–3 章** 分派（依對應原始碼份量：約 1,000–1,500 行原始碼或一個重章＝一個 agent）。**一次啟動 2–3 個 agent 為一波**（同一訊息內並行），一波完成、事實回灌後再派下一波——不要全書一次撒出去，跨章一致性靠波與波之間的回灌維持。

每個 agent 的 prompt 必須自足，包含：
1. 教材背景與輸出目錄；**全書章節檔名清單**（導覽連結需要）與該章的 prev/next。
2. 完整骨架與元件清單（原文貼入，不能只說「照模板」）。
3. **內容規範**（逐條列出，這是品質關鍵）：
   - 動筆前必須先 `Read` 相關原始碼；**所有程式碼引用逐字取自 repo**，figcaption 標注 `檔名:行號`；禁止虛構程式碼。
   - code 內 `< > &` 一律 escape（C 程式的 `->` 與 `#include` 是重災區，漏掉整頁會壞）。
   - 「貼一段、講一段」，解釋 why 而非複述 code；給每章正文字數下限（3,000+ 中文字）。
   - 專有名詞保留英文原文；行文用台灣慣用技術用語（記憶體／巨集／程式）。
   - 涉及版本差異的敘述，一律以 repo 的條件編譯為準，**不要憑印象**。
4. 該章的分節大綱（從 Phase 0 的大綱複製，含指定要精讀的檔案與函式）。
5. **「一次寫完一個完整檔案再寫下一個」**——這是中斷韌性的核心（見下）。
6. 回報格式：每章一行摘要（檔名、節數、字數、遇到的問題）。

## Phase 3　查驗與一致性（教訓最多的階段）

**中斷韌性**（agent 會因 session limit 集體陣亡，這是常態不是意外）：
- 判斷半成品：檔案結尾是否為 `</html>`＝該檔完整；agent 的最後訊息會透露進度。
- **用 SendMessage 喚醒原 agent 繼續**（上下文還在，不用重讀原始碼），不要重新 spawn。
- 喚醒訊息要載明現況：哪些檔已完成不可動、還缺哪些、剩餘任務是「補寫」還是「只做查驗」。
- 額度重置時間會出現在錯誤訊息裡；使用者可能想手動控制節奏（一次喚醒一個），照辦。

**每章查驗清單**（要求 agent 用腳本自動做，不是目視）：
- HTML 標籤配對平衡；`pre/code` 內無裸露 `< > &`。
- 引用程式碼 unescape 後與 repo 原始碼**逐行 diff**；figcaption 行號正確。
- 導覽連結正確；結尾三段齊全。

**跨章一致性**（fan-out 的固有風險）：
- 每個 agent 查證出的事實（結構大小、版本分界、實名 API、發現的 bug）要**回灌**到還沒動工的 agent prompt 裡，明令「不得與此矛盾」。
- agent 發現「任務說明與 repo 不符」時，以 repo 為準改寫並回報——協調者要把這些修正同步給其他章。
- 撰寫過程挖出的 repo 真實 bug 是寶：化為教材的 warn 框與練習題，並在最終報告向使用者建議回饋上游。

## Phase 4　收尾工程（self-contained + 全書驗收)

1. **內嵌資產**：跑 `scripts/inline_assets.py <docs_dir>`，把 style.css 與 enhance.js 塞進每個 HTML。
   原因：使用者常單獨複製一個 HTML 打開，外部 `<link>` 載不到就變白底黑字。腳本冪等，改了 CSS/JS 重跑即可全書更新。
2. **全書驗收**：跑 `scripts/check_links.py <docs_dir>`——內部連結無死鏈、prev/next 導覽鏈完整；再確認每檔恰好一組內嵌 style/js、以 `</html>` 結尾。
3. 最終報告：檔案清單與大小、驗收結果、寫作過程發現的 repo 問題清單。

## 常見失誤（前車之鑑）

- 先寫內容後定模板 → 每章長相不一，返工。模板與 class 契約必須在 fan-out 前凍結。
- 相信任務說明或 README 的數字 → 一律以程式碼實算為準（sizeof、巨集展開、版本分界都要驗）。
- agent 死了就重 spawn → 浪費已讀的上下文；SendMessage 喚醒即可。
- 忘記告訴 agent「一次寫完一個檔」→ 中斷後留下截斷的半成品，難以判斷與續寫。
- 只驗自己寫的章 → 跨章矛盾（同一常數兩個數字）最傷教材公信力，一致性回灌不可省。
