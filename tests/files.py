"""The files behind the page: opening, finding, making, renaming, removing; and the text in them. No browser needed."""
import json, os, sys, time, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Stage
from book import FILES, ONE

N = [0, 0]


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[:700])


def same(what, got, want):
    ok(what, got == want, f"got {got!r}, not {want!r}")


s = Stage(FILES, "lake/one.tex")
t, ed = s.t, s.ed
here = lambda: os.path.relpath(ed.buf.path, s.work + "/library")
put = lambda name, text: open(s.path(name), "w", encoding="utf-8").write(text)

# what is there
d = s.get("files")
same("the title of the document", d["title"], "The Lake")
same("its parts, in reading order", [p["name"] for p in d["parts"]], ["main.tex", "one.tex", "two.tex", "three.tex"])
same("a chapter's headings with their lines", d["parts"][1]["heads"], [[0, "The Boat", 0], [1, "The Shore", 14]])
same("files that no document includes", [p["name"] for p in d["rest"]], ["notes.tex"])
same("every document", sorted((x["title"], x["where"]) for x in d["docs"]), [("On Slow Boats", "boats"), ("The Lake", "lake")])
same("a book has chapters", d["kind"], "chapter")
same("what was open", [x["name"] for x in d["recent"]], ["one.tex"])

# words in all files
h = s.get("search?lantern")
same("words are found in every file, this document first", [x["name"] for x in h], ["one.tex", "two.tex", "two.tex", "notes.tex", "boats.tex"])
same("under which heading", h[0]["head"], "The Shore")
same("on which line", h[0]["line"], 15)
same("the words themselves", (h[2]["before"], h[2]["words"]), ("A ", "lantern")) if len(h) > 2 else None
same("words across a command", len(s.get("search?since%20morning")), 1)
same("hidden notes are not searched", s.get("search?boat%20sinks") + s.get("search?only%20the%20author"), [])
same("nothing asked, nothing found", s.get("search?"), [])

# going about
r = s.do("go", path=s.path("lake/two.tex"), id="a")
ok("to another chapter", r["ok"] and here() == "lake/two.tex", r)
same("the page is told that it has arrived", s.ed.page.state["went"], "a")
r = s.do("go", path=s.path("lake/one.tex"), line=14)
same("to a line", (here(), ed.buf.file_line()), ("lake/one.tex", 14))
r = s.do("go", path=s.path("boats/boats.tex"), doc=True)
same("to another document", here(), "boats/boats.tex")
r = s.do("go", path=s.path("lake/main.tex"), doc=True)
same("and back to where that one was left", (here(), ed.buf.file_line()), ("lake/one.tex", 14))
for bad in ("/etc/passwd", s.path("lake/none.tex"), s.path("../config/texadillo/config"), "", None):
    r = s.do("go", path=bad)
    ok(f"not to {bad}", not r["ok"] and here() == "lake/one.tex", r)
outside = os.path.join(s.work, "elsewhere.tex")
open(outside, "w").write("mine")
for what in ("go", "rename", "remove"):
    ok(f"a file outside the library: no {what}", not s.do(what, path=outside, name="x")["ok"] and os.path.exists(outside))
try:
    urllib.request.urlopen(s.url.rsplit("/", 2)[0] + "/files", timeout=5)
    ok("nobody without the address reads the files", False)
except urllib.error.HTTPError as e:
    same("nobody without the address reads the files", e.code, 404)

# what was written is saved on the way out
s.do("open", n="n1", lo=1, old=ONE.split("\n")[1], kind="p", at=0)
s.do("edit", n="n1", old=ONE.split("\n")[1], text="The boat was new.", kind="p", at=0)
s.do("go", path=s.path("lake/two.tex"))
ok("leaving a file saves it", "The boat was new." in s.read("lake/one.tex"))
s.do("go", path=s.path("lake/one.tex"))

