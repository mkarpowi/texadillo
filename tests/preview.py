"""Exercise the preview cache and worker lifetime with real LaTeX in disposable projects."""
import os, sys, tempfile, threading, time
from pathlib import Path
from stage import Stage, program


def page_for(t):
    # Just the page renderer, without a terminal, HTTP server or browser.
    page = t.Page.__new__(t.Page)
    page.more, page.lock, page.beat = threading.Condition(), threading.Lock(), 0
    page.press, page.made, page.kept, page.auxed = None, (None, None), [], None
    page.state = dict(root=None, items=[], row=0, col=0, lines=[], starts=[])
    return page


def show(page, root):
    if page.state["root"] != str(root):
        page.state["root"] = str(root)
        page.changed()
    page.leaf()
    return page.press


def done(press):
    Stage.wait(lambda: not press.busy and not press.want, 60, "for the preview queue to empty")
    assert not getattr(press, "trouble", ""), press.trouble


def retired(press):
    press.worker.join(5)
    assert not press.worker.is_alive()
    assert not os.path.exists(press.work)


def exercise(home):
    t = program(home)
    page = page_for(t)
    a, b = [Path(home) / folder / "main.tex" for folder in ("a", "b")]
    for root, text in ((a, "A"), (b, "BBBBBBBBBB")):
        root.parent.mkdir()
        root.write_text("\\documentclass{article}\n\\input{macros}\n\\begin{document}\n\\end{document}\n")
        root.with_name("macros.tex").write_text("\\input{words}\n")
        root.with_name("words.tex").write_text("\\newcommand{\\term}{" + text + "}\n")

    formula = ("line", r"\term")
    first = show(page, a)
    first.get(*formula)
    done(first)
    small = first.get(*formula)
    second = show(page, b)
    retired(first)
    assert second.get(*formula) is None
    done(second)
    large = second.get(*formula)
    assert large["w"] > 5 * small["w"] and small["src"] != large["src"]
    b.with_name("words.tex").write_text("\\newcommand{\\term}{A}\n")
    third = show(page, b)  # no new beat, no change to the root file
    retired(second)
    assert third.id != first.id and third.get(*formula) is None
    done(third)
    assert third.get(*formula)["w"] == small["w"]
    b.write_text(b.read_text().replace("\\end{document}", "New prose.\n\\end{document}"))
    assert show(page, b) is third
    print("Separate projects, nested preamble edits and unchanged preambles passed")

    a.write_text("\\documentclass{article}\n\\usepackage{texadillo-missing}\n\\begin{document}\n\\end{document}\n")
    missing = show(page, a)
    retired(third)
    missing.get(*formula)
    done(missing)
    assert missing.get(*formula) is False and "texadillo-missing" in missing.reason[formula]
    assert missing.get("line", "another") is False
    time.sleep(.6)
    assert not missing.want and not missing.busy
    a.with_name("texadillo-missing.sty").write_text("\\newcommand{\\term}{A}\n")
    fixed = show(page, a)
    retired(missing)
    fixed.get(*formula)
    done(fixed)
    assert fixed.get(*formula)["w"] == small["w"]
    print("Missing package stops the queue, reports its name and recovers after repair")

    # A TeX error after INKNEXT may leave later pictures untried. Lose them on both attempts.
    calls = []

    def failed(command, told):
        calls.append(command)
        Path(told["cwd"], "page.log").write_text("INKNEXT:0\n! Something went wrong\n")

    fixed.latex, fixed.plain = failed, True
    for n in range(5):
        fixed.get("line", str(n))
    done(fixed)
    assert len(calls) == 2 and all(fixed.get("line", str(n)) is False for n in range(5))
    print("A partly completed batch gets at most one retry")

    class Slow(t.Press):
        def latex(self, command, told):
            super().latex([sys.executable, "-c", "import time; time.sleep(20)"], told)

    changed = threading.Event()
    other = Slow(str(b), changed.set)
    other.get("line", "waiting")
    process = Stage.wait(lambda: other.process)
    assert other.work != fixed.work
    other.get("line", "waiting")
    assert not other.want  # a redraw during rendering must not queue the same job twice
    other.stop()
    retired(other)
    assert process.poll() is not None and not changed.is_set()
    previous = fixed
    for n in range(8):
        root = (a, b)[n % 2]
        root.write_text("% revision " + str(n) + "\n" + root.read_text())
        current = show(page, root)
        retired(previous)
        previous = current
    page.state["root"] = None
    page.changed()
    page.leaf()
    retired(previous)
    assert page.press is None
    print("Distinct scratch directories and worker shutdown on document switches passed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as home:
        exercise(home)
