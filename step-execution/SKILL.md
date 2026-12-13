---
name: step-execution
description: 執行 ROADMAP 上的一個 step(step = branch = PR):讀基準 → 開分支 → 先寫測試 → 實作 → 對照基線驗證 → 文件同步 → 寫教學頁(artifact 風格 HTML,存成 docs/stepNN.html)→ 開 PR → `/code-review medium` 自審、修正 → 合併。當使用者說「做 Step N」「照 ROADMAP 開 step-N」「繼續下一個 step」時使用。與 project-bootstrap 銜接:bootstrap 產出 ROADMAP 與 step-1,本 skill 負責之後每一個 step。
---

# 執行一個 ROADMAP step(step-execution)

目標產出:一個可合併的 PR——驗收證據貼在 PR 描述、ROADMAP 打勾、
行為改變對照基線可逐筆歸因。

與專案 CLAUDE.md 衝突時以 CLAUDE.md 為準。

> 驗收證據與踩坑的落腳處由 repo 慣例決定(PR 描述、`docs/baseline.md` 之類);
> repo 沒有規定就只貼 PR 描述。
> **教學頁在第 6 步寫**:載入 `incremental-html-textbook` skill,照它的做法寫一章
> artifact 風格的 HTML,存成 repo 裡的 `docs/stepNN.html`。不發佈到 claude.ai、不跑 `cold-read`。

## 1. 讀基準(寫任何程式碼之前)

1. 讀 ROADMAP 該 step 的**內容 checklist 與驗收標準**;確認每項驗收量測
   的是哪一端(下游系統的輸出端優先;下游還不存在時,退而量自家輸出,
   但 ROADMAP 必須有未來 step 在真下游收口)。
2. 讀**前一步的驗收證據與踩坑紀錄**(在哪照 repo 慣例找:PR 描述、
   `docs/baseline.md` 之類):基線數據是本 step 的對照組,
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

## 3. 測試先於實作(TDD)

**先寫會紅的測試,再寫最少的碼讓它綠。** 不是實作完成後補測試。

兩類分開處理:

- **規格已存在的** —— 結束碼契約、跨模組的欄位/白名單、資料格式、CLI 介面、
  ROADMAP 已經寫死的驗收標準。這些在動手之前就寫得出來,**沒有例外,一律先寫**。
- **門檻要靠實測才知道的** —— 容差、取樣間隙、效能界線。先寫測試把**性質**寫死
  (「每一筆都要落在文件記載的界線內」),常數留 placeholder 讓它紅,
  跑完真實資料再填。**仍然是 red 先於 green**,不是事後補。

**提交前確認每條測試都真的紅過一次。沒紅過的測試不算數。**

⚠ 事後補測試有一個固定的失敗模式:**測試照著實作長,於是抄了同一個漏洞**。
照實作長出來的測試發現不了實作漏掉什麼 —— 尤其是**跨模組的契約**
(producer 會產出什麼 vs consumer 認得什麼)。要抓那一類,測試得從
**對方的規格或原始碼**去長,不是從自己這邊的實作。

## 4. 驗證(對照基線,不是只看新行為)

1. 跑第 3 步先寫好的那批單元測試 —— 現在應該全綠。
2. E2E 用**上一步入庫的編排腳本**重跑(只加不換),兩件事分開驗:
   - **行為改變恰如預期**:差異要能逐筆歸因到本 step 的改動
     (例:輸出 500→497,少的 3 筆正是基線記錄的那 3 筆假原點);
   - **基線不回歸**:其餘指標落在基線存證寫明的容差內;
     基線沒寫容差就本輪量測後補寫回去。
3. 編排腳本的改動與新踩的坑修進**腳本本體**並入庫(`scripts/`)——
   坑只記在文件裡等於下輪重踩。
4. 腳本自我終結:timeout + trap;訊號送 process group
   (`setsid` + `kill -- -$PGID`)或 `pkill` 直接找 binary,
   不打 wrapper/launcher 的 PID(不會轉發);
   退出前 `pgrep` 驗證無殘留才准 exit 0。

## 5. 文件同步(隨 PR,不欠帳)

1. ROADMAP:本 step checklist 打勾;實作中裁決的決策(方向、取捨)
   回寫決策記錄。
