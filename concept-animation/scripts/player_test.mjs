// player_test.mjs：在真的 Chrome（headless）裡操作概念動畫頁的播放器，確認每個控制都有效
// 屬於 concept-animation skill。用法：
//   node player_test.mjs <page.html> [screenshot.png]
// 檢查：打開時停在最後一格、按播放時間會前進（rAF 的時間戳故意提早 20 ms：第一格 now - last 是負的）、
// 暫停會停住、下一步／上一步、拖時間軸、2× 速度。印出每一步的時間，結束碼 0 = 全過、1 = 有一項沒過、2 = 量不到。
// 頁面要有：#play #prev #next #seek #speed #time（格式「12.3 / 56.6 s」），以及 window.DURATION。
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { tmpdir } from "node:os";

const [, , page, shotPath] = process.argv;
if (!page) { console.error("usage: node player_test.mjs <page.html> [screenshot.png]"); process.exit(2); }
const CHROME = process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe";
const port = 9800 + Math.floor(Math.random() * 150), sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${tmpdir()}/pt-prof-${port}`,
  "--no-first-run", "about:blank"], { stdio: "ignore" });
let fails = 0;
const check = (name, ok, detail) => { console.log(`${ok ? "PASS" : "FAIL"}  ${name}  (${detail})`); if (!ok) fails = 1; };
try {
  let tg;
  for (let i = 0; i < 50 && !tg; i++) { try { tg = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch { await sleep(200); } }
  if (!tg) { console.error("Chrome did not start"); process.exit(2); }
  const ws = new WebSocket(tg.find(t => t.type === "page").webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener("open", r));
  let id = 0; const pend = new Map();
  ws.addEventListener("message", e => { const m = JSON.parse(e.data); if (pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } });
  const send = (method, params = {}) => new Promise(r => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  const ev = async x => (await send("Runtime.evaluate", { expression: x, awaitPromise: true, returnByValue: true })).result.result.value;
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 760, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send("Page.addScriptToEvaluateOnNewDocument",
    { source: "const _r = window.requestAnimationFrame; window.requestAnimationFrame = f => _r(t => f(t - 20));" });
  await send("Page.navigate", { url: pathToFileURL(resolve(page)).href });
  await sleep(1500);
  const D = await ev("window.DURATION");
  const now = async () => parseFloat(await ev("document.getElementById('time').textContent"));
  const click = sel => ev(`document.getElementById('${sel}').click()`);
  if (typeof D !== "number") { console.error("no window.DURATION"); process.exit(2); }
  if (shotPath) {
    const shot = await send("Page.captureScreenshot", { format: "png" });
    writeFileSync(shotPath, Buffer.from(shot.result.data, "base64"));
  }
  let t = await now();
  check("opens-on-last-frame", Math.abs(t - D) < 0.15, `${t} of ${D.toFixed(1)} s`);
  await click("play"); await sleep(1200);
  t = await now();
  check("play-advances", t > 0.5 && t < 2.5, `${t} s after 1.2 s (rAF timestamps 20 ms early)`);
  await click("play"); await sleep(200);
  const a = await now(); await sleep(600);
  const b = await now();
  check("pause-holds", a === b, `${a} -> ${b}`);
  await click("next"); const n1 = await now();
  await click("next"); const n2 = await now();
  await click("prev"); const p1 = await now();
  check("next-prev", n1 > b && n2 > n1 && Math.abs(p1 - n1) < 0.05, `${b} -> ${n1} -> ${n2}, back to ${p1}`);
  const mid = Math.round(D / 2);
  await ev(`const s=document.getElementById('seek'); s.value=${mid}; s.dispatchEvent(new Event('input'))`);
  t = await now();
  check("seek", Math.abs(t - mid) < 0.05, `${t} for ${mid}`);
  await ev("document.getElementById('speed').value='2'"); await click("play"); await sleep(1000); await click("play");
  const s2 = await now();
  check("speed-2x", s2 - t > 1.5 && s2 - t < 2.6, `${t} -> ${s2} in 1 s`);
  ws.close();
} finally {
  chrome.kill();
}
process.exit(fails);