# another program changes the file while there is something unsaved
def quarrel():
    s.do("open", n="n2", lo=1, old=ed.buf.lines()[1], kind="p", at=0)
    s.do("edit", n="n2", old=ed.buf.lines()[1], text="Mine.", kind="p", at=0)
    time.sleep(.02)
    put("lake/one.tex", "\\chapter{Theirs}\nTheirs.\n")
quarrel()
r = s.do("go", path=s.path("lake/two.tex"))
ok("then the page asks before it goes", r.get("outside") and here() == "lake/one.tex", r)
r = s.do("save")
ok("and before it saves", r.get("outside") and "Theirs." in s.read("lake/one.tex"), r)
r = s.do("save", take="theirs")
ok("theirs is taken", r["ok"] and "Theirs." in s.text() and "Mine." not in s.text(), r)
s.do("undo")
ok("and mine comes back with undo", "Mine." in s.text())
r = s.do("save", take="mine")
ok("or mine is kept", r["ok"] and "Mine." in s.read("lake/one.tex") and "Theirs" not in s.read("lake/one.tex"), r)
put("lake/one.tex", ONE)
s.do("go", path=s.path("lake/two.tex"))
s.do("go", path=s.path("lake/one.tex"))
same("a file that changed meanwhile is read anew", s.text(), ONE)

# a new chapter, after the one at hand
r = s.do("part", title="Fog & Rain")
ok("a new chapter", r["ok"] and here() == "lake/Fog-Rain.tex", r)
same("begins with its title", s.read("lake/Fog-Rain.tex"), "\\chapter{Fog \\& Rain}\n\n")
same("and stands in the book after this one", [x for x in s.read("lake/main.tex").split("\n") if "include" in x], ["\\include{one}", "\\include{Fog-Rain}", "\\include{two}", "\\include{three}"])
r = s.do("part", title="Fog, rain")
ok("a name that differs only in capitals is another file here", r["ok"], r)
r = s.do("part", title="Fog Rain")
ok("a name that is taken is refused", not r["ok"] and "already" in r["why"], r)
ok("no chapter without a title", not s.do("part", title="  ")["ok"])

# renamed, wherever the document uses it
r = s.do("rename", path=s.path("lake/Fog-Rain.tex"), name="fog at night")
ok("renamed", r["ok"] and os.path.exists(s.path("lake/fog-at-night.tex")) and not os.path.exists(s.path("lake/Fog-Rain.tex")), r)
ok("in the book too", "\\include{fog-at-night}" in s.read("lake/main.tex") and "Fog-Rain}" not in s.read("lake/main.tex"), s.read("lake/main.tex"))
for bad in ("one", "", "..", "/"):
    r = s.do("rename", path=s.path("lake/fog-at-night.tex"), name=bad)
    ok(f"not to {bad!r}", not r["ok"] and os.path.exists(s.path("lake/fog-at-night.tex")), r)
r = s.do("rename", path=s.path("lake/fog-at-night.tex"), name="../../state/x")
ok("a name is only a name, not a way out of the folder", all(f.startswith(s.work + "/library/lake/") for f in s.get("files")["root"].split() + [p["path"] for p in s.get("files")["parts"]]), r)
s.do("go", path=s.path("lake/one.tex"), line=1)
r = s.do("rename", path=s.path("lake/one.tex"), name="first")
same("the open file is renamed and stays open", (r["ok"], here(), ed.buf.file_line()), (True, "lake/first.tex", 1))
same("with its text", s.read("lake/first.tex"), ONE)
put("lake/three.tex", "% !TeX root = main.tex\n" + s.read("lake/three.tex"))
put("lake/main.pdf", "%PDF-1.4 not really")
t.talks(s.path("lake/main.tex"), claude="abc")
r = s.do("rename", path=s.path("lake/main.tex"), name="book")
ok("the main file is renamed", r["ok"] and os.path.exists(s.path("lake/book.tex")), r)
ok("those that name it follow", "% !TeX root = book.tex" in s.read("lake/three.tex"), s.read("lake/three.tex"))
ok("its PDF goes along", os.path.exists(s.path("lake/book.pdf")) and not os.path.exists(s.path("lake/main.pdf")))
same("the conversation too", (t.talks(s.path("lake/book.tex")), t.talks(s.path("lake/main.tex"))), ({"claude": "abc"}, {}))
same("the page is still in the same document", s.get("files")["root"], s.path("lake/book.tex"))