2. 基線與踩坑:本 step 的驗收數字、對照方法與容差、踩到的坑
   (寫「**原本以為**什麼」而不只是「正解是什麼」),
   追加到 repo 慣例指定的落腳處——下一個 step 的第 1 步要讀它。
3. README 進度**照實寫**:哪段驗證過、哪段還沒;已知坑清單同步。
4. memory / CLAUDE.md:進度快照、新慣例、可重用的新坑。

## 6. 寫教學頁(artifact 風格,存成 stepNN.html)→ 開 PR → 自審 → 合併

**寫章、開 PR 之前不審 code。** code review 在 PR 開出**之後**由同一個 session
跑一次 `/code-review medium`(見 6.3)。自審的盲點是寫 code 的那份 context
看不見自己的缺陷,所以每條 finding 都要回頭讀 code 判斷,不能因為「我寫的時候想過」就駁回。

### 6.1 寫章:載入 `incremental-html-textbook`

code 驗證通過、文件同步完成之後,**用 Skill 工具載入 `incremental-html-textbook`**,
照它寫本 step 的教學章。寫章的規則(設計、暗色 1080px、真實性鐵律、章節骨架、
接進目錄與前後章、`check_book.py`、渲染要請人眼看)**只維護在那支 skill 裡**,這裡不重述。

本 skill 只補兩點銜接:

- 由**寫 code 的同一個 session** 寫章,不派 subagent 代筆。
- 檔名照 repo 慣例(例如 `docs/stepNN.html`);repo 沒有教材慣例就問使用者要不要寫、
  放哪裡,不要自己發明。

### 6.2 開 PR

驗收證據(指令輸出/數據表/截圖)貼 PR 描述;PR 管道照 repo 慣例
(CLAUDE.md / memory 記載,例如 token 走 API 而非 gh)。

**PR 開出 ≠ 完工**:接著做 6.3 的自審與合併。

### 6.3 自審 → 修正 → 合併

1. 用 Skill 工具跑 `/code-review medium`(審 PR branch 對 main 的 diff)。
2. 每條 finding 回頭讀 code 判斷合不合理(能寫測試或實驗證明就證明):
   - 合理、在本 step 範圍內:當場修(先補會紅的測試)、重驗、重新對齊章的節錄,push 到 PR branch;
   - 不合理:寫明理由(哪一行、為什麼不會發生);
   - 行為級或範圍外:排進後續 step(ROADMAP / phase 檔記下)。
3. PR 描述追加「自審結果」:每條 finding 一行(採納 / 不採納 / 排到 Step N + 一句理由)。
4. 修正後基線紀錄、坑單、程式註解與實測結果不留矛盾;原標注「留待之後修」的項目若提前修掉,
   原記錄標注結案。
5. 合併 PR(PR 管道照 repo 慣例,merge commit),不用再問使用者。例外:修正要人在硬體旁才能重驗時,
   先問使用者再合併。

**合併之後還有一步**:把本章釘在合併 commit(節錄、測試數、實跑輸出),
照 `incremental-html-textbook` 的「章停在當時」,用一個只改 docs 的 commit 做
(repo 允許的話直接進 main)。不做的話,下一個 step 一改 code,這章就悄悄變成新版。
反過來,本 step 改到前面章節錄的檔案時,**不回頭改舊章**——它們已經釘在各自的版本。

## 完工檢查

- [ ] **測試先於實作**:每條都真的紅過一次,不是照著實作抄的
- [ ] 驗收標準全數通過,證據在 PR 描述
- [ ] 行為差異逐筆歸因到本 step 改動;其餘指標在基線容差內
- [ ] 編排腳本入庫且自我終結(退出前 pgrep 無殘留)
- [ ] ROADMAP 打勾、基線與踩坑紀錄已追加、README 照實、
      memory / CLAUDE.md 更新
- [ ] 教學章由同一個 session 載入 `incremental-html-textbook` 寫成,存成 `docs/stepNN.html`,
      並通過那支 skill 的新章上線 checklist(導覽、目錄卡片、`check_book.py`)
- [ ] 渲染沒有人眼看過就在 PR 描述明講,不當成驗過
- [ ] PR 開出後同一個 session 跑過 `/code-review medium`,findings 已分流、合理的已修並重驗,
      「自審結果」在 PR 描述,PR 已合併
- [ ] 合併後,本章已釘在合併 commit(只改 docs 的 commit)
