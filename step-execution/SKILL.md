---
name: step-execution
description: 執行 ROADMAP 上的一個 step(step = branch = PR):讀基準 → 開分支 → 實作 → 對照基線驗證 → detail 頁與文件同步 → self-review → 開 PR。當使用者說「做 Step N」「照 ROADMAP 開 step-N」「繼續下一個 step」時使用。與 project-bootstrap 銜接:bootstrap 產出 ROADMAP 與 step-1,本 skill 負責之後每一個 step。
---

# 執行一個 ROADMAP step(step-execution)

目標產出:一個可合併的 PR——驗收證據貼在 PR 描述、`docs/stepN-detail.html`
隨 PR、ROADMAP 打勾、行為改變對照基線可逐筆歸因。

## 1. 讀基準(寫任何程式碼之前)

1. 讀 ROADMAP 該 step 的**內容 checklist 與驗收標準**;確認每項驗收量測
   的是哪一端(下游系統的輸出端優先;下游還不存在時,退而量自家輸出,
   但 ROADMAP 必須有未來 step 在真下游收口)。
2. 讀**前一步 detail 頁的驗收證據與踩坑**:基線數據是本 step 的對照組,
   坑單是地雷圖——特別注意坑的「變體」,同族問題常換個位置再出現
   (例:系統 setup.bash 吃 `set -u` 修了,workspace 的 install/setup.bash
   又踩一次)。
3. 讀 CLAUDE.md / README / memory 的環境慣例(build 指令、環境變數、
   PR 流程)。CLAUDE.md 缺漏就先補,再開工。

**硬規則**:修正前行為的量化基準不存在時,先補量基線再動手——
沒有對照組,「修好了」無法證明。

## 2. 開分支與範圍紀律

1. 一個 step = 一個 branch(`step-N`)= 一個 PR;
   PR 標題 `step-N: <一句話目標>`。
2. **範圍紀律**:實作中發現的本 step 範圍外缺陷,記錄成清單、
   排進 ROADMAP 後續 step,不順手修——step 之間的二分性
   (基線 PR vs 行為 PR)是事後排查的依據,不因「順手」破功。

## 3. 驗證(對照基線,不是只看新行為)

1. 驗收標準指定的單元測試先寫先跑。
2. E2E 用**上一步入庫的編排腳本**重跑(只加不換),兩件事分開驗:
   - **行為改變恰如預期**:差異要能逐筆歸因到本 step 的改動
     (例:輸出 500→497,少的 3 筆正是基線記錄的那 3 筆假原點);
   - **基線不回歸**:其餘指標落在基線存證寫明的容差內;
     基線沒寫容差就本輪量測後補寫回去。
3. 編排腳本的改動與新踩的坑修進**腳本本體**並入庫(`scripts/`),
   detail 頁記錄始末——坑只記文件等於下輪重踩。
4. 腳本自我終結:timeout + trap;訊號送 process group
   (`setsid` + `kill -- -$PGID`)或 `pkill` 直接找 binary,
   不打 wrapper/launcher 的 PID(不會轉發);
   退出前 `pgrep` 驗證無殘留才准 exit 0。

## 4. 文件同步(隨 PR,不欠帳)

1. `docs/stepN-detail.html`:動筆前**先用 Skill 工具載入
   `incremental-html-textbook`**,照它的規範寫這一章——
   code 驗證通過才動筆、真實性鐵律(輸出實跑實算、節錄與現碼一致)、
   常見錯誤素材取自本 step 真踩過的坑、收尾連動(前章導覽/目錄/進度檔)。
   **repo 既有慣例優先**於該 skill 的通用預設:模板與章節結構照
   CLAUDE.md(例:複製共用模板、色票勿改、六章節必含——
   目標/背景知識/實作步驟/驗收證據/踩坑記錄/參考資料);
   該 skill 提到的設施(index 卡片、check_book.py)repo 沒有就不硬套。
   背景知識寫 ROADMAP 指定給本 step 的教學主題,寫給三個月後的自己。
2. ROADMAP:本 step checklist 打勾;實作中裁決的決策(方向、取捨)
   回寫決策記錄。
3. README 進度**照實寫**:哪段驗證過、哪段還沒;已知坑清單同步。
4. memory / CLAUDE.md:進度快照、新慣例、可重用的新坑。

## 5. Self-review → 開 PR

1. 開 PR 前先做一輪 reviewer 級自審:正確性、慣例一致性、
   介面語意(單位/尺度、座標系、時間戳、QoS/可靠性模式)、
   腳本品質(冪等 / fail loud / 自我終結)。
2. 發現項分流:本 step 範圍內的當場修並重驗;行為級的排後續 step。
3. 開 PR:驗收證據(指令輸出/數據表/截圖)貼 PR 描述;
   PR 管道照 repo 慣例(CLAUDE.md / memory 記載,例如 token 走 API
   而非 gh)。

**PR 開出 ≠ 完工**:等 review / 合併;review 修正後,detail 頁、坑單、
程式註解與實測結果不留矛盾;原標注「留待之後修」的項目若提前修掉,
原記錄標注結案。

## 完工檢查

- [ ] 驗收標準全數通過,證據在 PR 描述
- [ ] 行為差異逐筆歸因到本 step 改動;其餘指標在基線容差內
- [ ] 編排腳本入庫且自我終結(退出前 pgrep 無殘留)
- [ ] detail 頁照 `incremental-html-textbook` 規範寫成(真實性鐵律、
      收尾連動),六章節完整,教學主題照 ROADMAP 指定
- [ ] ROADMAP 打勾、README 照實、memory / CLAUDE.md 更新
- [ ] self-review 已做且發現項已分流(當場修 / 排後續 step)
