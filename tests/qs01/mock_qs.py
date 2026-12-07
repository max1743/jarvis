"""QS-01 environment: Moodle test course "Software Life Cycle" with 3 folders, 6 PDFs and one exam (synthetic)."""
import sys, argparse
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "mock_moodle"))
import mock_moodle as m
from pathlib import Path
orig = m.make_app
def make_app():
    m_files = {
        "101/lecture1": ("SLC_Lecture1.pdf", m.small_pdf("Life Cycle Models", ["Waterfall and V-model", "Agile increments"])),
        "101/lecture2": ("SLC_Lecture2.pdf", m.FIXTURE.read_bytes()),
        "101/lecture3": ("SLC_Lecture3.pdf", m.small_pdf("Prototyping and Code Review", ["Smallest useful prototype", "Two roles in review"])),
        "101/kursplan": ("Kursplan.pdf", m.small_pdf("Kursplan", ["30.11. Lecture 3", "07.12. Checkpoint", "16.12. Demo"])),
        "101/rules": ("Exam_rules.pdf", m.small_pdf("Exam rules", ["90 minutes", "No aids"])),
        "101/ex1": ("Exercise_Sheet_1.pdf", m.small_pdf("Exercise Sheet 1", ["Write one acceptance criterion"])),
    }
    course = [(1, "Vorlesung", [
        (11, "folder", "Lecture slides", [("/", "101/lecture1"), ("/", "101/lecture2"), ("/", "101/lecture3")]),
        (12, "folder", "Organisation", [("/", "101/kursplan"), ("/", "101/rules")]),
        (13, "folder", "Exercises", [("/", "101/ex1")]),
    ])]
    # reuse the original app factory with our data by patching its closure constants
    src = Path(m.__file__).read_text()
    return None, m_files, course
p = argparse.ArgumentParser(); p.add_argument("--port", type=int, default=8765); a = p.parse_args()
_, files, course = make_app()
# build app the same way as mock_moodle.make_app but with our files/course
import types
code = Path(m.__file__).read_text()
start = code.index("def make_app():"); end = code.index('if __name__ == "__main__":')
fn_src = code[start:end]
fn_src = fn_src.replace("    files = {", "    files = FILES\n    _unused = {", 1)
fn_src = fn_src.replace("    course = [", "    course = COURSE\n    _unused2 = [", 1)
ns = dict(vars(m)); ns["FILES"] = files; ns["COURSE"] = course
exec(fn_src, ns)
ns["make_app"]().run("127.0.0.1", a.port)
