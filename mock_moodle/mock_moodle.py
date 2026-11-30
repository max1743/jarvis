"""Mock-Moodle für Tests und Demo: bildet nur nach, was Jarvis braucht.

Login (login/token.php), die Web-Service-Funktionen für Kurse, Kursinhalte und Kalender,
und Datei-Downloads (webservice/pluginfile.php). Wie echtes Moodle erlauben die
Web-Service-Endpunkte Aufrufe aus dem Browser (CORS).

    python mock_moodle/mock_moodle.py            startet auf http://127.0.0.1:8765
    Login: student / passwort

Testkurs "Software Life Cycle": Abschnitt "Vorlesung" mit den Ordnern
"Lecture slides" (SLC_Lecture2.pdf) und "Organisation" (Kursplan.pdf).
Klausur "Klausur Software Life Cycle" am 03.02.2027 im Moodle-Kalender.
"""
import argparse
import io
import sys
from pathlib import Path

from flask import Flask, Response, jsonify, request

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "SLC_Lecture2.pdf"
TOKEN = "mocktoken123"


def small_pdf(title, lines):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.setFont("Helvetica-Bold", 22); c.drawString(50, 780, title)
    c.setFont("Helvetica", 12)
    for i, line in enumerate(lines):
        c.drawString(50, 740 - i * 20, line)
    c.showPage(); c.save()
    return buf.getvalue()


def make_app():
    files = {   # schlüssel -> (dateiname, bytes)
        "101/lecture2": ("SLC_Lecture2.pdf", FIXTURE.read_bytes()),
        "101/kursplan": ("Kursplan.pdf", small_pdf("Kursplan", ["30.11. Lecture 3", "07.12. Checkpoint", "16.12. Demo"])),
    }
    # Kurs -> Abschnitte -> Module (id, modname, name, [(filepath, schlüssel)])
    course = [(1, "Vorlesung", [
        (11, "folder", "Lecture slides", [("/", "101/lecture2")]),
        (12, "folder", "Organisation", [("/", "101/kursplan")]),
    ])]
    app = Flask("mock_moodle")

    @app.after_request
    def cors(resp):
        if request.path.startswith(("/webservice/", "/login/token.php")):
            resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp

    @app.post("/login/token.php")
    def token():
        if request.form.get("username") == "student" and request.form.get("password") == "passwort":
            return jsonify({"token": TOKEN, "privatetoken": None})
        return jsonify({"error": "Invalid login, please try again", "errorcode": "invalidlogin"})

    @app.post("/webservice/rest/server.php")
    def rest():
        if request.form.get("wstoken") != TOKEN:
            return jsonify({"exception": "moodle_exception", "errorcode": "invalidtoken", "message": "Invalid token"})
        fn = request.form.get("wsfunction")
        base = request.host_url.rstrip("/")
        if fn == "core_webservice_get_site_info":
            return jsonify({"sitename": "Mock-Moodle", "userid": 7, "fullname": "Test Student", "release": "4.5"})
        if fn == "core_enrol_get_users_courses":
            return jsonify([{"id": 101, "shortname": "SLC", "fullname": "Software Life Cycle"}])
        if fn == "core_course_get_contents":
            out = []
            for sid, sname, mods in course:
                modules = []
                for mid, modname, mname, entries in mods:
                    contents = [{"type": "file", "filename": files[k][0], "filepath": fp, "filesize": len(files[k][1]),
                                 "fileurl": f"{base}/webservice/pluginfile.php/{k}/{files[k][0]}?forcedownload=1", "timemodified": 1_790_000_000}
                                for fp, k in entries]
                    modules.append({"id": mid, "name": mname, "modname": modname, "contents": contents})
                out.append({"id": sid, "name": sname, "modules": modules})
            return jsonify(out)
        if fn == "core_calendar_get_calendar_events":
            return jsonify({"events": [
                {"id": 501, "name": "Klausur Software Life Cycle", "timestart": 1801641600, "timeduration": 5400, "courseid": 101, "eventtype": "course"},
            ], "warnings": []})
        return jsonify({"exception": "dml_missing_record_exception", "errorcode": "invalidrecord", "message": f"unknown {fn}"})

    @app.get("/webservice/pluginfile.php/<path:path>")
    def pluginfile(path):
        if request.args.get("token") != TOKEN:
            return jsonify({"error": "invalid token"}), 403
        key = "/".join(path.split("/")[:2])
        if key not in files:
            return jsonify({"error": "not found"}), 404
        return Response(files[key][1], mimetype="application/pdf")

    return app


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--port", type=int, default=8765)
    a = p.parse_args()
    print(f"Mock-Moodle: http://127.0.0.1:{a.port}  Login: student / passwort", file=sys.stderr)
    make_app().run("127.0.0.1", a.port)
