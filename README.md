# Jarvis – AI study helper

Group **Jarvis** (Erik Müller-Rochholz, Maximilian Schlindwein) · DHBW Mannheim · Software Life Cycle

Jarvis syncs a student's Moodle courses with their folder structure. The student assigns folders or single
PDFs to an exam, and Jarvis builds a study plan per exam (topics, short summary, page in the script),
a large exam summary and flip flashcards. The prototype is one self-contained web page: `index.html`
(the user interface is in German).

## Selected workflow (first prototype)

Sign in to Moodle → assign the folder *Lecture slides* to the exam *Klausur Software Life Cycle* →
create the study plan → open a topic → learn its flashcards.

**Functional criterion (revised after peer review):** Given the PDFs assigned to an exam, when Jarvis
creates the study plan, then every topic matches a slide heading and links to the correct PDF page number.

## Run the prototype (about 2 minutes)

Needs Python 3.10+ and a current Chrome, Edge or Firefox.

```bash
pip install flask reportlab
python mock_moodle/mock_moodle.py      # terminal 1: test Moodle on http://127.0.0.1:8765
python -m http.server 8000             # terminal 2, in this folder
```

1. Open <http://127.0.0.1:8000/index.html> → **Einstellungen**.
2. Moodle address `http://127.0.0.1:8765`, user `student`, password `passwort` → **Anmelden**.
3. Under **KI**, choose a provider. Google Gemini is free (key from <https://aistudio.google.com/apikey>).
4. **Kurse wählen**: open *Software Life Cycle → Vorlesung*, tick *Lecture slides*, keep the suggested exam
   *Klausur Software Life Cycle*, click **Gewählte Skripte herunterladen**.
5. **Lernplan** → **Lernplan erstellen**. Each topic links to its page in the PDF.

A real Moodle works the same way if its web services are enabled (address of your Moodle, your login,
or a token for SSO accounts). All data stays in the browser (IndexedDB).

## Acceptance test (Robot Framework)

`tests/robot/study_plan.robot` checks the functional criterion end to end: it starts the mock Moodle,
opens Jarvis in Chromium, assigns `SLC_Lecture2.pdf` to the exam, creates the study plan and compares every
topic and its page link with the hand-written answer key `tests/fixtures/answer_key.json`.

```bash
pip install -r requirements-test.txt
python -m playwright install chromium
robot --outputdir results tests/robot     # report: results/report.html
```

GitHub Actions runs the same test on every push and pull request (`.github/workflows/robot.yml`).

Limits of the test: the slides are synthetic (`tests/fixtures/make_fixture.py`), and the AI is a
deterministic stub (`tests/robot/fake_ai.js`), so the test checks how Jarvis builds topics and links, not the
quality of a real model's summaries. The page link is checked by its `#page=N` target; the test does not
look at the rendered PDF viewer.
