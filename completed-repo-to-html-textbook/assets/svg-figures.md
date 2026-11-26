# 手繪 inline SVG 圖表契約

教材的圖一律**手繪 inline SVG**：進得了 git、改得動、離線可讀、字級與配色跟著全書走。
外部圖片與截圖只在「必須呈現真實 UI」時才用。

## 什麼時候畫

值得畫的是**機制**——讀者光看文字要在腦中模擬的東西：資料流向、層級包含、時序波形、
狀態轉移、量值比較。純粹的目錄樹或欄位排列，`pre.diagram` 的 ASCII 就夠了，不必升級。

一節裡最多一張主圖。圖是為了取代三段文字，不是替文字配插畫。

## 契約 class（名稱固定，樣式由本書頁面自己定義，每個文字 class 都要寫 `fill`）

| class | 用途 |
|---|---|
| `figure.fig` | SVG 的外框容器，附深色底、圓角、窄螢幕橫向捲動 |
| `figcaption` | 圖說：寫「這張圖解釋/證明什麼」，不是重複標題 |
| `.s-lbl` | 圖內主要標籤（13px，前景色） |
| `.s-sm` | 圖內次要說明（11.5px，muted） |
| `.s-mono` | 圖內數值與座標刻度（等寬） |
| `.s-box` | 一般方框的底＋描邊 |
| `.s-key` | 圖內關鍵字／短程式碼片段（等寬，**必須自帶 `fill`**，見下） |

## 骨架

```html
<figure class="fig">
<svg viewBox="0 0 900 260" role="img" aria-label="一句話描述這張圖">
  <defs>
    <marker id="ar" markerWidth="9" markerHeight="9" refX="7" refY="3.2" orient="auto">
      <path d="M0,0 L7,3.2 L0,6.4 z" fill="var(--accent)"/>
    </marker>
  </defs>
  <rect x="30" y="40" width="160" height="80" rx="10" class="s-box"/>
  <text class="s-lbl" x="110" y="76" text-anchor="middle" font-weight="700">模組名</text>
  <text class="s-sm"  x="110" y="96" text-anchor="middle">一行補充</text>
  <line x1="192" y1="80" x2="228" y2="80" stroke="var(--accent)" stroke-width="2" marker-end="url(#ar)"/>
</svg>
<figcaption>圖 N.M — 這張圖要讀者看懂的那件事。</figcaption>
</figure>
```

## 繪圖規則

- **`viewBox` 決定座標系，寬度交給 CSS**：`viewBox="0 0 900 H"` 配 `width:100%`；
  圖內一律用 viewBox 座標思考，不寫 `width`/`height` 屬性。
  900 是估字寬用的座標系，**不是**渲染後的像素寬：頁面容器是 1080px，
  所以圖實際會等比放大約 1.2 倍（13px 的 `.s-lbl` 渲染成約 15.6px）。
  估字寬時照 viewBox 座標算就好，放大是等比的不會破版。
- **色彩＝角色**，沿用全書 legend 語意（同一個顏色在任何一章都代表同一種執行者/資料流）。
  一張圖的顏色數控制在 4 種以內。
- **文字對齊靠 `text-anchor`**（`middle` 置中、`end` 靠右），不用空白硬湊。
  框內文字先估寬：13px 中文約 13px/字、英數約 7px/字，估完再定框寬。
- **直書標籤**用 `transform="rotate(-90 x y)"`，旋轉中心填該文字自己的座標。
- 每個 `<svg>` 都要 `role="img"` 與 `aria-label`。
- 圖內不引用外部字型、外部圖片、`<foreignObject>`；顏色用 `var(--...)` 或十六進位。
- **圖內絕對不能出現 HTML-only 標籤**（`<b>` `<code>` `<span>` `<div>` `<p>` `<i>` …
  共約 47 個）。它們在 SVG 裡會觸發 HTML5 的 foreign-content **breakout**：
  解析器當場把 `<svg>` 關掉，後面全部當 HTML 讀 —— 結果是**那張圖一片空白**。
  要粗體用 `<tspan font-weight="700">`，要換色用 `<tspan class="...">`。
  ⚠ **XML parser 抓不到這件事**（`<b>` 在 XML 裡完全合法），所以「XML 驗證通過」
  不代表圖顯示得出來。這條要專門檢查標籤名。
- **每個文字 class 都要明確寫 `fill`**。沒寫的話吃 SVG 的預設值 —— **黑色**，
  在深色主題上等於隱形。而且 class 規則的優先權高於 presentation attribute：
  元素上寫 `fill="#fff"` 會被 class 裡的 `fill` 蓋掉，不是相反。
  要覆寫就用另一個 class，或 inline `style`。

## 驗收

`grep` 只夠當寫作中的快篩：

```bash
grep -c 'viewBox' page.html                     # 每張 svg 都有
grep -o '<svg[^>]*' page.html | grep -c 'role=' # 每張 svg 都有 role
grep -cE '(src|href)="http' page.html           # 應為 0：無外部資源
```

**要守得住得靠一支逐張驗的檢查器。** 現成的實作在
`incremental-html-textbook/scripts/check_book.py`（批次 skill 的 `check_links.py`
只驗連結與導覽鏈，圖表這段還沒接過去）—— 它逐張驗
`viewBox` / `role` / `aria-label`、XML 合法性、**HTML-only 標籤**、圖號與出現順序、
`marker id` 不撞，並用保守的字寬估算抓「字溢出方框」與「同列疊字」
（沒有 renderer 的環境裡這是唯一守得住版面的辦法，寧可誤報不要漏）。

⚠ **結構檢查通過 ≠ 看得見。** 上面全部通過的圖，仍然可能是一片空白（breakout）
或字與底同色（`fill` 沒寫）。**新圖要在瀏覽器裡實際看一眼**；
凡是能寫成檢查的（breakout 標籤集、沒有 `fill` 的文字 class）就寫進腳本，
不要靠眼睛守 —— 眼睛會漏，而且下一個人不會知道要看什麼。

## 常見失誤

- 文字溢出方框——沒估字寬就定框寬；改框寬或縮到 `.s-sm`，不要讓字被切掉。
- 省略 `viewBox` → 頁面一縮放圖就爆版。
- 一張圖塞滿整個系統 → 拆成兩張，各自回答一個問題。
- 用 `<img>` 外連或貼截圖 → 單檔自足失效，且日後改不動。
- 圖說重複標題（「圖 3 — 架構圖」）→ 圖說要寫這張圖的**結論**。
- 圖內用 `<b>`／`<code>` 做強調 → **整張圖不顯示**，而且 XML 驗證照樣過。用 `<tspan>`。
- 新增文字 class 卻沒給 `fill` → 預設黑字，在暗色底上隱形。
- 只跑過結構檢查就交章 → 截圖看過，或明講「請打開看一眼」。
