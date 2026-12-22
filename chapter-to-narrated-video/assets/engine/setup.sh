#!/usr/bin/env bash
# setup.sh：在影片工作目錄建 venv、檢查工具與字型。用法：bash engine/setup.sh（在工作目錄執行）
set -u
W="$(cd "$(dirname "$0")/.." && pwd)"
[ -x "$W/venv/bin/python" ] || python3 -m venv --system-site-packages "$W/venv" || exit 2
"$W/venv/bin/python" -m pip install -q edge-tts faster-whisper pypinyin playwright numpy || exit 2
bad=0
for c in ffmpeg ffprobe node; do command -v "$c" >/dev/null || { echo "缺 $c"; bad=1; }; done
command -v google-chrome >/dev/null || ls ~/.cache/ms-playwright/chromium-* >/dev/null 2>&1 || { echo "沒有 Chrome：執行 $W/venv/bin/playwright install chromium"; bad=1; }
fc-list :lang=zh-tw family | grep -q "Noto Sans CJK TC" || { echo "缺字型 Noto Sans CJK TC（fonts-noto-cjk）"; bad=1; }
fc-list : family | grep -q "Noto Sans Mono" || { echo "缺字型 Noto Sans Mono"; bad=1; }
[ $bad = 0 ] && echo "準備好了：PY=$W/venv/bin/python"
exit $bad