# removed, and brought back
before = s.read("lake/book.tex"), s.read("lake/two.tex")
r = s.do("remove", path=s.path("lake/two.tex"))
ok("removed", r["ok"] and not os.path.exists(s.path("lake/two.tex")) and "{two}" not in s.read("lake/book.tex"), r)
r = s.do("restore", undo=r["undo"])
same("and back, as it was", (r["ok"], s.read("lake/book.tex"), s.read("lake/two.tex")), (True, *before))
s.do("go", path=s.path("lake/two.tex"))
r = s.do("remove", path=s.path("lake/two.tex"))
ok("the open file: another one opens", r["ok"] and here() == "lake/book.tex", (r, here()))
put("lake/book.tex", s.read("lake/book.tex") + "% changed since\n")
r = s.do("restore", undo=r["undo"])
ok("if the book has changed since, it says so", r["ok"] and "changed since" in r["note"] and s.read("lake/two.tex") == before[1] and "% changed since" in s.read("lake/book.tex"), r)
put("lake/book.tex", before[0])
r = s.do("remove", path=s.path("lake/notes.tex"))
put("lake/notes.tex", "new ones")
r2 = s.do("restore", undo=r["undo"])
ok("it does not come back on top of another file", not r2["ok"] and s.read("lake/notes.tex") == "new ones", r2)
ok("and is not lost", any("notes.tex" in f for f in os.listdir(s.work + "/state/texadillo/removed")))
for bad in ("../../config/texadillo/config", "", "x"):
    ok(f"nothing else is brought back: {bad!r}", not s.do("restore", undo=bad)["ok"])
s.do("go", path=s.path("lake/book.tex"))
r = s.do("remove", path=s.path("lake/book.tex"))
ok("a main file: its chapters stay, another document opens", r["ok"] and here() == "boats/boats.tex" and os.path.exists(s.path("lake/two.tex")), (r, here()))
r = s.do("remove", path=s.path("boats/boats.tex"))
ok("the last document stays", not r["ok"] and os.path.exists(s.path("boats/boats.tex")), r)

# a paper in one file
r = s.do("part", title="Results", line=5)
x = s.read("boats/boats.tex") if not ed.buf.dirty else s.text()
ok("a new section goes after the one at hand", r["ok"] and x.index("{Introduction}") < x.index("{Results}") < x.index("{Method}"), x)
s.do("go", path=s.path("boats/boats.tex"), line=0)
r = s.do("part", title="The End")
x = s.text()
ok("or at the end, before \\end{document}", x.index("{Method}") < x.index("{The End}") < x.index("\\end{document}"), x)
ok("a line for the page to write on", s.ed.buf.lines()[r["write"]] == "\\section{The End}", r)
r = s.do("paper", title="On Fog: 100% wet")
ok("a new paper", r["ok"] and here() == "On-Fog-100-wet/On-Fog-100-wet.tex" and "\\title{On Fog: 100\\% wet}" in s.text(), (r, here()))
r = s.do("paper", title="On Fog 100 wet")
ok("not twice", not r["ok"] and "already" in r["why"] and s.thread.is_alive(), r)

# lines that end as on Windows
os.makedirs(s.path("win"))
W = "\\documentclass{article}\r\n\\begin{document}\r\n\\input{a}\r\n\\input{b}\r\n\\end{document}\r\n"
open(s.path("win/win.tex"), "w", newline="").write(W)
for n in "ab":
    open(s.path(f"win/{n}.tex"), "w", newline="").write("\\section{%s}\r\nText.\r\n" % n.upper())
