const { chromium } = require("playwright"); const fs = require("fs");
(async () => {
  const b = await chromium.connectOverCDP("http://127.0.0.1:9222"); const ctx = b.contexts()[0];
  await ctx.addInitScript({ path: "/tmp/qs/qs_ai.js" });
  await ctx.route("https://cdnjs.cloudflare.com/**", (r) => { const f = "/tmp/ll/" + r.request().url().split("/").pop(); fs.existsSync(f) ? r.fulfill({ path: f }) : r.abort(); });
  const p = ctx.pages()[0]; await p.setViewportSize({ width: 1280, height: 800 });
  await p.goto("http://127.0.0.1:8000/index.html#einstellungen");
  await p.fill("#m-url", "http://127.0.0.1:8765"); await p.fill("#m-user", "student"); await p.fill("#m-pass", "passwort");
  await p.getByRole("button", { name: "Anmelden" }).click();
  await p.waitForFunction("location.hash === '#auswahl'", null, { timeout: 30000 });
  await p.waitForFunction("!document.querySelector('#status .progress')", null, { timeout: 60000 });
  console.log("start screen", p.url(), typeof (await p.evaluate("window.JARVIS_TEST_AI && JARVIS_TEST_AI.name"))); process.exit(0);
})();
