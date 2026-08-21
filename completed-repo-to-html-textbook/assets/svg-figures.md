# 手繪 inline SVG 圖表契約

教材的圖一律**手繪 inline SVG**：進得了 git、改得動、離線可讀、字級與配色跟著全書走。
外部圖片與截圖只在「必須呈現真實 UI」時才用。

## 什麼時候畫

值得畫的是**機制**——讀者光看文字要在腦中模擬的東西：資料流向、層級包含、時序波形、
狀態轉移、量值比較。純粹的目錄樹或欄位排列，`pre.diagram` 的 ASCII 就夠了，不必升級。

一節裡最多一張主圖。圖是為了取代三段文字，不是替文字配插畫。

## 契約 class（定義在 `style.css`，直接用）

| class | 用途 |
|---|---|
| `figure.fig` | SVG 的外框容器，附深色底、圓角、窄螢幕橫向捲動 |
| `figcaption` | 圖說：寫「這張圖解釋/證明什麼」，不是重複標題 |
| `.s-lbl` | 圖內主要標籤（13px，前景色） |
| `.s-sm` | 圖內次要說明（11.5px，muted） |
| `.s-mono` | 圖內數值與座標刻度（等寬） |
| `.s-box` | 一般方框的底＋描邊 |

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
- **色彩＝角色**，沿用全書 legend 語意（同一個顏色在任何一章都代表同一種執行者/資料流）。
  一張圖的顏色數控制在 4 種以內。
- **文字對齊靠 `text-anchor`**（`middle` 置中、`end` 靠右），不用空白硬湊。
  框內文字先估寬：13px 中文約 13px/字、英數約 7px/字，估完再定框寬。
- **直書標籤**用 `transform="rotate(-90 x y)"`，旋轉中心填該文字自己的座標。
- 每個 `<svg>` 都要 `role="img"` 與 `aria-label`。
- 圖內不引用外部字型、外部圖片、`<foreignObject>`；顏色用 `var(--...)` 或十六進位。

## 驗收

寫完當章跑：

```bash
grep -c 'viewBox' page.html                     # 每張 svg 都有
grep -o '<svg[^>]*' page.html | grep -c 'role=' # 每張 svg 都有 role
grep -cE '(src|href)="http' page.html           # 應為 0：無外部資源
```

## 常見失誤

- 文字溢出方框——沒估字寬就定框寬；改框寬或縮到 `.s-sm`，不要讓字被切掉。
- 省略 `viewBox` → 頁面一縮放圖就爆版。
- 一張圖塞滿整個系統 → 拆成兩張，各自回答一個問題。
- 用 `<img>` 外連或貼截圖 → 單檔自足失效，且日後改不動。
- 圖說重複標題（「圖 3 — 架構圖」）→ 圖說要寫這張圖的**結論**。
