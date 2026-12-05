// render_anim.mjs：把一支概念動畫頁（提供 window.renderAt(t) 與 window.DURATION）逐格截圖，再用 ffmpeg 接成 MP4
// 屬於 concept-animation skill。用法：
//   node render_anim.mjs <page.html> <out.mp4> [fps=30] [scale=1.5]
// 需要：Chrome（headless；CHROME 環境變數可改路徑）、ffmpeg（FFMPEG 環境變數或 PATH）。Node 22 起內建 WebSocket。
// 頁面以 ?capture 打開：不顯示播放控制列，只截 720×900 的動畫區；輸出 (720×scale)×(900×scale)。
import { spawn, spawnSync } from "node:child_process";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { resolve, dirname, join } from "node:path";
import { pathToFileURL } from "node:url";
import { tmpdir } from "node:os";

const [, , page, out, fpsArg, scaleArg] = process.argv;
if (!page || !out) { console.error("usage: node render.mjs <page.html> <out.mp4> [fps] [scale]"); process.exit(2); }
const fps = Number(fpsArg || 30), scale = Number(scaleArg || 1.5);
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const FFMPEG = process.env.FFMPEG || "ffmpeg";
const port = 9300 + Math.floor(Math.random() * 500);
const prof = join(tmpdir(), `render-prof-${port}`);
const frames = join(dirname(resolve(out)), "frames");
mkdirSync(dirname(resolve(out)), { recursive: true });
rmSync(frames, { recursive: true, force: true });
mkdirSync(frames, { recursive: true });

const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`,
  "--hide-scrollbars", "--no-first-run", "--window-size=720,900", "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let targets;
for (let i = 0; i < 50 && !targets; i++) {
  try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch { await sleep(200); }
}
const pageTarget = targets.find(t => t.type === "page");
const ws = new WebSocket(pageTarget.webSocketDebuggerUrl);
await new Promise(r => ws.addEventListener("open", r));
let id = 0; const pending = new Map();
ws.addEventListener("message", e => { const m = JSON.parse(e.data); if (pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } });
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evaluate = async expr => {
  const m = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (m.result.exceptionDetails) throw new Error(JSON.stringify(m.result.exceptionDetails));
  return m.result.result.value;
};

try {
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 720, height: 900, deviceScaleFactor: scale, mobile: false });
  await send("Page.navigate", { url: pathToFileURL(resolve(page)).href + "?capture" });
  for (let i = 0; i < 100; i++) { if (await evaluate("typeof window.renderAt === 'function'").catch(() => false)) break; await sleep(100); }
  const duration = await evaluate("document.fonts.ready.then(() => window.DURATION)");
  const n = Math.ceil(duration * fps);
  console.log(`${duration.toFixed(1)} s, ${n} frames at ${fps} fps, ${720 * scale}x${900 * scale}`);
  for (let f = 0; f < n; f++) {
    await evaluate(`renderAt(${f / fps})`);
    const shot = await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: 720, height: 900, scale: 1 } });
    writeFileSync(join(frames, String(f).padStart(5, "0") + ".png"), Buffer.from(shot.result.data, "base64"));
    if (f % 150 === 0) console.log(`frame ${f}/${n}`);
  }
} finally {
  ws.close();
  chrome.kill();
}
const r = spawnSync(FFMPEG, ["-y", "-loglevel", "error", "-framerate", String(fps), "-i", join(frames, "%05d.png"),
  "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", resolve(out)], { stdio: "inherit" });
if (r.status !== 0) process.exit(1);
console.log(`wrote ${out}`);
