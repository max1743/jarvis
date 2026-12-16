"""Robot-Framework-Keywords für den Jarvis-Prototyp (index.html), gesteuert mit Playwright.

Startet das Mock-Moodle und einen kleinen Webserver für index.html, öffnet Jarvis in Chromium
mit der Test-KI (fake_ai.js) und liest den Lernplan aus.
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from robot.api import logger

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait(url, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except Exception as e:  # noqa: BLE001
            if getattr(e, "code", None):   # HTTP-Fehler heißt: Server läuft
                return
            time.sleep(0.2)
    raise AssertionError(f"{url} startet nicht")


class JarvisLibrary:
    ROBOT_LIBRARY_SCOPE = "SUITE"

    def __init__(self, real_ai=False):
        self.procs, self.pw, self.browser, self.page = [], None, None, None
        self.real_ai = str(real_ai).lower() in ("true", "1", "yes")

    # ---------------------------------------------------------------- Setup / Teardown
    def start_mock_moodle_and_jarvis(self):
        mp, wp = _free_port(), _free_port()
        self.moodle_url, self.jarvis_url = f"http://127.0.0.1:{mp}", f"http://127.0.0.1:{wp}/index.html"
        self.procs.append(subprocess.Popen([sys.executable, str(ROOT / "mock_moodle" / "mock_moodle.py"), "--port", str(mp)]))
        self.procs.append(subprocess.Popen([sys.executable, "-m", "http.server", str(wp), "--bind", "127.0.0.1", "--directory", str(ROOT)],
                                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        _wait(self.moodle_url + "/login/token.php")
        _wait(self.jarvis_url)
        self.pw = sync_playwright().start()
        exe = os.environ.get("JARVIS_CHROMIUM")   # optional: vorhandenes Chromium statt Playwright-Download
        self.browser = self.pw.chromium.launch(**({"executable_path": exe} if exe else {}))
        ctx = self.browser.new_context(locale="de-DE", timezone_id="Europe/Berlin")
        if self.real_ai:   # echtes Sprachmodell (Google Gemini) statt Test-KI; Schlüssel aus GEMINI_API_KEY
            key = os.environ["GEMINI_API_KEY"]
            ctx.add_init_script("localStorage.setItem('jarvis-ai-provider','gemini');"
                                f"localStorage.setItem('jarvis-key-gemini',{json.dumps(key)});" + (f"localStorage.setItem('jarvis-model-gemini',{json.dumps(os.environ['JARVIS_GEMINI_MODEL'])});" if os.environ.get('JARVIS_GEMINI_MODEL') else ''))
            if os.environ.get("JARVIS_PROXY_AI"):   # Umgebungen, in denen nur Python den Proxy kennt
                import requests

                def via_python(route):
                    r = route.request
                    resp = requests.request(r.method, r.url, headers={k: v for k, v in r.headers.items() if k.lower() not in ("host", "origin", "referer")},
                                            data=r.post_data_buffer, timeout=180)
                    route.fulfill(status=resp.status_code, body=resp.content,
                                  headers={"content-type": resp.headers.get("content-type", "application/json"), "access-control-allow-origin": "*"})
                ctx.route("https://generativelanguage.googleapis.com/**", via_python)
        else:
            ctx.add_init_script(path=str(HERE / "fake_ai.js"))
        libs = os.environ.get("JARVIS_LOCAL_LIBS")   # optional: pdf.js/jszip lokal statt von cdnjs (Offline-Umgebungen)
        if libs:
            def serve(route):
                name = route.request.url.rsplit("/", 1)[-1]
                f = Path(libs) / name
                route.fulfill(path=str(f)) if f.exists() else route.abort()
            ctx.route("https://cdnjs.cloudflare.com/**", serve)
        self.page = ctx.new_page()
        self.page.on("console", lambda m: logger.info(f"[browser {m.type}] {m.text}"))
        self.page.goto(self.jarvis_url)

    def stop_all(self):
        try:
            if self.page:
                self.page.screenshot(path=str(Path(os.environ.get("ROBOT_OUTPUT", ROOT / "results")) / "last_screen.png"), full_page=True)
        except Exception:  # noqa: BLE001
            pass
        if self.browser:
            self.browser.close()
        if self.pw:
            self.pw.stop()
        for p in self.procs:
            p.terminate()

    # ---------------------------------------------------------------- Schritte
    def _wait_idle(self, timeout=60):
        self.page.wait_for_function("!document.querySelector('#status .progress')", timeout=timeout * 1000)

    def connect_to_moodle(self, user="student", password="passwort"):
        self.page.goto(self.jarvis_url + "#einstellungen")
        self.page.fill("#m-url", self.moodle_url)
        self.page.fill("#m-user", user)
        self.page.fill("#m-pass", password)
        self.page.get_by_role("button", name="Anmelden").click()
        self.page.wait_for_function("location.hash === '#auswahl'", timeout=30000)   # Hash-Wechsel löst kein load-Ereignis aus
        self._wait_idle()

    def assign_folder_to_exam(self, folder, exam):
        for _ in range(4):   # Ordnerbaum aufklappen (Kurs > Abschnitt > Ordner)
            self.page.evaluate("document.querySelectorAll('details.children:not([open])').forEach(d => d.open = true)")
            self.page.wait_for_timeout(100)
        self.page.get_by_label(f"{folder} ist relevant").check()
        sel = self.page.get_by_label(f"Klausur für {folder}")
        value = sel.locator("option", has_text=exam).first.get_attribute("value")
        sel.select_option(value)
        self.page.get_by_role("button", name="Gewählte Skripte herunterladen").click()
        self._wait_idle()

    def create_study_plan(self):
        self.page.goto(self.jarvis_url + "#plan")
        self.page.get_by_role("button", name="Lernplan erstellen").click()
        self._wait_idle(timeout=300 if self.real_ai else 60)
        self.page.wait_for_selector(".topic", timeout=30000)

    def get_study_plan_topics(self):
        """Liste von {title, href, page} für jedes Thema im Lernplan."""
        out = []
        for t in self.page.locator(".topic").all():
            title = t.locator("a[href^='#thema-']").first.inner_text().strip()
            link = t.locator("a[href*='#page=']")
            href = link.first.get_attribute("href") if link.count() else None
            page = int(href.rsplit("#page=", 1)[1]) if href else None
            summary = t.locator(":scope > div.small").first.inner_text().strip()
            out.append({"title": title, "href": href, "page": page, "summary": summary})
        logger.info("Themen im Lernplan:\n" + "\n".join(f"  {x['title']!r} -> {x['href']}" for x in out))
        return out

    # ---------------------------------------------------------------- Einstellungen: Länge einer Lerneinheit
    def save_session_length(self, value):
        """Trägt unter Einstellungen die Länge einer Lerneinheit ein (leer = Feld leeren) und klickt Speichern."""
        self.page.goto(self.jarvis_url + "#einstellungen")
        self.page.fill("#sess", str(value))
        self.page.get_by_role("button", name="Speichern", exact=True).click()
        self._wait_idle()
        self.page.wait_for_timeout(300)

    def stored_session_length_should_be(self, expected):
        """Lädt die Seite neu (Werte kommen aus IndexedDB) und vergleicht Feld und gespeicherten Wert."""
        self.page.goto("about:blank")
        self.page.goto(self.jarvis_url + "#einstellungen")
        self.page.wait_for_selector("#sess")
        field = self.page.input_value("#sess")
        stored = self.page.evaluate("S.settings.sessionMinutes")
        logger.info(f"Feld nach Neuladen: {field!r}, S.settings.sessionMinutes: {stored!r}")
        if str(field) != str(expected) or str(stored) != str(expected):
            raise AssertionError(f"erwartet {expected}, Feld zeigt {field!r}, gespeichert {stored!r}")

    # ---------------------------------------------------------------- Prüfung gegen den Antwortschlüssel
    def summaries_should_have_one_to_three_sentences(self, topics):
        """AC-01b: jede Zusammenfassung hat 1 bis 3 Sätze. Satzende = . ! ? vor Leerzeichen oder Textende;
        gängige Abkürzungen (z. B., d. h., e.g., i.e., bzw., ca., usw., vs., Nr.) zählen nicht als Satzende."""
        import re
        problems, rows = [], []
        for t in topics:
            text = re.sub(r"\b(z\. ?B|d\. ?h|e\.g|i\.e|bzw|ca|usw|vs|Nr|u\. ?a|S)\.", "ABK", t["summary"])
            n = len([x for x in re.split(r"(?<=[.!?])\s+", text.strip()) if re.search(r"\w", x)])
            rows.append(f"  {n} Sätze · {t['title']!r}: {t['summary']}")
            if not 1 <= n <= 3:
                problems.append(f"Thema {t['title']!r} hat {n} Sätze in der Zusammenfassung.")
        logger.info("Zusammenfassungen:\n" + "\n".join(rows))
        if not topics:
            problems.append("Der Lernplan enthält keine Themen.")
        if problems:
            raise AssertionError(f"{len(problems)} Abweichungen von AC-01b:\n" + "\n".join("- " + p for p in problems))

    def topics_should_match_answer_key(self, topics, key_file, pdf_file):
        key = json.loads(Path(key_file).read_text())
        expected = {k["heading"]: k["page"] for k in key["topics"]}
        reader = PdfReader(pdf_file)
        for h, p in expected.items():   # der Schlüssel selbst muss stimmen
            assert h in reader.pages[p - 1].extract_text(), f"Antwortschlüssel falsch: {h!r} steht nicht auf PDF-Seite {p}"
        problems = []
        if not topics:
            problems.append("Der Lernplan enthält keine Themen.")
        for t in topics:
            if t["title"] not in expected:
                problems.append(f"Thema {t['title']!r} entspricht keiner Folienüberschrift.")
            if t["page"] is None:
                problems.append(f"Thema {t['title']!r} hat keinen Link auf eine PDF-Seite (#page=N).")
            elif t["title"] in expected and t["page"] != expected[t["title"]]:
                problems.append(f"Thema {t['title']!r} verlinkt Seite {t['page']}, erwartet {expected[t['title']]}.")
            if t["href"] and key["file"] not in t["href"]:
                problems.append(f"Thema {t['title']!r} verlinkt nicht {key['file']}: {t['href']}")
        titles = {t["title"] for t in topics}
        for h in expected:
            if h not in titles:
                problems.append(f"Folienüberschrift {h!r} fehlt im Lernplan.")
        if problems:
            raise AssertionError(f"{len(problems)} Abweichungen vom Akzeptanzkriterium:\n" + "\n".join("- " + p for p in problems))
        logger.info(f"Alle {len(topics)} Themen passen zu Überschrift und PDF-Seite.")