s.do("go", path=s.path("win/win.tex"), doc=True)
s.do("go", path=s.path("win/a.tex"))
s.do("rename", path=s.path("win/b.tex"), name="c")
raw = open(s.path("win/win.tex"), newline="").read()
same("files with Windows line ends keep them", raw, W.replace("{b}", "{c}"))

# names that are also in the word \\include, or that others begin with
os.makedirs(s.path("short"))
put("short/short.tex", "\\documentclass{article}\n\\begin{document}\n\\include{n} % \\include{n}\n\\input{in.tex}\\input{ n }\n\\input{inn}\n\\end{document}\n")
for n in ("n", "in", "inn"):
    put(f"short/{n}.tex", "\\section{%s}\n" % n)
s.do("go", path=s.path("short/short.tex"), doc=True)
s.do("rename", path=s.path("short/n.tex"), name="c")
s.do("rename", path=s.path("short/in.tex"), name="put")
same("only the name changes, wherever it is used, and not in comments", s.read("short/short.tex").split("\n")[2:5], ["\\include{c} % \\include{n}", "\\input{put.tex}\\input{c}", "\\input{inn}"])
s.do("go", path=s.path("short/c.tex"))
r = s.do("part", title="Next")
same("a new one after a short name", s.read("short/short.tex").split("\n")[2:4], ["\\include{c} % \\include{n}", "\\include{Next}"])

# all of the code, and all of the text
put("lake/book.tex", before[0])
put("lake/first.tex", ONE)
s.do("go", path=s.path("lake/book.tex"), doc=True)
s.do("go", path=s.path("lake/first.tex"), line=6)
r = s.do("code")
same("all of the code", r["text"], ONE)
s.do("open", n="c", lo=0, old=ONE, kind="s", at=0)
s.do("edit", n="c", old=ONE, text=ONE + "\nMore.\n", kind="s", at=0)
same("is written as a whole", s.text(), ONE + "\nMore.\n")
s.do("close", n="c")
s.do("undo")
r = s.do("whole", n="review")
ok("all of the text has a line for each hidden note", r["text"].count("% (hidden note 1)") == 1 and "sinks" not in r["text"] and "only the author" not in r["text"], r["text"])
same("and knows where its lines are", ed.buf.lines()[r["rows"][-1]], r["text"].split("\n")[-1])
text = r["text"]
r = s.do("swap", n="review", text=text.replace("old and slow", "old, and slow") + "\nIt was cold.")
want = ONE.replace("old and slow", "old, and slow").replace("did not wave.\n", "did not wave.\nIt was cold.\n")
same("changed, with the hidden notes in their place", (r["ok"], s.text()), (True, want))
s.do("undo")
same("in one step", s.text(), ONE)
for bad in (text.replace("% (hidden note 1)\n", ""), text + "\n% (hidden note 1)", text.replace("note 1", "note 2")):
    s.do("whole", n="review")
    r = s.do("swap", n="review", text=bad)
    ok("a text that lost or moved a hidden note is refused", not r["ok"] and s.text() == ONE, r)
s.do("whole", n="review")
s.do("open", n="other", lo=1, old=ONE.split("\n")[1], kind="p")
s.do("edit", n="other", old=ONE.split("\n")[1], text="Another beginning.")
r = s.do("swap", n="review", text=text.replace("old", "new"))
ok("a text that changed meanwhile is left alone", not r["ok"] and "Another beginning." in s.text(), r)
s.do("undo")

