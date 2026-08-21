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

## 模板策略（與批次流水線相反）

- **每頁單檔自足**：CSS/JS 全部 inline、無外部資源、離線單檔可讀。刻意不用共用
  style.css——每章允許為內容發明客製元件，共用契約會變成枷鎖。
- 第一章手工精雕後即成樣板；之後**新章複製「最近一章」再改**（不是永遠複製第一章，
  讓樣板的改良沿鏈傳承）。
- 複製後第一件事：**刪掉上一章特有、本章用不到的 CSS 元件**（否則死 CSS 沿鏈累積）。
- 全書固定的視覺語言不可漂移：「色彩＝執行者」legend（每個顏色固定代表一種執行者，
  如 CPU／組語 stub／C／外部硬體）、pagenav、hero、常見錯誤格網的樣式與語意全書一致。
- **機制圖一律手繪 inline SVG**（資料流、層級、時序、狀態轉移、量值比較），
  配 `viewBox` + `width:100%`、`role="img"`、圖說寫結論。畫法、契約 class 與驗收指令見
  姊妹 skill 的 [`../completed-repo-to-html-textbook/assets/svg-figures.md`](../completed-repo-to-html-textbook/assets/svg-figures.md)——
  那份圖表契約兩個 skill 共用，本 skill 只是把 CSS 貼進每頁而非連結共用樣式表。

## 章節骨架（實戰驗證過的形狀）

1. **hero**：step 徽章、一段 lead（這一步做了什麼、為什麼重要）、chips 列出動到的
   檔案（新增檔標色）。
2. **為什麼需要這一步**：先講痛點與動機，再講機制。
3. **全景旅程圖**：一次典型事件經過的每一站（如「一個 tick 的完整旅程」），
   手繪 SVG、色彩＝執行者，方框可點跳到對應小節。
4. **分節深入**：「貼一段、講一段」，解釋 why 而非複述 code。概念值得的話為它
   發明**客製圖**（手繪 inline SVG）甚至**互動 widget**
   （如分頻計算機）——內容決定元件，不是元件庫決定內容。
5. **模組分工**：依賴方向圖、初始化順序、與上一步的關係。
6. **驗證：實測輸出逐行標注**：貼真跑出來的輸出，行尾放圓形標記、下方逐點對照解讀
   （每一點說明「這行證明了什麼」）。
7. **常見錯誤格網**：每格「症狀 → 後果 → 正解」。
8. **小結與下一步**＋自我測驗（`<details>` 摺疊題，向批次 skill 借的形式）。
9. **pagenav**：頂部與底部各一組（← 前章｜目錄｜後章 →）。

## 真實性鐵律

- 程式碼快照允許**教學式節錄**（省略號、只留重點行），但留下的每一行都必須與
  repo 現碼一致，並標注出處檔名；重點行用行級強調（底色＋左邊條）釘住讀者視線。
- 終端輸出、映像大小、各種數字一律**實跑實算**，禁止手寫「應該長這樣」的想像輸出。
- 章內的行為宣稱（「順序反了會 X」）要嘛親測過，要嘛明確標示是推論。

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

然後跑 `scripts/check_book.py <docs_dir>` 全書驗收：死鏈、相鄰章互連各 ≥2 處
（頂部＋底部）、每章回目錄 ≥2 處、每檔以 `</html>` 結尾。

## 常見失誤（前車之鑑）

- 忘了回頭改前一章的 next——或只改了頂部忘了底部。`check_book.py` 抓得到。
- 後續 PR 改了 code、docs 快照沒同步 → 教材公信力最大殺手，見「快照同步」。
- 輸出用想像的而不是實跑的 → 之後任何人重跑對不上，整章可信度歸零。
- 複製上一章當樣板時，把該章特有的元件 CSS 一起帶著不刪。
- code 還沒驗證通過就開始寫章 → code 一改全章返工。
- 章、index 卡片、ROADMAP 三處要動，漏一處（跑 checklist，不靠記憶）。
