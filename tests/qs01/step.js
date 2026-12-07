// One step of the AI first-time user: opens the persistent profile, does one action, reports what is visible.
const { chromium } = require("playwright"); const fs = require("fs");
const [kind, a1, a2] = process.argv.slice(2);
(async () => {
  const b = await chromium.connectOverCDP("http://127.0.0.1:9222"); const ctx = b.contexts()[0];
  const p = ctx.pages()[0];
  const t0 = Date.now();
  if (kind === "click") await p.getByRole(a2 || "button", { name: a1, exact: false }).first().click();
  if (kind === "clicktext") await p.getByText(a1, { exact: false }).first().click();
  if (kind === "check") await p.getByLabel(a1).first().check();
  if (kind === "select") await p.getByLabel(a1).first().selectOption({ label: a2 });
  if (kind === "fill") await p.locator(a1).fill(a2);
  if (kind === "look") {}
  if (kind === "expand") await p.getByText(a1, { exact: false }).first().click();
  await p.waitForTimeout(1500);
  try { await p.waitForFunction("!document.querySelector('#status .progress')", null, { timeout: 60000 }); } catch {}
  await p.waitForTimeout(500);
  fs.writeFileSync("/tmp/qs/url.txt", p.url());
  const n = fs.readdirSync("/tmp/qs").filter((f) => f.startsWith("shot-")).length + 1;
  await p.screenshot({ path: `/tmp/qs/shot-${String(n).padStart(2, "0")}.png` });
  fs.appendFileSync("/tmp/qs/steps.log", `${new Date().toISOString()} step ${n}: ${kind} ${a1 || ""} ${a2 || ""} -> ${p.url()} (${Date.now() - t0} ms)\n`);
  const vis = await p.evaluate(() => { const out = []; const seen = new Set();
    for (const el of document.querySelectorAll("h1,h2,h3,summary,button,a,label,select,.notice,.toast,p")) {
      if (!el.offsetParent) continue; let t = (el.innerText || "").replace(/\s+/g, " ").trim(); if (el.tagName === "SELECT") t = "[select " + (el.getAttribute("aria-label") || el.id) + ": " + el.options[el.selectedIndex]?.text + "]";
      if (!t || seen.has(t) || t.length > 140) continue; seen.add(t); out.push(el.tagName.toLowerCase() + ": " + t); }
    return out.slice(0, 70).join("\n"); });
  console.log("URL", p.url(), "\n" + vis);
  process.exit(0);
})();