# what an answer makes of a passage
P = "One two three.\nTwo two four.\n\nFive   six\nseven."
same("a whole new passage", t.revise(P, "Sure. <text>\nNew.\n</text> Done."), ("New.", ""))
same("one place", t.revise(P, "<old>three.</old><new>3.</new> Done."), (P.replace("three", "3"), ""))
same("two places", t.revise(P, "<old>One</old><new>1</new>\n<old>Two two</old>\n<new>2</new>"), (P.replace("One", "1").replace("Two two", "2"), ""))
same("lines broken elsewhere", t.revise(P, "<old>Five six seven.</old><new>5 6 7.</new>"), (P.replace("Five   six\nseven.", "5 6 7."), ""))
same("a place that is taken out", t.revise(P, "<old>One </old><new></new>"), (P.replace("One ", ""), ""))
for bad in ("<old>two</old><new>2</new>", "<old>nine</old><new>9</new>", "<old></old><new>9</new>", "<old>One two</old><new>a</new><old>two three</old><new>b</new>"):
    r = t.revise(P, bad)
    ok("unclear places change nothing: " + bad, r[0] is None and r[1], r)
same("only an answer", t.revise(P, "It is fine."), (None, ""))
same("LaTeX is taken as it is", t.revise("$\\alpha$ a", "<old>$\\alpha$</old><new>$\\beta\\1$</new>")[0], "$\\beta\\1$ a")

# the preamble learns to draw
r = s.do("tikz")
ok("TikZ is added before the text begins", r["ok"] and "\\usepackage{tikz}\n\\begin{document}" in s.read("lake/book.tex"), s.read("lake/book.tex"))
s.wait(lambda: s.ed.page.message("x", set())["tikz"], 10, "for the page to know of it")

# settings
r = s.do("set", use="off")
ok("Talk is turned off", r["ok"] and not ed.cfg.talk and "talk = off" in open(s.work + "/config/texadillo/config").read(), r)
r = s.do("ask", passage="x", text="y", before="", after="", lo=0, n="1", id=1)
ok("then nothing is asked", not r["ok"] and s.ed.page.agent is None, r)
s.do("set", use="on")

# conversations from when the program was called texink go on where they began, others in the program's own folder
began = []


class Listener:
    def __init__(self, name, folder, model="", careful=False, old=None):
        began.append([os.path.relpath(folder, s.work), old])
        raise OSError("enough")


programs, t.programs, t.Agent = t.programs, lambda: ["claude"], Listener
t.note("texink.json", {"folder": s.work + "/state/texink/talk", "ids": ["one"]})
for kept in ("one", "two", None):
    t.talks(ed.page.doc(), claude=kept)
    review = s.do("whole", n="1")
    s.do("ask", passage=review["text"], text="y", n="1", id=1)
    s.wait(lambda: len(began) and ed.page.talk.get("test", {}).get("done"), 5, "for the answer")
    ed.page.talk.pop("test")
same("each conversation has its folder", began, [["state/texink/talk", "one"], ["state/texadillo/talk", "two"], ["state/texadillo/talk", None]])
t.programs = programs

# settings that still have the old name in them
cfg = s.work + "/config/texadillo/config"
now = open(cfg).read()
open(cfg, "w").write(now.replace("[texadillo]", "[texink]") + "width = 61\n")
c = t.Config()
same("they are read", [c.width, c.library], [61, s.work + "/library"])
same("and changed", [c.put(width="62"), t.Config().width, open(cfg).read().count("[texadillo]"), "[texink]" in open(cfg).read(), os.path.exists(cfg + ".old")], [None, 62, 1, False, False])
open(cfg, "w").write(now)

r = s.do("set", library="/no/such/folder")
ok("no library where there is no folder", not r["ok"] and ed.cfg.library == s.work + "/library", r)
s.do("look", look={"theme": "night", "face": "<b>", "junk": 1})
same("how the page looks is remembered, and nothing else", json.load(open(s.work + "/state/texadillo/page.json")), {"theme": "night"})
ok("the editor is well", s.thread.is_alive() and not s.fell, s.fell)
s.close()
print(f"files: {N[0]} ok, {N[1]} BAD")
sys.exit(bool(N[1]))
