// Test-KI ohne Internet und ohne API-Key, damit der Robot-Test deterministisch läuft.
// Sie verhält sich wie ein Sprachmodell, dem die App freie Hand lässt: Sie fasst Folien zusammen
// und formuliert die Thementitel selbst. Gibt die App feste Themen (Folienüberschriften) vor,
// schreibt sie nur Zusammenfassungen und markiert Titel- und Gliederungsfolien als organisatorisch.
window.JARVIS_TEST_AI = {
  name: "Test-KI",
  json: async (prompt) => {
    const given = prompt.match(/<themen>(\[[\s\S]*?\])<\/themen>/);
    if (given) {   // App gibt die Themen vor: nur Zusammenfassung, Lernzeit und skip
      const list = JSON.parse(given[1]);
      return { topics: list.map((t, i) => ({ id: t.id, skip: i === 0 || /agenda|gliederung|overview/i.test(t.heading),
        summary: `Zusammenfassung zu ${t.heading}.`, minutes: 45 })) };
    }
    if (prompt.includes('"cards"')) {   // QS-01 environment: one card per content slide, so flashcards exist
      const ps = [...prompt.matchAll(/<(?:seite|folie) nr="(\d+)"[^>]*>\n([\s\S]*?)\n<\/(?:seite|folie)>/g)].map((m) => ({ no: +m[1], lines: m[2].split("\n").map((l) => l.trim()).filter(Boolean) }));
      return { cards: ps.filter((p) => p.lines.length > 1).map((p) => ({ question: `Worum geht es bei "${p.lines.find((l) => !/LECTURE|^\d+$/.test(l)) || p.lines[0]}"?`, answer: p.lines.slice(1).join(" ").slice(0, 160), page: p.no })) };
    }
    if (prompt.includes('"sections"')) return { sections: [] };
    // App lässt freie Hand: Seiten paarweise zusammenfassen, eigener deutscher Titel
    const pages = [...prompt.matchAll(/<(?:seite|folie) nr="(\d+)"[^>]*>\n([\s\S]*?)\n<\/(?:seite|folie)>/g)]
      .map((m) => ({ no: +m[1], lines: m[2].split("\n").map((l) => l.trim()).filter(Boolean) }))
      .filter((p) => p.no > 1 && !p.lines.some((l) => /^agenda$/i.test(l)));
    const topics = [];
    for (let i = 0; i < pages.length; i += 2) {
      const group = pages.slice(i, i + 2);
      topics.push({ title: `Überblick: ${group[0].lines[1] || group[0].lines[0]}`, summary: "Von der KI zusammengefasst.", minutes: 45, pages: group.map((p) => p.no) });
    }
    return { topics };
  },
};
