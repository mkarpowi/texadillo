"""Passages shared by the browser and the terminal. No live agent or browser."""
from stage import Stage


def offline(t):
    t.programs = lambda: []


def stage(text):
    return Stage({"one.tex": text, "two.tex": text}, "one.tex", offline)


def insert(s, text):
    old = s.text()
    s.screen.press("c-home")
    s.screen.press("paste", text)
    s.wait(lambda: s.text() == text + old, 5, "for the terminal edit")


twice = "Repeated.\n\nRepeated.\n"
s = stage(twice)
assert s.do("open", lo=0, old="Repeated.", kind="p", n="first")["ok"]
insert(s, "Important ")
assert not s.do("edit", n="first", old="Repeated.", text="Browser draft.")["ok"]
assert not s.do("open", lo=0, old="Repeated.", kind="p", n="retry")["ok"]
assert s.text() == "Important " + twice
assert s.do("open", lo=2, old="Repeated.", kind="p", n="second")["ok"]
insert(s, "Introduction.\n\n")
assert s.do("edit", n="second", old="Repeated.", text="Browser draft.")["ok"]
assert s.text() == "Introduction.\n\nImportant Repeated.\n\nBrowser draft.\n"
s.close()

s = stage(twice)
assert s.do("open", lo=0, old="Repeated.", kind="p", n="first")["ok"]
insert(s, "Repeated.\n\n")
assert not s.do("edit", n="first", old="Repeated.", text="Ambiguous.")["ok"]
assert s.text() == "Repeated.\n\n" + twice
s.close()

s = stage("First draft.\n")
assert s.do("whole", who="A", n="one")["text"] == "First draft."
insert(s, "Important ")
assert s.do("whole", who="B", n="two")["text"] == "Important First draft."
assert not s.do("swap", who="A", n="one", text="Edited draft.")["ok"]
assert not s.do("swap", who="A", n="two", text="Edited draft.")["ok"]
assert not s.do("swap", who="B", n="one", text="Edited draft.")["ok"]
assert not s.do("swap", who="B", text="Edited draft.")["ok"]
assert s.text() == "Important First draft.\n"
assert s.do("swap", who="B", n="two", text="Important edit.")["ok"]
assert s.text() == "Important edit.\n"
assert not s.do("swap", who="B", n="two", text="Again.")["ok"]
s.close()

s = stage("Same draft.\n")
assert s.do("whole", n="one")["ok"]
assert s.do("go", path=s.path("two.tex"))["ok"]
assert not s.do("swap", n="one", text="Wrong file.")["ok"]
assert s.text() == "Same draft.\n"
s.close()

private = "\\documentclass{article}\n\\begin{document}\n% Private\n\\begin{secret}\nSecret\n\\end{secret}\n\\end{document}\n"
s = stage(private)
assert not s.do("whole", n="one")["ok"]
assert s.do("open", lo=0, old=private, kind="s", n="code")["ok"]
assert not s.do("passage", n="code", before=private.split("Secret")[0], passage="Secret")["ok"]
assert not s.do("passage", n="code", before="", passage=private)["ok"]
assert s.text() == private
s.close()

s = stage("Open.\n\\begin{secret}\n% \\end{secret}\nStill hidden.\n\\end{secret}\nEnd.\n")
assert s.do("whole", n="one")["text"] == "Open.\n% (hidden note 1)\nEnd."
assert not s.do("ask", n="one", id=2, passage=s.text(), text="Edit this")["ok"]
s.close()

unfinished = "\\title{Unfinished\n\\begin{document}\nSelected.\n\nNearby.\n\nPrivate appendix.\n\\end{document}\n"
s = stage(unfinished)
assert s.do("open", lo=2, old="Selected.", kind="p", n="piece")["ok"]
assert s.do("passage", n="piece", before="", passage="Selected.")["ok"]
assert s.ed.page.reviews["test"]["title"] == "one.tex"
s.close()
print("passages: duplicate ranges, concurrent reviews, hidden text and file changes ok")
