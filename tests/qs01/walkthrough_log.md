# QS-01 · AI-simulated first-time user · 7 Dec 2026
Version: index.html of commit 075c3a4 (= Jarvis-Web/jarvis-moodle.html, SHA-256 545ed1c7b9f1)
Environment: mock Moodle course "Software Life Cycle" with 3 folders and 6 PDFs (Lecture slides: 3, Organisation: 2, Exercises: 1), one exam (03.02.2027);
test AI stub (qs_ai.js); headless Chromium 1280 px wide. Setup (not counted): sign-in in Einstellungen, start screen = "Kurse wählen" after the first sync.
Task card: "Assign only the folder Lecture slides to the Software Life Cycle exam and open its flashcards."
The AI user (Claude) decided every action only from the screenshot and visible text of the previous step; no knowledge of the code was used for navigation.
2026-12-07T12:33:22.102Z step 1: expand 1 Abschnitt  -> http://127.0.0.1:8000/index.html#auswahl (2422 ms)
2026-12-07T12:33:26.447Z step 2: expand 3 Unterordner  -> http://127.0.0.1:8000/index.html#auswahl (2307 ms)
2026-12-07T12:33:33.585Z step 3: check Lecture slides ist relevant  -> http://127.0.0.1:8000/index.html#auswahl (2250 ms)
2026-12-07T12:33:40.499Z step 4: click Gewählte Skripte herunterladen  -> http://127.0.0.1:8000/index.html#auswahl (2291 ms)
2026-12-07T12:33:46.891Z step 5: click Weiter zum Lernplan link -> http://127.0.0.1:8000/index.html#plan (2344 ms)
2026-12-07T12:33:53.775Z step 6: click Lernplan erstellen  -> http://127.0.0.1:8000/index.html#plan (2256 ms)
2026-12-07T12:33:59.542Z step 7: click Karteikarten für alle Themen erstellen  -> http://127.0.0.1:8000/index.html#plan (2247 ms)
2026-12-07T12:34:04.101Z step 8: click Alle Karteikarten lernen link -> http://127.0.0.1:8000/index.html#lernen-moodle-501 (2331 ms)
End state: files assigned = SLC_Lecture1.pdf, SLC_Lecture2.pdf, SLC_Lecture3.pdf; selection = {c101-m11 (Lecture slides) -> exam moodle-501}; 7 flashcards; first card visible ("Worum geht es bei Quality Scenarios?").
