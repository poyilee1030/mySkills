---
name: chapter-to-narrated-video
description: 把教學章(docs/*.html)、文件或一段 code 做成有中文旁白與字幕的教學影片(MP4):讀完來源 → 寫旁白當時間軸 → 程式畫動畫 → 語音合成 → 自動檢查與看圖 → 渲染。當使用者說「把這章做成影片」「做 stepNN 的 complete 版影片」「影片教學」「配音講解影片」,或要修改這樣做出來的影片時使用。多支影片預設在同一個對話裡一支一支依序做,不使用 subagent。
---

# 把教學章做成有旁白的影片(chapter-to-narrated-video)

目標產出:一支 1080p MP4,旁白、字幕、畫面同步,有章節標記,講的每件事都能對回來源。

做法的核心:**旁白就是時間軸**。先寫旁白並合成語音,拿到每一句開始的秒數(提示),
畫面再跟著提示動;每一格都由「時間 → 畫面」的函式畫出來,所以能分段平行渲染、只重畫改過的場。

與專案 CLAUDE.md 衝突時以 CLAUDE.md 為準。

## 規則(先看這裡)

1. **預設不使用 subagent**:不開 Agent、fork、Workflow,讀來源、寫旁白、畫動畫、看圖都在這個對話裡自己做。
   使用者在這次明講要用才用。
2. **多支影片一支一支依序做**:這一支渲染完、檢查通過、回報了,才開始讀下一支的來源。
   不同時開兩支,也不為了省時間把後面幾支先寫一半。每完成一支用兩三句話回報(路徑、長度、要留意的),接著做下一支,不用等使用者回答。
3. **預設做完整版**:來源的每一節都講到,長度不限,以講清楚為準。使用者說要短版、試做才縮。
4. **工作目錄預設放在來源 repo 底下的 `step_videos/`,納入版控**:旁白稿、畫面、引擎、實驗都 commit;`.gitignore` 擋掉 `*.mp4`,
   以及能重建的 `build/`、`venv/`(一章約 500 MB,`voice.wav` 單檔就超過 GitHub 的 100 MB 上限)。每完成一支就 commit 那一章的原始檔(照 repo 的慣例),push 等使用者說。
   來源不在 git repo 裡、或 repo 不是使用者自己的,才放 `~/step_videos/`。來源(HTML、程式碼)一律不改;來源寫錯時在影片裡更正(見第 3 節)。
5. **旁白文字會送到微軟**(edge-tts 是非官方工具,要連網)。來源是公開教材或使用者已經同意過就直接做;
   來源像是公司內部或私人內容、又沒談過這件事,先問。不能外傳時改用離線合成(Piper、Kokoro)或請使用者錄音。
6. 自己聽不到聲音、也沒辦法像人一樣連續看完影片。這兩件事在回報裡說清楚,不要寫成「聽過沒問題」。

## 1. 準備工作目錄

`<S>` 是這個 skill 的目錄,`<W>` 是工作目錄(預設 `<repo>/step_videos`)。工作目錄已經有 `engine/` 就沿用,不要重複複製(蓋掉會讓舊章的快取全部失效)。

```bash
mkdir -p <W> && cp -r <S>/assets/engine <W>/ && cp <S>/assets/gitignore <W>/.gitignore && cp <S>/assets/gitattributes <W>/.gitattributes
bash <W>/engine/setup.sh      # 建 venv、檢查 ffmpeg / Chrome / node / 字型,最後印出 PY=…
```

兩個系統用同一套指令,`setup.sh` 會自己分辨系統,缺什麼就列出來。要先裝好的:

| | Linux(Debian/Ubuntu) | Windows(Git Bash,不需要 WSL) |
|---|---|---|
| Python | `apt install python3-venv` | 3.13:`winget install Python.Python.3.13`(用 `py -3.13` 建 venv) |
| ffmpeg、node | `apt install ffmpeg nodejs` | `winget install Gyan.FFmpeg OpenJS.NodeJS.LTS` |
| 瀏覽器 | Google Chrome;沒有就 `$PY -m playwright install chromium` | 同左 |
| 中文字型 | Noto Sans CJK TC:`apt install fonts-noto-cjk` | Noto Sans TC(較新的 Windows 11 內建) |
| 等寬字型 | Noto Sans Mono:`apt install fonts-noto-mono` | Cascadia Mono(Windows 11 內建) |
| 每個 shell 先執行 | 不用 | `export PYTHONUTF8=1`,否則中文檔會用系統編碼讀寫而出錯 |

Python 套件(edge-tts、faster-whisper、pypinyin、playwright、numpy)兩邊都由 `setup.sh` 裝進 `venv/`,不用自己裝。

第一次在新機器上用,先跑範例確認整條路是通的(約 1 分鐘):把 `<S>/assets/example` 複製成 `<W>/example`,照第 5、6 節的指令跑一遍,跑完刪掉。

第一次放進某個 repo 時,看它有沒有會掃全部檔案的檢查(檔頭格式、lint、授權),照它的慣例把 `step_videos/` 列為例外。
clone 到新機器後先跑 `setup.sh`;`build/` 是空的,`tts.py` 會重新合成語音(要連網)。
**commit 之前看一遍 `git add -An` 的清單**:不放編譯出來的執行檔、產生過程的中間檔、別人的原始碼副本(改記網址、版本、行號)。

## 2. 讀完來源,排場次

- **整章讀完再動筆**,包含圖、表、實測輸出、常見錯誤、面試題、測驗;另外打開它引用的程式檔,確認現在還長那樣。
- 讀 HTML 用 `$PY readdoc.py <章> > ../<章>/build/doc.txt` 轉成純文字(先建好 `narr.py` 骨架與 `build/`),再用 `head -c` / `tail -c` 分段讀完。
- 排成 5–9 個「部分」,每個部分是幾個 15–40 秒的「場」。一場只講一件事。一章約 34,000 字的來源,做出來約 55–70 場、25–30 分鐘。
- 順序照讀者理解的順序:問題或現象 → 需要的概念 → 接線或前提 → 全景 → 逐段 → 驗證 → 複習。不必照節號,但**每一節都要有去處**;刻意不放的記下來,回報時列出。
- 先挑出「用看的比用講的清楚」的機制(電流怎麼流、事件怎麼排隊、狀態怎麼變),這幾場做專用動畫。整支都是條列就是沒做好。
- 開場自己設計:從這一章的現象或問題開始,不要每支都用同一個開場。

## 3. 寫旁白(narr.py)

格式見 `references/format.md`。寫的時候:

- 用講話的句子,不是把章的文字念出來。一句一個意思,先講結論或現象再講理由。
- 字幕與念法分開:字幕是正確的寫法(`GPIOC`、`687`),念法是念得對的寫法。數字多的章用 `saynum.raw()` 自動換,不必每句手寫(見 format.md)。
- 名詞第一次出現就交代;比喻要能對回實際機制。
- **來源沒寫、自己補上的機制說明(為了畫動畫常會補),要先查上游原始碼或手冊**,查到的網址、版本、行號記在 `<章>/exp/README.md`,畫面上標出處。逐行比對抓不到這種錯。
- 數字只用來源的實測;推論要講「推測」「照原始碼推論」,沒實測的講「沒有實測」。
- 自我測驗每題停 4 秒再講答案。

**來源寫錯時:在影片裡解釋哪裡寫錯,不改 HTML,也不用問要不要改。**

1. 先確認真的是錯:查手冊或上游原始碼,能寫小程式實測就實測,實驗放 `<工作目錄>/<章>/exp/`。只是「停在當時」的舊檔名、舊指令不算錯,用現在的寫法並註明就好。
2. 在講到那件事的地方插一場 `errata`:章的哪一節、原句怎麼寫、為什麼不對、正確是什麼、根據是什麼。不要只默默講正確版,看過章的人會不知道該信哪一個。
3. 有實測就再接一場 `listing` 給輸出看。同一個說法在章裡別處(面試題、小結、程式註解)也出現時,一起講。
4. 說清楚影響多大:是解釋錯而已,還是照著做會出問題。

## 4. 寫畫面(spec.js、scenes.js)

- 程式碼、終端機輸出、表格、面試題、測驗用版型;章裡的圖用 `fig` 版型移動鏡頭逐步帶看;機制用 scenes.js 專用動畫。
- **畫面要在旁白講到的那一刻動**:每個重點都掛在提示上,不要一開場就全部出現。
- 程式碼與輸出逐字取自來源,一定寫 `src`。
- 色彩代表執行者(userspace、kernel、硬體…),整支一致。

## 5. 檢查到乾淨

在 `<W>/engine/` 執行,`PY` 是 setup.sh 印的那個,`<章>` 是章的資料夾名:

```bash
$PY figs.py <章> grid          # 取章裡的圖;看 build/grid_f*.png 定座標
$PY tts.py <章>                # 合成旁白、算出提示時間(文字沒變就用快取)
$PY check_src.py <章>          # 畫面上的程式碼與輸出逐行和來源比對
$PY shoot.py <章> audit        # 提示對不對得上、文字重疊、超出畫面
$PY shoot.py <章> sheet        # 每一場的定格 → build/sheet*.jpg
$PY shoot.py <章> sheet 場名:提示 …   # 動畫的中途
$PY asr_check.py <章> [場名…]  # 語音轉回文字,用拼音找念不清楚的地方
```

- `check_src` 要是 0 行對不上;`audit` 剩下的每一條都要說得出為什麼沒關係。
- **`sheet` 每一張都要真的打開看**,不能只靠 audit。看的是:框有沒有對準、標籤說的和圖一不一致、會不會太空或太擠、旁白這一刻講的東西看不看得到。
- 語音要改的句子怎麼挑、怎麼改,見 `references/pitfalls.md`。改完重跑那一場。

## 6. 渲染、驗成品、回報

```bash
$PY shoot.py <章> film   # 用 run_in_background 跑,等通知,不要輪詢
$PY check.py <章>        # 格數、聲音與字幕的時間差、音量、解碼錯誤、全黑片段
$PY sheets_mp4.py <章>   # 從成品抽圖:每一場的結尾(end*.jpg)+ 動畫每句旁白的中段(mid*.jpg),放在 build/recheck/
$PY peek.py <章> [場名…] # 只抽 12 格快看 → build/peek.jpg
```

把 `build/recheck/` 的每一張都打開看(成品的畫面,不是定格);只改了幾場時看那幾場就好,確認內容、順序和章節標記。

回報寫這幾項,不貼過程:

- 檔案的完整路徑、長度、段數、各部分從幾分幾秒開始。
- 驗過什麼(比對幾行、時間差),以及沒辦法驗的(聲音)。
- 請使用者留意的:哪些字可能念不清楚、哪些畫面是示意或推論而沒標、來源有哪些內容沒放。
- 影片裡更正了來源的哪些錯誤:在章的哪一節、錯在哪、影片的幾分幾秒。沒有就不寫。

## 改已經做好的影片

使用者給時間點 → 用 `build/timeline.json` 找到是哪一場 → 改 `narr.py` / `spec.js` / `scenes.js` →
重跑第 5 節裡相關的檢查 → `film` 只會重畫內容有變的場 → `check.py`。
章節時間會跟著移動,回報時給新的時間。

## 參考

- `references/format.md`:三個檔的欄位、版型、畫圖小工具。寫之前讀。
- `references/pitfalls.md`:念法、畫面、內容、渲染踩過的坑。寫旁白之前和檢查時各看一次。
- `assets/example/`:每種版型各一場的最小範例。
