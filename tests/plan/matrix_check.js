// Lecture 4 · weak robust matrix and boundary values for the study plan (buildPlan in index.html).
// Runs the unchanged plan code from index.html in Node with fixed data and compares every case with its expected response.
// Usage: node tests/plan/matrix_check.js [index.html]   · exit code 1 if any case deviates
const fs = require("fs"), crypto = require("crypto"), path = require("path");
const file = process.argv[2] || path.join(__dirname, "../../index.html");
const html = fs.readFileSync(file, "utf8");
const start = html.indexOf("function parseAvailability"), end = html.indexOf("return { sessions: res.sessions, unplanned, noExam, squeezed };");
if (start < 0 || end < 0) { console.error("buildPlan with squeezing not found in " + file); process.exit(2); }
const code = html.match(/const DAYS = .*?;/)[0] + "\n" + html.slice(start, html.indexOf("\n}", end) + 2);
const S = { settings: {}, calendar: { events: [] } }; let TOPICS = [], EXAM = null;
const subjectNames = () => ["SLC"], topicsOfSubject = () => TOPICS, examOfSubject = () => (EXAM ? { date: EXAM } : null);
eval(code);
const DEFAULT_AV = html.match(/availability: "(.*?)",/)[1].replace(/\\n/g, "\n");
const NOW = new Date(2026, 11, 7, 12, 0);                     // Monday 7 Dec 2026, 12:00 (local time)
// The expression the "Speichern" button in Einstellungen uses for the session length, read from the HTML file itself
const SAVE_EXPR = html.match(/sessionMinutes: (.*?), examWords: ew\.value/)[1];
const helper = html.match(/function sessionLength\([^]*?\n}/);              // helper exists from the F-01 fix on
const saveField = eval(`(() => { ${helper ? helper[0] : ""}\n return (v) => { const len = { value: v }; return ${SAVE_EXPR}; }; })()`);
console.log("save expression:", SAVE_EXPR);
function plan(x, yHours) {
  S.settings = { availability: DEFAULT_AV, sessionMinutes: saveField(x) };
  TOPICS = Array.from({ length: 8 }, (_, i) => ({ id: i, minutes: 60, done: false }));   // 8 open topics x 60 min
  EXAM = new Date(+NOW + yHours * 36e5);
  const p = buildPlan(NOW), sq = p.squeezed.get("SLC"), lens = p.sessions.map((s) => (s.end - s.start) / 6e4);
  const slots = freeSlots(NOW, new Date(2026, 11, 14, 9), parseAvailability(DEFAULT_AV), [], saveField(x)).map(([a, b]) => (b - a) / 6e4);
  return { stored: saveField(x), noPlan: p.noExam.length > 0, sessions: p.sessions.length, planned: new Set(p.sessions.map((s) => s.topic.id)).size,
    notPlanned: (p.unplanned.get("SLC") || []).length, perTopic: sq ? 60 * sq.factor : 60, extraHours: !!(sq && sq.extra),
    shortest: lens.length ? Math.min(...lens) : null, longestSlot: Math.max(...slots) };
}
const Y1 = (r) => r.noPlan, Y2 = (r) => !r.noPlan && r.notPlanned > 0, Y3 = (r) => r.notPlanned === 0 && r.extraHours,
  Y4 = (r) => r.notPlanned === 0 && !r.extraHours && r.perTopic < 60, Y5 = (r) => r.notPlanned === 0 && !r.extraHours && r.perTopic === 60;
const noFragments = (r) => r.shortest === null || r.shortest >= 15;
const CASES = [
  ["TC-01", "45", 1, "Y2: 4 planned at 15 min, 4 not planned", (r) => Y2(r) && r.planned === 4 && r.notPlanned === 4 && r.perTopic === 15],
  ["TC-02", "240", 4, "Y3: all planned with extra hours", Y3],
  ["TC-03", "45", 21, "Y4: all planned, shortened, own time only", Y4],
  ["TC-04", "240", 165, "Y5: 8 x 60 min, sessions capped by the 180-min window", (r) => Y5(r) && r.longestSlot === 180],
  ["TC-05", "", 165, "empty field -> 60 stored, normal plan", (r) => r.stored === 60 && Y5(r)],
  ["TC-06", "0", 165, "0 -> 15 stored", (r) => r.stored === 15],
  ["TC-07", "45", -1, "Y1: no plan", Y1],
  ["TC-08", "59", 165, "normal plan, no session shorter than 15 min", (r) => Y5(r) && noFragments(r)],
  ["BX-01", "0", 165, "15 stored", (r) => r.stored === 15],
  ["BX-02", "14", 165, "15 stored", (r) => r.stored === 15],
  ["BX-03", "15", 165, "15 stored", (r) => r.stored === 15 && noFragments(r)],
  ["BX-04", "16", 165, "16 stored", (r) => r.stored === 16],
  ["BX-05", "179", 165, "slots of 179 min, no session shorter than 15 min", (r) => r.longestSlot === 179 && noFragments(r)],
  ["BX-06", "180", 165, "one slot per 180-min window", (r) => r.longestSlot === 180 && noFragments(r)],
  ["BX-07", "181", 165, "same as 180", (r) => r.longestSlot === 180 && noFragments(r)],
  ["BY-01", "60", -0.25, "Y1", Y1], ["BY-02", "60", 0, "Y1", Y1], ["BY-03", "60", 0.25, "Y2", Y2], ["BY-04", "60", 1.75, "Y2", Y2],
  ["BY-05", "60", 2, "Y3", Y3], ["BY-06", "60", 7.75, "Y3", Y3], ["BY-07", "60", 8, "Y4", Y4], ["BY-08", "60", 55.75, "Y4", Y4], ["BY-09", "60", 56, "Y5", Y5],
];
console.log("file", file, "sha256", crypto.createHash("sha256").update(html).digest("hex").slice(0, 12), "now", NOW.toISOString());
let failed = 0;
for (const [id, x, y, expected, ok] of CASES) {
  const r = plan(x, y), pass = ok(r); if (!pass) failed++;
  console.log(`${pass ? "PASS" : "FAIL"}  ${id}  X=${JSON.stringify(x).padEnd(5)} Y=${String(y).padStart(6)} h  expected: ${expected}\n      actual: ${JSON.stringify(r)}`);
}
console.log(`${CASES.length - failed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
