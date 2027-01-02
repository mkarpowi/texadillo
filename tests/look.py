"""The page in a real browser: CHROME=/path/to/chrome-headless-shell python3 tests/look.py [part ...]
Parts: panel, git, write, draw, code, pdf, marks, keys, looks, bar, sizes, card, talk, whole, voice, passages. Without a name, all of them."""
import json, os, subprocess, sys, time, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Browser, Eleven, Stage
from book import FILES, ONE

N = [0, 0]


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[:600])


def same(what, got, want):
    ok(what, got == want, f"got {got!r}, not {want!r}")


class Parrot:
    """In the place of Claude: it says what it was told to say, and keeps what it was asked."""
    says, asked, hold, made = [], [], False, 0

    def __init__(self, name, folder, model="", careful=False, old=None):
        self.name, self.told, self.old, self.busy, self.id, self.shut = name, None, bool(old), False, "talk-1", False
        Parrot.made += 1
        self.p = type("P", (), {"poll": lambda self: None})()

    def ask(self, text):
        Parrot.asked.append(text)
        reply = Parrot.says.pop(0) if Parrot.says else "Yes."
        while Parrot.hold and not self.shut:
            time.sleep(.02)
        if self.shut:
            raise OSError("it was closed")
        for k in range(20, len(reply) + 20, 20):
            time.sleep(.01)
            yield reply[:k]

    def close(self):
        self.shut = True


def before(t):
    t.Agent = Parrot
    t.programs = lambda: ["claude"]
    t.models = lambda old=False: [("claude", [("", "As set in Claude Code"), ("opus", "Opus")])]


def visible(b, sel):
    return b.js("(function(){var e=document.querySelector(%s);if(!e)return false;var r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'})()" % json.dumps(sel))


def text(b, sel):
    return b.js("(function(){var e=document.querySelector(%s);return e?e.textContent:null})()" % json.dumps(sel))


def click_text(b, sel, words):
    """The button of a list that says this."""
    b.wait("[].some.call(document.querySelectorAll(%s),function(e){return e.textContent.indexOf(%s)>=0})" % (json.dumps(sel), json.dumps(words)), 10)
    b.js("[].forEach.call(document.querySelectorAll('[data-aim]'),function(e){e.removeAttribute('data-aim')});[].filter.call(document.querySelectorAll(%s),function(e){return e.textContent.indexOf(%s)>=0})[0].setAttribute('data-aim','1')" % (json.dumps(sel), json.dumps(words)))
    b.tap("[data-aim]")


def mark(b, words):
    """Mark words on the page, as a finger or a mouse would."""
    b.js("""(function(q){var w=document.createTreeWalker(document.getElementById('p'),4),n,i,r;while(n=w.nextNode()){i=n.data.indexOf(q);if(i>=0){r=document.createRange();r.setStart(n,i);r.setEnd(n,i+q.length);
      var s=getSelection();s.removeAllRanges();s.addRange(r);return}}throw Error('not on the page: '+q)})(%s)""" % json.dumps(words))


def start(first="lake/one.tex", w=412, h=915, touch=True, dark=False, files=FILES, prepare=before):
    s = Stage(files, first, prepare)
    b = Browser(os.environ["CHROME"], s.work + "/chrome")
    b.screen(w, h, touch, dark)
    b.go(s.url)
    b.wait("document.readyState==='complete'&&document.querySelectorAll('#p>*').length>0")
    b.wait("!!document.querySelector('#end button')||!document.getElementById('w').textContent.match(/^0/)", 10)
    b.js("document.fonts.ready.then(function(){return 1})")
    return s, b


def part_panel():
    s, b = start()
    b.tap("#bs")
    b.wait("document.querySelectorAll('.it').length>4")
    time.sleep(.35)
    same("the open chapter is marked", text(b, ".it.on .tt"), "The Boat")
    click_text(b, "#list .nm", "The Lantern")
    b.wait("document.querySelector('#p h1').textContent==='The Lantern'")
    ok("the panel goes away when a file opens", not b.js("document.body.classList.contains('panel')"))
    same("the terminal follows", os.path.basename(s.ed.buf.path), "two.tex")
    same("the parts before and after", b.wait("document.querySelectorAll('#end button').length===2&&document.getElementById('end').textContent"), "The one beforeThe BoatNextThe Morning After")
    click_text(b, "#end button", "Next")
    b.wait("document.querySelector('#p h1').textContent==='The Morning After'")
    same("the last has none after it", b.wait("document.querySelectorAll('#end button').length===1&&document.getElementById('end').textContent"), "The one beforeThe Lantern")
    # by finger
    b.drag(120, 500, 240)
    b.wait("document.body.classList.contains('panel')", 5)
    time.sleep(.35)
    b.drag(300, 500, -240)
    b.wait("!document.body.classList.contains('panel')", 5)
    b.drag(200, 500, 10, 240)
    ok("a finger that scrolls does not open it", not b.js("document.body.classList.contains('panel')"))
    # Android's Back
    time.sleep(.4)
    b.tap("#bs")
    b.wait("document.body.classList.contains('panel')")
    b.js("history.back()")
    b.wait("!document.body.classList.contains('panel')", 5)
    ok("Back closes the panel and stays on the page", b.js("location.href") == s.url and b.js("!!document.querySelector('#p h1')"))
    # words in every file
    time.sleep(.4)
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#sq")
    b.type("lantern")
    b.wait("document.querySelectorAll('#list mark').length>=5", 10)
    same("the words are marked in what was found", text(b, "#list mark"), "lantern")
    click_text(b, "#list .nm", "Slow boats arrive")
    b.wait("document.querySelector('#p h2').textContent==='Introduction'")
    b.wait("!document.getElementById('fb').hidden", 5)
    same("a tap leads to the words", (text(b, "#fn"), b.js("CSS.highlights.get('here').size")), ("1 of 1", 1))
    b.tap("#fx")
    # outline, recent
    time.sleep(.3)
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#th")
    same("the outline", b.js("[].map.call(document.querySelectorAll('#list .tt'),function(e){return e.textContent}).join()"), "Introduction,Method")
    click_text(b, "#list .nm", "Method")
    s.wait(lambda: s.ed.buf.line == "\\section{Method}", 5, "for the heading")
    time.sleep(.3)
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#to")
    click_text(b, "#list .nm", "The Boat")
    b.wait("document.querySelector('#p h1')&&document.querySelector('#p h1').textContent==='The Boat'")
    # making, renaming, deleting
    time.sleep(.3)
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#tf")
    b.tap("#nc")
    b.type("The Storm")
    b.key("Enter")
    b.wait("document.querySelector('#p .ed textarea')&&document.querySelector('#p .ed textarea').value==='\\\\chapter{The Storm}'", 10)
    b.key("Enter")
    b.type("It came at noon.")
    s.wait(lambda: s.text() == "\\chapter{The Storm}\n\nIt came at noon.\n\n", 5, s.text())
    ok("a new chapter, and one writes on at once", "\\include{The-Storm}" in s.read("lake/main.tex"))
    done(b)
    time.sleep(.2)
    b.tap("#bs")
    time.sleep(.5)
    b.tap(".it.on .mo")
    click_text(b, "#box button", "Rename")
    b.js("document.querySelector('#box input').select()")
    b.type("storm")
    b.key("Enter")
    s.wait(lambda: os.path.exists(s.path("lake/storm.tex")), 5, "for the new name")
    b.wait("document.querySelector('.it.on')&&document.querySelector('.it.on small').textContent.indexOf('storm.tex')===0", 5)
    b.tap(".it.on .mo")
    click_text(b, "#box button", "Delete")
    s.wait(lambda: not os.path.exists(s.path("lake/storm.tex")), 5, "for it to go")
    click_text(b, "#n button", "Bring it back")
    s.wait(lambda: os.path.exists(s.path("lake/storm.tex")) and "\\include{storm}" in s.read("lake/main.tex"), 5, "for it to come back")
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()
    # beside the text, on a wide screen
    s, b = start(w=1280, h=800, touch=False)
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#pin")
    time.sleep(.2)
    side, p = b.js("[document.getElementById('side').getBoundingClientRect().right,document.querySelector('#p p').getBoundingClientRect().left]")
    ok("pinned, it stands beside the text", side <= p and b.js("document.body.classList.contains('dock')"), (side, p))
    ok("and stays when a file opens", (click_text(b, "#list .nm", "The Lantern"), b.wait("document.querySelector('#p h1').textContent==='The Lantern'"), b.js("document.body.classList.contains('dock')"))[2])
    g = b.js("[document.getElementById('gl'),document.querySelector('#p p'),document.getElementById('gr')].map(function(e){var r=e.getBoundingClientRect();return[r.left,r.right]})")
    ok("the handles stand at the edges of the text", g[0][0] >= 330 and abs((g[0][0] + g[0][1]) / 2 - g[1][0]) < 40 and abs((g[2][0] + g[2][1]) / 2 - g[1][1]) < 40, g)
    b.go(s.url)
    b.wait("document.body&&document.body.classList.contains('dock')&&document.querySelectorAll('.it').length>4", 10)
    b.screen(700, 800)
    b.wait("!document.body.classList.contains('dock')", 5)
    b.screen(1280, 800)
    b.wait("document.body.classList.contains('dock')", 5)
    same("no mistakes in the page, wide", b.errors, [])
    b.close(), s.close()


def gitted(t):
    """A git of its own, never the author's."""
    before(t)
    os.environ.update(GIT_CONFIG_GLOBAL=t.HOME + "/gitconfig", GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=t.HOME)
    with open(t.HOME + "/gitconfig", "w") as f:
        f.write("[user]\n name = A. Writer\n email = a@example.com\n[init]\n defaultBranch = main\n")


# what does not fit in the panel, or lies under something else; also with the panel scrolled to its end
CRAMPED = """(function(){var out=[],s=document.getElementById('side').getBoundingClientRect();[].forEach.call(document.querySelectorAll('#tabs button,#git button,#git textarea,#git input,#git b,#git small,#gx input,#gx button,#gv button,#gv b,#gt,#box button,#box input'),function(e){
 var r=e.getBoundingClientRect(),n=e.id||e.className||e.textContent;if(!r.width||!r.height)return;if(r.left<s.left-1||r.right>s.right+1)out.push(n+' sticks out');if(/BUTTON/.test(e.tagName)&&e.scrollWidth>e.clientWidth+1)out.push(n+' is cut off');
 if(e.tagName==='BUTTON'&&(r.width<43||r.height<42))out.push(n+' is small: '+Math.round(r.width)+' x '+Math.round(r.height))});
 var g=document.getElementById('git');if(g.scrollWidth>g.clientWidth+1)out.push('it scrolls sideways');return out.join('; ')})()"""


def part_git():
    s, b = start(prepare=gitted)
    lake, other, server = s.path("lake"), s.work + "/other", s.work + "/server.git"

    def git(*a, at=lake):
        r = subprocess.run(["git", *a], cwd=at, capture_output=True, text=True)
        assert not r.returncode, (a, r.stderr)
        return r.stdout.strip()

    def fits(what):
        for w, h, touch in ((320, 640, True), (412, 915, True), (915, 412, True), (1280, 800, False), (412, 915, True)):
            b.screen(w, h, touch)
            time.sleep(.12)
            same(f"{what} fits {w} x {h}", b.js(CRAMPED), "")
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#tg")
    b.wait("/no git yet/.test(document.getElementById('gb').textContent)", 10)
    fits("a folder without git")
    extra = ["private-%03d.txt" % n for n in range(201)] + ["__proto__", "constructor"]
    for name in extra:
        open(lake + "/" + name, "w").close()
    click_text(b, "#gb button", "Keep versions here")
    b.wait("document.querySelectorAll('#gf .it').length===209", 10)
    same("only book files go in at first", text(b, "#gk"), "Commit 4 files")
    b.js("document.querySelectorAll('#gf input')[208].click()")
    same("the last checkbox can be selected", text(b, "#gk"), "Commit 5 files")
    b.js("document.querySelectorAll('#gf input')[208].click()")
    b.tap("#gk")
    b.wait("/few words/.test(document.getElementById('n').textContent)", 5)
    b.type("The lake")
    b.tap("#gk")
    b.wait("document.querySelectorAll('#gf .it').length===205", 10)
    same("the exact committed paths", git("ls-tree", "--name-only", "HEAD").splitlines(),
         ["main.tex", "one.tex", "three.tex", "two.tex"])
    for name in extra:
        os.unlink(lake + "/" + name)
    git("add", ".gitignore", "notes.tex")
    git("commit", "--amend", "--no-edit", "-q")
    same("the commit", (git("log", "--format=%s"), text(b, "#gh .tt"), b.js("document.getElementById('gm').value")), ("The lake", "The lake", ""))
    # to a server
    git("init", "-q", "--bare", "-b", "main", server, at=s.work)
    b.tap("#gps")
    b.wait("!document.getElementById('box').hidden", 10)
    fits("the question where to push")
    b.type(server)
    b.key("Enter")
    b.wait("/^Pushed main/.test(document.getElementById('n').textContent)", 15)
    same("it is there", git("rev-parse", "main", at=server), git("rev-parse", "HEAD"))
    git("clone", "-q", server, other, at=s.work)
    # writing, then git: what is written goes in without saving it by hand
    b.tap("#sx")
    time.sleep(.35)
    b.js("document.querySelector('#p p').click()")
    b.wait("!!document.querySelector('#p .ed textarea')", 5)
    b.key("End")
    b.type(" At last")
    b.wait("!document.getElementById('sv').hidden", 5)
    open(lake + "/plan.txt", "w").write("a plan\n")
    b.tap("#bs")
    time.sleep(.35)
    b.wait("document.querySelectorAll('#gf .it').length>0", 10)
    b.tap("#tg")
    b.wait("document.querySelectorAll('#gf .it').length===2", 10)
    same("a new file that is not in the document stays out, until it is ticked", (text(b, "#gk"), b.js("[].map.call(document.querySelectorAll('#gf input'),function(e){return e.checked}).join()")), ("Commit 1 file", "true,false"))
    b.js("document.querySelectorAll('#gf input')[1].click()")
    same("ticked", text(b, "#gk"), "Commit 2 files")
    b.js("document.querySelectorAll('#gf input')[1].click()")
    fits("what changed")
    click_text(b, "#gf .nm", "one.tex")
    b.wait("!document.getElementById('gv').hidden", 10)
    ok("word by word", "At last" in b.js("[].map.call(document.querySelectorAll('#gt ins'),function(e){return e.textContent}).join()"), text(b, "#gt"))
    fits("the changes")
    b.js("history.back()")
    b.wait("document.getElementById('gv').hidden", 5)
    ok("Back closes the changes, not the panel", b.js("document.body.classList.contains('panel')"))
    b.tap("#gm")
    b.type("At last")
    b.tap("#gk")
    b.wait("document.getElementById('gps').textContent==='Push 1'", 10)
    same("only that", git("show", "--name-only", "--format=%s", "HEAD").split(), ["At", "last", "one.tex"])
    # both changed the same words
    p = other + "/one.tex"
    now = open(p).read()
    line = next(l for l in now.split("\n") if l.startswith("The boat was old"))
    open(p, "w").write(now.replace(line, "The boat was red."))
    git("commit", "-qam", "Red", at=other), git("push", "-q", at=other)
    b.tap("#gps")
    b.wait("/Pull first/.test(document.getElementById('n').textContent)", 15)
    click_text(b, "#n button", "Pull")
    b.wait("/Whose words/.test(document.getElementById('n').textContent)", 15)
    ok("nothing has changed yet", "At last" in s.text() and "red" not in s.text())
    click_text(b, "#n button", "Take theirs")
    b.wait("/^Pulled 1 commit/.test(document.getElementById('n').textContent)", 15)
    b.wait("/The boat was red/.test(document.getElementById('p').textContent)", 10)
    ok("theirs is on the page", "The boat was red." in s.text())
    b.wait("document.getElementById('gps').textContent==='Push 2'", 10)
    b.tap("#gps")
    b.wait("/^Pushed 2/.test(document.getElementById('n').textContent)", 15)
    # any command, and one that can lose work
    b.tap("#gi")
    b.type("log --oneline")
    b.key("Enter")
    b.wait("!document.getElementById('gv').hidden", 10)
    ok("a command says what it says", "Red" in text(b, "#gt") and "At last" in text(b, "#gt"), text(b, "#gt"))
    b.tap("#gz")
    open(lake + "/one.tex", "a").write("To be lost.\n")
    b.tap("#gi")
    b.type("reset --hard")
    b.key("Enter")
    b.wait("!document.getElementById('box').hidden", 10)
    ok("asked before", "throw away" in text(b, "#box") and "To be lost" in s.read("lake/one.tex"))
    click_text(b, "#box button", "Run it")
    b.wait("!document.getElementById('gv').hidden", 10)
    ok("then done", "To be lost" not in s.read("lake/one.tex"))
    b.tap("#gz")
    # a long one can be stopped, and one writes meanwhile
    open(s.work + "/ssh", "w").write("#!/bin/sh\nsleep 60\n")
    os.chmod(s.work + "/ssh", 0o755)
    os.environ["GIT_SSH_COMMAND"] = s.work + "/ssh"
    git("remote", "set-url", "origin", "git@example.invalid:book.git")
    b.tap("#gpl")
    b.wait("document.getElementById('gst').getBoundingClientRect().width>0", 10)
    s.wait(lambda: s.ed.git.p, 10, "for git")
    fits("git at work")
    b.tap("#sx")
    time.sleep(.35)
    b.js("document.querySelector('#p p').click()")
    b.wait("!!document.querySelector('#p .ed textarea')", 5)
    b.type("Meanwhile ")
    s.wait(lambda: "Meanwhile " in s.text(), 5, "for the words")
    ok("one writes while git works", s.ed.git.busy == "pull")
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#gst")
    b.wait("/Stopped/.test(document.getElementById('n').textContent)&&document.getElementById('gst').getBoundingClientRect().width===0", 15)
    os.environ.pop("GIT_SSH_COMMAND")
    b.tap("#tf")
    ok("the files again", visible(b, "#list") and not visible(b, "#git") and not visible(b, "#gx") and visible(b, "#sq"))
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def tool(b, k):
    b.js("document.querySelector('#kit [data-k=%s]').scrollIntoView({inline:'center'})" % k)
    b.tap("#kit [data-k=%s]" % k)


def done(b):
    """The last of the tools; on a phone the row is moved to it, as with a finger."""
    b.js("document.getElementById('dn').scrollIntoView({inline:'center'})")
    b.tap("#dn")


def to_end(b):
    b.js("(function(){var t=document.activeElement;t.setSelectionRange(t.value.length,t.value.length)})()")


def value(b):
    """The piece that is written in: its text, and where the cursor is."""
    return b.js("(function(){var t=document.activeElement;return t&&t.closest('.ed')?[t.value,t.selectionStart,t.selectionEnd]:[null]})()")


def part_write():
    s, b = start()
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    b.js("(function(){var t=document.querySelector('#p .ed textarea'),i=t.value.indexOf('old');t.setSelectionRange(i,i+3)})()")
    tool(b, "i")
    ok("emphasis", "\\emph{old} and slow" in value(b)[0], value(b))
    b.js("(function(){var t=document.querySelector('#p .ed textarea'),i=t.value.indexOf('old');t.setSelectionRange(i,i+3)})()")
    tool(b, "i")
    ok("and away again", "was old and slow" in value(b)[0], value(b))
    tool(b, "b")
    ok("bold", "\\textbf{old}" in value(b)[0])
    s.wait(lambda: "\\textbf{old}" in s.text(), 5, "for the terminal")
    ok("the keyboard stays", b.js("document.activeElement===document.querySelector('#p .ed textarea')"))
    to_end(b)
    b.key("Enter")
    b.type("A day at sea")
    tool(b, "h")
    same("a line becomes a heading", value(b)[0], "\\section{A day at sea}")
    tool(b, "h")
    same("a smaller one", value(b)[0], "\\subsection{A day at sea}")
    tool(b, "h")
    same("and a line again", value(b)[0], "A day at sea")
    tool(b, "h")
    b.key("Enter")
    same("Enter after a heading starts a paragraph", value(b)[0], "")
    b.type("oil")
    tool(b, "l")
    same("a list", value(b)[0], "\\begin{itemize}\n  \\item oil\n\\end{itemize}")
    b.key("Enter")
    b.type("wick")
    same("Enter gives the next item", value(b)[0], "\\begin{itemize}\n  \\item oil\n  \\item wick\n\\end{itemize}")
    tool(b, "l")
    ok("with numbers", value(b)[0].startswith("\\begin{enumerate}") and value(b)[0].endswith("\\end{enumerate}"), value(b))
    tool(b, "l")
    b.key("Enter")
    b.key("Enter")
    same("an empty item ends the list", value(b)[0], "")
    s.wait(lambda: "\\item wick\n\\end{itemize}\n" in s.text(), 5, s.text())
    b.type("The sum is ")
    tool(b, "m")
    b.type("a+b")
    same("a formula in the line", value(b)[0], "The sum is $a+b$")
    tool(b, "n")
    click_text(b, "#n button", "Formula")
    b.wait("document.querySelector('#p .ed.m textarea')")
    b.type("c = a + b")
    s.wait(lambda: "The sum is $a+b$\n\n\\begin{equation}\n  c = a + b\n\\end{equation}\n" in s.text(), 5, s.text())
    b.wait("!!document.querySelector('#p .ed.m .live img')", 40)
    ok("a formula is drawn while it is written", True)
    b.js("(function(){var t=document.querySelector('#p .ed.m textarea'),i=t.value.indexOf('c =');t.setSelectionRange(i,i+1)})()")
    b.type("\\nosuchthing")
    b.wait("!!document.querySelector('#p .ed.m .why')", 40)
    same("a mistake is named with its line", text(b, "#p .ed.m .why"), "Line 2: Unknown command \\nosuchthing")
    ok("and the last good picture stays", b.js("!!document.querySelector('#p .ed.m .live .old img')"))
    tool(b, "u")
    b.wait("!document.querySelector('#p .ed')")
    ok("undo", "nosuchthing" not in s.text() or "Undone" in text(b, "#n"), text(b, "#n"))
    v = s.ed.buf.version
    click_text(b, "#n button", "Redo")
    s.wait(lambda: s.ed.buf.version > v, 5, "for redo")
    # a heading above a long paragraph
    b.js("document.querySelector('#p>p').scrollIntoView({block:'center'})")
    b.tap("#p>p")
    b.wait("document.querySelector('#p .ed.p textarea')")
    long = value(b)[0]
    tool(b, "h")
    same("a long paragraph gets a heading above it", value(b), ["\\section{}\n" + long, 9, 9])
    tool(b, "h")
    same("one, which gets smaller", value(b)[0], "\\subsection{}\n" + long)
    tool(b, "h")
    same("and goes away", value(b)[0], long)
    done(b)
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def part_draw():
    s, b = start("lake/three.tex")
    # a diagram, in a document that does not load TikZ yet
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    tool(b, "n")
    click_text(b, "#n button", "Diagram")
    click_text(b, "#n button", "Add it")
    s.wait(lambda: "\\usepackage{tikz}" in s.read("lake/main.tex"), 5, "for the preamble")
    b.wait("!document.querySelector('#p .ed')")
    s.wait(lambda: s.ed.page.message("x", set())["tikz"], 10, "for the page to know")
    seen = set()
    for kind in ("Steps", "States", "Messages", "Ideas"):
        time.sleep(.3)
        b.js("document.querySelector('#p>p').scrollIntoView({block:'center'})")
        b.tap("#p>p")
        b.wait("document.querySelector('#p .ed.p textarea')")
        tool(b, "n")
        click_text(b, "#n button", "Diagram")
        click_text(b, "#n button", kind)
        ok("a new one does not show another's picture", not b.js("!!document.querySelector('#p .ed.m .live .old')"))
        b.wait("!!document.querySelector('#p .ed.m .live figure:not(.old) img')||!!document.querySelector('#p .ed.m .why')", 60)
        ok(kind + " are drawn", b.js("!!document.querySelector('#p .ed.m .live figure:not(.old) img')"), text(b, "#p .ed.m .live"))
        seen.add(b.js("document.querySelector('#p .ed.m .live img').getAttribute('src')"))
        ok("what is to be written over is marked", b.js("(function(){var t=document.querySelector('#p .ed.m textarea');return t.value.slice(t.selectionStart,t.selectionEnd)})()") in ("First", "Off", "Reader", "Main idea"))
        done(b)
    same("each has a picture of its own", len(seen), 4)
    same("no mistakes in the page, drawing", b.errors, [])
    b.close(), s.close()


def part_code():
    s, b = start()
    b.tap("#z")
    b.tap("#lk")
    b.wait("document.querySelector('#p .ed.s textarea')")
    same("all of the LaTeX, with the hidden notes", value(b)[0], ONE)
    ok("and nothing beside it", b.js("document.querySelectorAll('#p>*').length") == 1)
    b.js("(function(){var t=document.querySelector('#p .ed.s textarea'),i=t.value.indexOf('sinks');t.focus();t.setSelectionRange(i,i+5)})()")
    b.type("floats")
    s.wait(lambda: s.text() == ONE.replace("sinks", "floats"), 5, "for the terminal")
    b.key("Enter")
    ok("Enter is a new line here", "floats\n." in value(b)[0])
    done(b)
    b.wait("document.querySelector('#p h1')")
    s.wait(lambda: s.text() == ONE.replace("sinks", "floats\n"), 5, "for the last words")
    b.key("/", 191, 2)
    b.wait("document.querySelector('#p .ed.s textarea')")
    time.sleep(.2)
    b.js("history.back()")
    b.wait("document.querySelector('#p h1')", 5)
    # finding
    time.sleep(.3)
    b.tap("#bf")
    b.type("the")
    same("how many there are", b.wait("/^1 of/.test(document.getElementById('fn').textContent)&&document.getElementById('fn').textContent"), "1 of 7" if False else text(b, "#fn"))
    n = int(text(b, "#fn").split(" of ")[1])
    same("counted right", n, b.js("[].map.call(document.querySelectorAll('#p>*'),function(e){return(e.textContent.toLowerCase().match(/the/g)||[]).length}).reduce(function(a,b){return a+b})"))
    b.key("Enter")
    same("the next one", text(b, "#fn"), f"2 of {n}")
    b.key("Enter", mods=8)
    b.key("Enter", mods=8)
    same("and round to the last", text(b, "#fn"), f"{n} of {n}")
    b.js("document.getElementById('fi').value='since morning';document.getElementById('fi').dispatchEvent(new Event('input'))")
    same("across a change of letters", text(b, "#fn"), "1 of 1")
    b.key("Escape")
    ok("Escape closes it", b.js("document.getElementById('fb').hidden&&!CSS.highlights.get('find')"))
    # another program
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    to_end(b)
    b.type(" Mine.")
    s.wait(lambda: "Mine." in s.text(), 5, "for the terminal")
    open(s.path("lake/one.tex"), "w").write("\\chapter{Theirs}\nTheirs.\n")
    b.key("s", mods=2)
    click_text(b, "#n button", "Keep mine")
    s.wait(lambda: "Mine." in s.read("lake/one.tex"), 5, "for mine")
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    b.type("X")
    s.wait(lambda: s.ed.buf.dirty, 5, "for the terminal")
    open(s.path("lake/one.tex"), "w").write("\\chapter{Theirs}\nTheirs.\n")
    b.key("s", mods=2)
    click_text(b, "#n button", "Take theirs")
    b.wait("document.querySelector('#p h1').textContent==='Theirs'", 5)
    # the PDF and its errors
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    b.type("\\wrong ")
    b.key("s", mods=2)
    b.wait("document.getElementById('w').className==='bad'", 60)
    b.key("Escape")
    b.tap("#w")
    b.wait("/^1\\/1/.test(document.getElementById('n').textContent)", 5)
    ok("a tap on the errors goes to the first", "Unknown command \\wrong" in text(b, "#n"), text(b, "#n"))
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def part_pdf():
    s, b = start("boats/boats.tex")
    viewer = []
    s.t.open_pdf = lambda pdf: viewer.append(pdf) or ""
    paper = s.read("boats/boats.tex")
    buttons = lambda: b.js("[].map.call(document.querySelectorAll('#n button'),function(e){return e.textContent})")
    b.js("window.open=function(u){window.went=u;return {}}")
    b.tap("#z")
    b.tap("#lm")
    b.wait("document.querySelector('#n').textContent==='Making the PDF…'", 5)
    b.wait("/ready/.test(document.querySelector('#n').textContent)", 60)
    same("it says that the PDF is there", (text(b, "#n span"), buttons()), ("The PDF is ready: 1 page", ["Open", "Close"]))
    click_text(b, "#n button", "Open")
    at = b.js("window.went")
    ok("and where, without another app", at and at.startswith("pdf/") and not viewer, (at, viewer))
    ok("the message is gone then", not visible(b, "#n"))

    # something is wrong, and there is a PDF all the same
    def change(new):
        with open(s.path("boats/boats.tex"), "w") as f:
            f.write(new)
        s.wait(lambda: s.text() == new, 10, "for the new text")
    change(paper.replace("We waited.", "We waited \\nonsense{}, as in \\ref{ever}."))
    b.key("p", mods=2)
    b.wait("/found/.test(document.querySelector('#n').textContent)", 60)
    same("what is wrong, and where", (text(b, "#n span"), buttons()), ("The PDF is made, but LaTeX found 1 error. Unknown command \\nonsense (boats.tex, line 9)", ["Open", "Go to the error", "Close"]))
    click_text(b, "#n button", "Go to")
    b.wait("/^1\\/1/.test(document.querySelector('#n').textContent)", 10)
    same("there it is", s.ed.buf.file_line(), 8)
    change(paper.replace("We waited.", "We waited, as in \\ref{ever}."))
    b.key("p", mods=2)
    b.wait("/ready/.test(document.querySelector('#n').textContent)", 60)
    same("a reference to nothing", text(b, "#n span"), "The PDF is ready: 1 page. Not defined: reference ever")
    click_text(b, "#n button", "Close")
    ok("closed", not visible(b, "#n"))

    # asked again while the last one is still being made: the answer is for the later one
    one, two = s.do("save", pdf=True)["no"], s.do("save", pdf=True)["no"]
    s.wait(lambda: s.ed.page.ready["no"] >= two, 60)
    same("each time counts", (two - one, s.ed.page.asked), (1, None))

    # the page that shows it
    b.go(s.url + at)
    b.wait("document.images.length===1&&document.images[0].complete&&document.images[0].naturalWidth>0", 20)
    same("the page, its name and its number", (b.js("document.title"), text(b, "#n")), ("boats.pdf", "1 / 1"))
    ok("as wide as the screen, and no wider", b.js("document.images[0].getBoundingClientRect().width>innerWidth*.9&&document.documentElement.scrollWidth<=innerWidth"))
    get = lambda what: urllib.request.urlopen(s.url + what, timeout=30).read()
    ok("the file itself", get(b.js("document.querySelector('a').getAttribute('href')").join(("pdf/", ""))).startswith(b"%PDF"))
    for what in ("pdf/000000000000", at + "/2.svg", at + "/../x.pdf"):
        try:
            get(what)
            ok("nothing else is given out", False, what)
        except urllib.error.HTTPError as e:
            same("nothing else is given out", e.code, 404)
    b.js("window.old=1")
    change(paper.replace("We waited.", "We waited.\\newpage And waited."))
    no = s.do("save", pdf=True)["no"]
    s.wait(lambda: s.ed.page.ready["no"] >= no, 60)
    b.js("document.dispatchEvent(new Event('visibilitychange'))")
    b.wait("!window.old&&document.images.length===2", 20)
    ok("a newer one, when one comes back", True)
    b.js("document.images[1].scrollIntoView()")
    b.wait("document.querySelector('#n').textContent==='2 / 2'", 5)
    b.screen(915, 412, True)
    b.wait("innerWidth===915", 5)
    time.sleep(.3)
    same("turned, and still on that page", text(b, "#n"), "2 / 2")
    b.screen(412, 915, True)

    # no PDF at all
    change(paper.replace("{article}", "{nosuchclass}"))
    b.go(s.url)
    b.wait("document.querySelectorAll('#p>*').length>0")
    b.key("p", mods=2)
    b.wait("/no new PDF/.test(document.querySelector('#n').textContent)", 60)
    ok("nothing to open then", "nosuchclass" in text(b, "#n span") and "Open" not in buttons(), (text(b, "#n span"), buttons()))
    same("no errors on the page", b.errors, [])
    b.close(), s.close()


def part_marks():
    """Any stretch of the page for Talk: across headings, formulas and lists, and what is a picture by a long press."""
    doc = """\\chapter{The Boat}
The boat was old, with \\emph{very} few words on it.

\\begin{equation}
  d = v t
\\end{equation}

\\section{The Shore}
On the shore stood a man, who did not wave. % or did he
% the man is the uncle
He had a lantern.

\\begin{itemize}
\\item oil
\\item a wick
\\end{itemize}

The last words close the day.
"""
    s, b = start(files=dict(FILES, **{"lake/one.tex": doc}))
    b.wait("document.querySelectorAll('#p img').length===2&&[].every.call(document.querySelectorAll('#p img'),function(i){return i.complete&&i.naturalWidth>0})", 40)

    def marked(one, two):
        b.js("""(function(q,z){function at(t){var w=document.createTreeWalker(document.getElementById('p'),4),n,i;while(n=w.nextNode()){i=n.data.indexOf(t);if(i>=0)return[n,i]}throw Error('not on the page: '+t)}
          var r=document.createRange(),s=getSelection(),a=at(q),e=at(z);r.setStart(a[0],a[1]);r.setEnd(e[0],e[1]+z.length);s.removeAllRanges();s.addRange(r)})(%s,%s)""" % (json.dumps(one), json.dumps(two)))
        b.wait("document.body.classList.contains('marked')", 5)

    def about():
        b.tap("#pill")
        b.wait("document.body.classList.contains('talking')&&/this passage/.test(document.getElementById('r').textContent)", 5)

    def sent(answer, question="polish"):
        Parrot.says[:] = [answer]
        talk(b, question)
        b.wait("document.getElementById('r').textContent!=='…'&&!document.getElementById('no').disabled&&document.getElementById('kd').className===''", 10)
        return Parrot.asked[-1].split("<passage>\n")[1].split("\n</passage>")[0]

    def still():  # a changed picture takes a moment to be drawn
        was, since = None, time.time()
        while time.time() - since < .6:
            now = b.js("[].map.call(document.querySelectorAll('#p>*'),function(e){var i=e.querySelector('img');return e.textContent+(i?i.src+i.complete:'')}).join()+scrollY")
            was, since = now, since if now == was else time.time()
            time.sleep(.05)

    def closed():
        b.tap("#no")
        b.wait("!document.body.classList.contains('talking')", 5)
        same("no colour is left", (b.js("document.querySelectorAll('#p .about').length"), b.js("CSS.highlights.has('talk')")), (0, False))

    # from the middle of one paragraph to the middle of another, over a formula and a heading
    marked("few words", "On the shore")
    about()
    same("the page stays as it is, with the formula in colour", (b.js("document.querySelectorAll('#p .ed').length"), b.js("document.querySelectorAll('#p .about img').length"), visible(b, "#kw")), (0, 1, True))
    same("and the words too, no more of them", b.js("[...CSS.highlights.get('talk')].map(String)"), ["few words on it.", "The Shore", "On the shore"])
    want = "few words on it." + doc.split("few words on it.")[1].split(" stood a man")[0]
    same("just that is sent", sent("<old>few words</old><new>some words</new><old>On the shore</old><new>On the sand</new> Done."), want)
    ok("the rest is only told around it", "stood a man" in Parrot.asked[-1].split("Just after it:")[1] and "did he" not in Parrot.asked[-1] and "with very" not in want, Parrot.asked[-1])
    b.wait("document.getElementById('ok').disabled===false&&document.querySelectorAll('#p>.view').length===2", 10)
    same("the unmarked words stay in sight", b.js("[].map.call(document.querySelectorAll('#p>.view'),function(e){var c=e.cloneNode(true);[].forEach.call(c.querySelectorAll('del'),function(d){d.remove()});return c.textContent})"),
         ["The boat was old, with \\emph{very} some words on it.", "On the sand stood a man, who did not wave. % or did he\nHe had a lantern."])
    b.tap("#ok")
    doc = doc.replace("few words", "some words").replace("On the shore", "On the sand")
    s.wait(lambda: s.text() == doc, 5, "for the new words in their places")
    ok("kept, and the hidden line too", "% the man is the uncle" in s.text())
    b.wait("!document.body.classList.contains('talking')&&/sand/.test(document.getElementById('p').textContent)", 5)

    # a finger held on a list
    still()
    where = b.js("""(function(){var i=document.querySelectorAll('#p img'),e=i[i.length-1],r;e.scrollIntoView({block:'center'});r=e.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]})()""")
    b("Input.synthesizeTapGesture", x=where[0], y=where[1], duration=900, gestureSourceType="touch")
    b.wait("document.body.classList.contains('marked')", 5)
    ok("the browser's own menu stays away", not b.js("[].pop.call([...document.querySelectorAll('#p img')]).dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))"))
    about()
    same("the list is in colour, and nothing else", (b.js("document.querySelectorAll('#p .about').length"), b.js("CSS.highlights.has('talk')")), (1, False))
    same("all of the list is sent", sent("<text>\\begin{itemize}\n\\item oil\n\\end{itemize}</text> Shorter."), "\\begin{itemize}\n\\item oil\n\\item a wick\n\\end{itemize}")
    drawn = b.js("[].pop.call([...document.querySelectorAll('#p img')]).src")
    b.tap("#ok")
    doc = doc.replace("\\item a wick\n", "")
    s.wait(lambda: s.text() == doc, 5, "for the shorter list")
    b.wait("!document.body.classList.contains('talking')&&[].pop.call([...document.querySelectorAll('#p img')]).src!==%s" % json.dumps(drawn), 15)
    still()

    # a mouse held on a formula
    b.js("getSelection().removeAllRanges()")
    time.sleep(.6)
    way = b.js("""(function(){var i=document.querySelector('#p img'),r;i.scrollIntoView({block:'center'});r=i.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]})()""")
    b("Input.dispatchMouseEvent", type="mousePressed", x=way[0], y=way[1], button="left", buttons=1, clickCount=1)
    time.sleep(.7)
    b("Input.dispatchMouseEvent", type="mouseReleased", x=way[0], y=way[1], button="left", clickCount=1)
    time.sleep(.6)
    same("stays marked, and is not opened for writing", (b.js("document.body.classList.contains('marked')"), b.js("document.querySelectorAll('#p .ed').length")), (True, 0))
    about()
    same("the formula alone is sent", sent("It is a speed."), "\\begin{equation}\n  d = v t\n\\end{equation}")
    closed()

    # into a heading, over a hidden line, to the end; more after the last word
    marked("Shore", "close the day")
    about()
    got = sent("<old>close the day</old><new>close the day\n\nNight comes</new> Done.")
    same("a heading as a whole, a hidden line as a note", (got.split("\n")[0], "uncle" in got, "% (hidden note 1)" in got, got[-13:]), ("\\section{The Shore}", False, True, "close the day"))
    b.wait("document.getElementById('ok').disabled===false", 10)
    b.tap("#ok")
    doc = doc.replace("close the day", "close the day\n\nNight comes")
    s.wait(lambda: s.text() == doc, 5, "for more at the end")
    b.wait("!document.body.classList.contains('talking')", 5)
    b.js("getSelection().removeAllRanges()")
    time.sleep(.6)

    # while one writes: marking elsewhere ends the writing
    b.tap("#p>p")
    b.wait("!!document.querySelector('#p .ed')", 5)
    marked("The Shore", "On the sand")
    b.wait("!document.querySelector('#p .ed')", 5)
    about()
    closed()
    same("the text is as it was", s.text(), doc)

    # from there to the whole chapter; and the text that changed meanwhile is not taken for the marked one
    marked("The Shore", "On the sand")
    about()
    b.tap("#kw")
    b.wait("/whole chapter/.test(document.getElementById('r').textContent)", 5)
    closed()
    ok("other lines by now", not s.do("stretch", n="x", pieces=[[0, "\\chapter{The Boat}"], [1, "The boat was new."]], before="", after="")["ok"])
    ok("nor nothing at all", not s.do("stretch", n="x", pieces=[[0, "\\chapter{The Boat}"]], before="\\chapter{The", after=" Boat}")["ok"])
    same("no errors on the page", b.errors, [])
    b.close(), s.close()


def part_keys():
    s, b = start(w=1280, h=800, touch=False)
    head = "document.querySelector('#p h1').textContent"
    b.key("ArrowDown", 40, 1)
    b.wait(head + "==='The Lantern'", 5)
    b.wait("document.querySelectorAll('#end button').length===2", 5)
    b.key("ArrowUp", 38, 1)
    b.wait(head + "==='The Boat'", 5)
    for key, code in (("o", 79), ("\\", 220)):
        b.key(key, code, 2)
        b.wait("document.body.classList.contains('panel')&&document.querySelectorAll('.it').length>4", 5)
        if key == "o":
            same("^O: one can type at once what to look for", b.js("document.activeElement.id"), "sq")
        b.key("Escape")
        b.wait("!document.body.classList.contains('panel')", 5)
    # hold a name, or the other button of a mouse
    b.key("\\", 220, 2)
    b.wait("document.querySelectorAll('.it').length>4", 5)
    b.js("document.querySelectorAll('.it .nm')[1].dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))")
    same("holding a name shows what can be done", b.js("[].map.call(document.querySelectorAll('#box button'),function(e){return e.textContent}).join()"), "Rename,Delete,Cancel")
    b.key("Escape")
    ok("Escape closes that first", b.js("document.getElementById('box').hidden&&document.body.classList.contains('panel')"))
    b.key("Escape")
    b.key("f", 70, 2)
    same("^F", b.js("document.activeElement.id"), "fi")
    b.key("Escape")
    size = lambda: b.js("[parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--s')),document.querySelector('#p p').getBoundingClientRect().width]")
    was = size()
    b.key("+", 187, 2)
    ok("^+ makes the text larger", size()[0] == was[0] + 1, (was, size()))
    b.key("-", 189, 2)
    b.key("ArrowLeft", 37, 1)
    ok("Alt+Left makes it narrower", size()[0] == was[0] and size()[1] < was[1], (was, size()))
    b.key("ArrowRight", 39, 1)
    b.tap("#p p")
    b.wait("!!document.activeElement.closest('.ed')", 5)
    to_end(b)
    b.type(" More")
    b.key("a", 65, 2)
    b.key("b", 66, 2)
    ok("^B while writing", value(b)[0].startswith("\\textbf{") or "\\textbf{" in value(b)[0], value(b))
    s.wait(lambda: "\\textbf{" in s.text().split("\n")[1], 5, "for the terminal")
    b.key("Escape")
    b.key("b", 66, 2)  # at once: the closed piece is still there for a moment, and must not swallow or change anything
    b.key("z", 90, 2)
    s.wait(lambda: s.text() == ONE, 5, "for undo")
    b.key("y", 89, 2)
    s.wait(lambda: s.text() != ONE, 5, "for redo")
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def part_looks():
    s, b = start(dark=True)
    b.wait("document.querySelectorAll('#p img').length>1", 40)
    off = b.js("""(function(){var i=document.querySelector('#p p img'),m=document.createElement('span');m.style.cssText='display:inline-block;width:0;height:0';i.parentNode.insertBefore(m,i);
      var y=m.getBoundingClientRect().bottom,r=i.getBoundingClientRect(),s=getComputedStyle(i);m.remove();return(r.bottom+parseFloat(s.marginBottom)-y)/parseFloat(s.fontSize)})()""")
    ok("a formula stands on the line of the text", abs(off) < .05, f"{off:.3f} em below it")
    bg = "getComputedStyle(document.documentElement).backgroundColor"
    same("as the PDF, also on a dark device", b.js(bg), "rgb(255, 255, 255)")
    b.tap("#z")
    for name, want, flip in (("white", "rgb(255, 255, 255)", False), ("paper", "rgb(251, 246, 234)", False), ("night", "rgb(26, 25, 23)", True), ("auto", "rgb(26, 25, 23)", True)):
        b.tap(f"#lc [data-v={name}]")
        same(name, (b.js(bg), "invert" in b.js("getComputedStyle(document.querySelector('#p img')).filter")), (want, flip))
    b.screen(412, 915, True, False)
    b.wait(bg + "==='rgb(255, 255, 255)'", 5)
    b.tap("#lc [data-v=night]")
    b.tap("#lt1")
    ok("plain letters", "system-ui" in b.js("getComputedStyle(document.querySelector('#p p')).fontFamily"))
    b.go(s.url)
    b.wait("document.querySelectorAll('#p p').length>0&&document.body.classList.contains('sans')&&" + bg + "==='rgb(26, 25, 23)'", 10)
    # Talk is turned off, and back on
    ok("Talk is there", visible(b, "#t"))
    b.tap("#z")
    b.js("(function(){var e=document.getElementById('lo1');e.value='off';e.dispatchEvent(new Event('change'))})()")
    b.wait("document.body.classList.contains('alone')", 5)
    ok("turned off, nothing of it is left", not visible(b, "#t") and not visible(b, "#la") and not visible(b, "#lz") and visible(b, "#lo1"))
    b.js("(function(){var e=document.getElementById('lo1');e.value='on';e.dispatchEvent(new Event('change'))})()")
    b.wait("!document.body.classList.contains('alone')", 5)
    ok("and back", visible(b, "#la"))
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


SEEN = """(function(top){var out=[],w=innerWidth,h=innerHeight;[].forEach.call(document.querySelectorAll(top+' button,'+top+' select,'+top+' input,'+top+' textarea'),function(e){
  var r=e.getBoundingClientRect(),s=getComputedStyle(e),n=(e.id||e.getAttribute('data-k')||e.getAttribute('data-v')||e.textContent);if(!r.width||s.visibility==='hidden'||e.closest('#kit')||e.closest('#list'))return;
  if(r.left<-1||r.right>w+1)out.push(n+' is off the side');if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+1)out.push(n+' is cut off');
  var c=e.closest('#l,#k>div'),k=c?c.getBoundingClientRect():{top:0,bottom:h}; // what is scrolled away in a sheet is not covered
  if(r.top>=k.top&&r.bottom<=k.bottom&&r.bottom<=h){var t=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);if(t!==e&&!e.contains(t)&&!(t&&t.contains(e)&&e.disabled))out.push(n+' is covered by '+(t&&(t.id||t.className||t.tagName)))}});
  var l=[].filter.call(document.querySelectorAll(top+' button,'+top+' select,'+top+' textarea,'+top+' #r'),function(e){return e.getBoundingClientRect().width>0&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('#list')&&!e.closest('#foot')&&!e.closest('#box')});
  l.forEach(function(a,i){l.slice(i+1).forEach(function(b){var p=a.getBoundingClientRect(),q=b.getBoundingClientRect();if(Math.min(p.right,q.right)-Math.max(p.left,q.left)>1&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>1)out.push((a.id||a.textContent)+' lies on '+(b.id||b.textContent))})});
  if(document.documentElement.scrollWidth>w+1)out.push('the page is wider than the screen');return out})(%s)"""


def part_sizes():
    """Nothing is cut off, covered or off the screen, on screens of every kind."""
    s, b = start()
    for w, h in ((320, 640), (360, 740), (412, 915), (740, 360), (842, 878), (1280, 800)):
        b.screen(w, h, w < 1000)
        time.sleep(.25)
        same(f"the bar at {w}", b.js(SEEN % "'#s'"), [])
        b.tap("#bs")
        b.wait("document.querySelectorAll('.it').length>4")
        time.sleep(.35)
        same(f"the panel at {w}", b.js(SEEN % "'#side'"), [])
        b.tap("#nc")
        same(f"a question in it at {w}", b.js(SEEN % "'#box'"), [])
        b.key("Escape")
        b.tap("#sx")
        time.sleep(.35)
        b.tap("#z")
        time.sleep(.1)
        same(f"the settings at {w}", b.js(SEEN % "'#l'"), [])
        b.js("document.getElementById('l').scrollTop=1e4")
        same(f"the settings at {w}, further down", b.js(SEEN % "'#l'"), [])
        b.tap("#z")
        b.tap("#bf")
        same(f"finding at {w}", b.js(SEEN % "'#fb'"), [])
        b.tap("#fx")
        b.tap("#p p")
        b.wait("document.querySelector('#p .ed textarea')")
        same(f"writing at {w}", b.js(SEEN % "'#s'"), [])
        s0 = b.js("[document.querySelector('#p .ed').getBoundingClientRect().top>=56,document.getElementById('kit').getBoundingClientRect().bottom===innerHeight]")
        same(f"the piece is below the bar, the tools at the foot, at {w}", s0, [True, True])
        tool(b, "n")
        same(f"what can be added at {w}", b.js(SEEN % "'#n'"), [])
        done(b)
        time.sleep(.2)
        b.js("window.scrollTo(0,0)")
        b.tap("#t")
        b.wait("document.body.classList.contains('talking')", 5)
        same(f"talking at {w}", b.js(SEEN % "'#k'"), [])
        b.tap("#no")
        b.wait("!document.body.classList.contains('talking')", 5)
        time.sleep(.2)
        mark(b, "old and slow")
        b.wait("document.body.classList.contains('marked')", 5)
        b.tap("#pill")
        b.wait("document.body.classList.contains('talking')", 5)
        same(f"talking about a passage at {w}", (visible(b, "#kw"), b.js(SEEN % "'#k'")), (True, []))
        b.js("document.getElementById('r').textContent=new Array(60).join('A long answer. ')")
        same(f"and after a long answer, at {w}", (visible(b, "#kw"), b.js(SEEN % "'#k'")), (True, []))
        b.tap("#no")
        b.wait("!document.body.classList.contains('talking')&&!document.querySelector('#p .ed')", 5)
        b.js("getSelection().removeAllRanges()")
        time.sleep(.6)
    # a formula without a space in it, before it is drawn
    b.screen(412, 915, True)
    b.js("(function(){var e=document.createElement('figure');e.innerHTML='<pre>'+new Array(180).join('x')+'</pre>';document.getElementById('p').appendChild(e)})()")
    same("a long word does not make the page wider", b.js("[document.documentElement.scrollWidth,innerWidth]"), [412, 412])
    # a browser that asks for the desktop site: it lays out 980 pixels and shrinks them to fit
    b("Page.addScriptToEvaluateOnNewDocument", source="new MutationObserver(function(){var m=document.querySelector('meta[name=viewport]');if(m&&!/980/.test(m.content))m.content='width=980'}).observe(document,{childList:true,subtree:true})")
    b.screen(412, 915, True)
    b.go("about:blank")
    b.go(s.url)
    b.wait("document.querySelectorAll('#p>p').length>1&&visualViewport.scale<.5&&document.getElementById('s').getBoundingClientRect().height>120", 10)
    same("shrunk, the bar is as high as ever", b.js("Math.round(document.getElementById('s').getBoundingClientRect().height*visualViewport.scale)"), 56)
    same("shrunk, the bar", b.js(SEEN % "'#s'"), [])
    b.js("document.getElementById('z').click()")
    same("shrunk, the settings", b.js(SEEN % "'#l'"), [])
    b.js("document.getElementById('z').click()")
    b.js("document.getElementById('t').click()")
    b.wait("document.body.classList.contains('talking')", 5)
    same("shrunk, talking", b.js(SEEN % "'#k'"), [])
    b.js("document.getElementById('no').click()")
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def part_bar():
    s, b = start("lake/two.tex", files=dict(FILES, **{"lake/two.tex": "\\chapter{The Lantern}\n\n" + "\n\n".join(f"Evening {i}. The lantern was lit again, and the lake lay still under it for a while." for i in range(60)) + "\n"}))
    top = "document.getElementById('s').getBoundingClientRect().bottom"
    same("the name of the file, and nothing to save", (text(b, "#wf"), visible(b, "#sv"), visible(b, "#wo")), ("two.tex", False, False))
    b.js("scrollTo(0,900)")
    b.wait(top + "<=1", 5)
    b.js("scrollTo(0,700)")
    b.wait(top + "===56", 5)
    ok("the bar goes away while one reads on, and comes back", True)
    # the pen: writing starts where one reads
    b.tap("#pen")
    b.wait("!!document.querySelector('#p .ed textarea')&&document.activeElement===document.querySelector('#p .ed textarea')", 5)
    y = b.js("(function(){var r=document.querySelector('#p .ed').getBoundingClientRect();return[r.top,r.bottom]})()")
    ok("the pen opens the piece that is being read", y[0] < 915 * .3 + 40 and y[1] > 915 * .3 - 40, y)
    same("and says so", b.js("document.getElementById('pen').getAttribute('aria-pressed')"), "true")
    b.type("Now: ")
    b.wait("!document.getElementById('sv').hidden", 5)
    same("there is something to save", text(b, "#wf"), "\u2022 two.tex")
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    b.tap("#t")
    b.wait("!document.body.classList.contains('talking')&&!document.getElementById('pen').disabled", 5)
    b.tap("#pen")
    b.wait("!!document.querySelector('#p .ed textarea')", 5)
    b.tap("#pen")
    ok("the pen ends it", not visible(b, "#kit") and b.js("document.getElementById('pen').getAttribute('aria-pressed')") == "false")
    s.wait(lambda: "Now: " in s.text(), 5, "for the terminal")
    b.tap("#sv")
    s.wait(lambda: "Now: " in s.read("lake/two.tex"), 5, "for the file")
    b.wait("document.getElementById('sv').hidden", 5)
    # beside the settings a tap only closes them
    b.js("scrollTo(0,0)")
    b.wait(top + "===56", 5)
    b.tap("#z")
    b.wait("document.body.classList.contains('sizing')")
    b.click(200, 120)
    ok("a tap beside the settings closes them, and nothing more", b.js("!document.body.classList.contains('sizing')&&!document.querySelector('#p .ed')"))
    time.sleep(.3)
    b.tap("#z")
    b.tap("#bf")
    ok("one sheet gives way to another", not b.js("document.body.classList.contains('sizing')") and visible(b, "#fb"))
    b.key("Escape")
    # wider, there is room for the words
    b.screen(820, 1180, True)
    b.wait("document.getElementById('wo').getBoundingClientRect().width>0", 5)
    ok("the words are counted where there is room", " words" in text(b, "#wo"), text(b, "#wo"))
    e, p = b.js("[document.getElementById('end'),document.getElementById('p')].map(function(e){return e.getBoundingClientRect().width})")
    ok("the parts before and after are as wide as the text", abs(e - p) < 2, (e, p))
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


EARS = """window.webkitSpeechRecognition=function(){};webkitSpeechRecognition.prototype={start:function(){},stop:function(){},abort:function(){}};
Object.defineProperty(navigator,'languages',{get:function(){return['en-GB','pl-PL']}})"""
TWO = "<old>old and slow</old><new>old, and slow</new>\n<old>did not wave.</old><new>did not wave.\n\nIt was cold.</new> Two small changes, and the evening is a little colder than it was."


def part_card():
    """The Talk card in each of its states, on screens of every kind, also with the keyboard up."""
    s, b = start()
    b("Page.addScriptToEvaluateOnNewDocument", source=EARS)
    for w, h in ((320, 640), (344, 480), (412, 915), (740, 360), (740, 200), (820, 1180), (1280, 800)):
        b.screen(w, h, w < 1000)
        b.go("about:blank")
        b.go(s.url)
        b.wait("document.querySelectorAll('#p>p').length>1&&document.querySelectorAll('#end button').length>0", 20)
        at = f"at {w} by {h}"
        b.tap("#t")
        b.wait("document.body.classList.contains('talking')")
        same("empty " + at, b.js(SEEN % "'#k'"), [])
        if h > 300:
            y = b.js("document.querySelector('#k>div').getBoundingClientRect().top")
            ok("the text is still to be seen " + at, y > 56 + (40 if w > h else 100), y)
        mark(b, "The boat was old and slow, and nobody on it said anything")
        b.wait("!document.getElementById('km').hidden", 5)
        same("about some words " + at, b.js(SEEN % "'#k'"), [])
        Parrot.hold, Parrot.says[:] = True, [TWO]
        talk(b, "make it colder")
        b.wait("document.getElementById('go').getAttribute('aria-label')==='Stop'", 5)
        same("waiting " + at, (b.js(SEEN % "'#k'"), text(b, "#r"), visible(b, "#ok")), ([], "\u2026", False))
        Parrot.hold = False
        b.wait("!document.getElementById('ok').disabled", 10)
        b.js("document.querySelector('#k>div').scrollTop=0")
        same("an answer to decide on " + at, (b.js(SEEN % "'#k'"), text(b, "#kc"), text(b, "#no span")), ([], "1 of 2", "Go back"))
        r = b.js("(function(){var a=document.getElementById('no').getBoundingClientRect(),b=document.getElementById('ok').getBoundingClientRect(),c=document.getElementById('f').getBoundingClientRect();return[Math.abs(a.top-b.top)<1,a.right<=b.left,c.top>=b.bottom||c.left>=b.right]})()")
        same("the two choices side by side, and apart from the question " + at, r, [True, True, True])
        if h > 300:
            r = b.js("(function(){var e=document.querySelector('#p>.view').getBoundingClientRect();return[e.top>=56,e.top<document.querySelector('#k>div').getBoundingClientRect().top]})()")
            same("the change can be seen " + at, r, [True, True])
        b.js("document.querySelector('#k>div').scrollTop=9999")
        b.tap("#m")
        b.wait("document.querySelector('#m span').textContent==='Listening'", 5)
        same("by voice " + at, b.js(SEEN % "'#k'"), [])
        ok("with the language and the microphone " + at, visible(b, "#y") and visible(b, "#u"))
        b.tap("#u")
        same("the microphone off " + at, text(b, "#m span"), "Mic off")
        b.tap("#u")
        b.tap("#m")
        b.js("document.querySelector('#k>div').scrollTop=0")
        b.tap("#no")
        b.wait("!document.body.classList.contains('talking')", 5)
    same("the text is as it was", s.text(), ONE)
    # beside the panel
    b.tap("#bs")
    time.sleep(.35)
    b.tap("#pin")
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    same("beside the panel", (b.js(SEEN % "'#k'"), b.js("document.querySelector('#k>div').getBoundingClientRect().left>=330")), ([], True))
    b.tap("#t")
    b.wait("!document.body.classList.contains('talking')", 5)
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()

    def nobody(t):
        before(t)
        t.programs, t.models = (lambda: []), (lambda old=False: [])
    s, b = start(prepare=nobody)
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    same("with neither program installed, it says what is missing", (visible(b, "#f"), text(b, "#r"), b.js(SEEN % "'#k'")), (False, "To talk about this text, install Claude Code or Codex on this computer.", []))
    b.tap("#no")
    b.wait("!document.body.classList.contains('talking')", 5)
    same("no mistakes in the page, alone", b.errors, [])
    b.close(), s.close()


def talk(b, words):
    b.tap("#q")
    b.type(words)
    b.key("Enter")


def part_talk():
    s, b = start()
    # the whole text
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    ok("without a mark it is about the whole chapter", "whole chapter" in text(b, "#r") and not visible(b, "#kw"), text(b, "#r"))
    p = b.at("#pen")
    b.click(p["x"], p["y"])
    ok("the pen waits meanwhile", b.js("document.getElementById('pen').disabled&&!document.querySelector('#p .ed')"))
    Parrot.says[:] = ["<old>old and slow</old><new>old, and slow</new>\n<old>did not wave.</old><new>did not wave.\n\nIt was cold.</new> Two small changes."]
    talk(b, "make it colder")
    b.wait("document.getElementById('ok').disabled===false", 10)
    asked = Parrot.asked[-1]
    ok("the hidden notes stay here", "sinks" not in asked and "only the author" not in asked and "% (hidden note 1)" in asked, asked)
    ok("the question is told that this is a part", "whole text of one.tex, one of the document's files" in asked, asked)
    same("the answer in words", text(b, "#r"), "Two small changes.")
    same("the changes are shown where they are", b.js("[].map.call(document.querySelectorAll('#p>.view'),function(e){return e.querySelectorAll('ins').length>0})"), [True, True])
    ok("the rest of the page stays as it is", b.js("!!document.querySelector('#p>h1')&&!!document.querySelector('#p>figure')"))
    same("nothing has reached the text yet", s.text(), ONE)
    # words marked while talking
    mark(b, "It was cold.")
    b.wait("!document.getElementById('km').hidden", 5)
    Parrot.says[:] = ["<old>It was cold.</old><new>It was very cold.</new> Colder."]
    talk(b, "stronger")
    b.wait("document.getElementById('r').textContent==='Colder.'", 10)
    ok("what is said next is about them", "<words>\nIt was cold.\n</words>" in Parrot.asked[-1], Parrot.asked[-1])
    ok("and the text is not sent twice", "<passage>" not in Parrot.asked[-1], Parrot.asked[-1])
    ok("they are asked about once", b.js("document.getElementById('km').hidden"))
    b.tap("#ok")
    want = ONE.replace("old and slow", "old, and slow").replace("did not wave.\n", "did not wave.\n\nIt was very cold.\n")
    s.wait(lambda: s.text() == want, 5, s.text())
    b.wait("document.querySelectorAll('#p>.view').length===0&&document.getElementById('p').textContent.indexOf('very cold')>0", 5)
    click_text(b, "#n button", "Undo")
    s.wait(lambda: s.text() == ONE, 5, "for undo")
    # an answer that is not clear
    time.sleep(.3)
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    Parrot.says[:] = ["<old>the</old><new>a</new> Done."]
    talk(b, "change it")
    b.wait("/did not say clearly/.test(document.getElementById('r').textContent)", 10)
    ok("an unclear answer changes nothing", b.js("document.getElementById('ok').disabled&&!document.querySelector('#p>.view')"))
    # back, and after all
    Parrot.says[:] = ["<old>old and slow</old><new>new and fast</new> Done."]
    talk(b, "the other way round")
    b.wait("document.getElementById('ok').disabled===false", 10)
    ok("after that the text is sent again", "<passage>" in Parrot.asked[-1])
    b.tap("#no")
    same("going back leaves the text", s.text(), ONE)
    click_text(b, "#n button", "Take the new one after all")
    s.wait(lambda: "new and fast" in s.text(), 5, "for the new one")
    click_text(b, "#n button", "Undo")
    s.wait(lambda: s.text() == ONE, 5, "for undo")
    # a marked passage, as before
    time.sleep(.3)
    mark(b, "old and slow")
    b.wait("document.body.classList.contains('marked')", 5)
    b.tap("#pill")
    b.wait("document.body.classList.contains('talking')")
    ok("it is about the passage", "this passage" in text(b, "#r") and not visible(b, "#pill"), text(b, "#r"))
    Parrot.says[:] = ["<text>rotten and slower</text> Worse."]
    talk(b, "worse")
    b.wait("document.getElementById('ok').disabled===false", 10)
    ok("only the passage is sent", "<passage>\nold and slow\n</passage>" in Parrot.asked[-1] and "Just before the passage" in Parrot.asked[-1], Parrot.asked[-1])
    b.tap("#ok")
    s.wait(lambda: s.text() == ONE.replace("old and slow", "rotten and slower"), 5, s.text())
    # going elsewhere while talking
    time.sleep(.3)
    b.js("getSelection().removeAllRanges()")
    time.sleep(.6)
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    s.screen.press("c-g")  # the terminal does something of its own
    s.screen.press("esc")
    ok("talking goes on", b.js("document.body.classList.contains('talking')"))
    # not waiting for the answer
    now = s.text()
    Parrot.hold, Parrot.says[:] = True, ["<old>rotten</old><new>fine</new> Better."]
    talk(b, "better")
    b.wait("document.getElementById('go').getAttribute('aria-label')==='Stop'", 5)
    b.tap("#go")
    same("an answer can be stopped", (text(b, "#r"), b.js("document.getElementById('go').className"), visible(b, "#ok")), ("Stopped.", "idle", False))
    time.sleep(.2)
    Parrot.hold, Parrot.says[:] = False, ["<old>rotten</old><new>fine</new> Fine now."]
    talk(b, "fine, please")
    b.wait("document.getElementById('r').textContent==='Fine now.'", 10)
    ok("and the next one comes", visible(b, "#ok"))
    # the settings over it, and Android's Back: first the settings go, then the talk
    b.tap("#z")
    b.wait("document.body.classList.contains('sizing')")
    ok("no new conversation in the middle of one", b.js("document.getElementById('lz').disabled&&document.getElementById('lk').disabled"))
    b.js("history.back()")
    b.wait("!document.body.classList.contains('sizing')", 5)
    ok("the talk is still there", b.js("document.body.classList.contains('talking')"))
    time.sleep(.3)
    b.tap("#bf")
    b.type("lake")
    ok("one can look for words while talking", text(b, "#fn").startswith("1 of "), text(b, "#fn"))
    b.key("Escape")
    ok("Escape closes only that", b.js("document.getElementById('fb').hidden&&document.body.classList.contains('talking')"))
    time.sleep(.3)
    b.js("history.back()")
    b.wait("!document.body.classList.contains('talking')", 5)
    ok("Back leaves the text as it was, and the page open", s.text() == now and b.js("location.href") == s.url and "Your text is as it was" in text(b, "#n"), text(b, "#n"))
    # while writing: the piece that is open
    b.tap("#p>p")
    b.wait("!!document.querySelector('#p .ed textarea')")
    tool(b, "a")
    b.wait("document.body.classList.contains('talking')")
    ok("from the tools it is about the open piece, and the tools are away", b.js("!!document.querySelector('#p .ed.talk')") and not visible(b, "#kit"))
    b.tap("#bs")
    b.wait("document.body.classList.contains('panel')", 5)
    ok("the panel over it does not end it", b.js("!!document.querySelector('#p .ed.talk')"))
    time.sleep(.35)
    b.tap("#sx")
    time.sleep(.35)
    b.tap("#no")
    b.wait("!document.querySelector('#p .ed')", 5)
    same("nothing was changed", s.text(), now)
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


EAR = """window.webkitSpeechRecognition=window.SpeechRecognition=function(){window.ear=this;this.start=function(){};this.stop=this.abort=function(){}};
window.hears=function(s){var e=window.ear;e.onresult({results:[[{transcript:s}]]});e.onend()}"""


def part_whole():
    """From a passage to the whole chapter, and changes all over it at once."""
    s, b = start()

    def passage(words="old and slow"):
        b.js("getSelection().removeAllRanges()")
        time.sleep(.6)
        mark(b, words)
        b.wait("document.body.classList.contains('marked')", 5)
        b.tap("#pill")
        b.wait("document.body.classList.contains('talking')&&/this passage/.test(document.getElementById('r').textContent)", 5)

    def whole():
        b.wait("/whole chapter/.test(document.getElementById('r').textContent)&&!document.querySelector('#p .ed')", 5)
    passage()
    same("the way to the whole chapter is there", (visible(b, "#kw"), text(b, "#kw")), (True, "Whole chapter"))
    Parrot.says[:] = ["Press Whole chapter for that."]
    talk(b, "go over all of it")
    b.wait("document.getElementById('r').textContent==='Press Whole chapter for that.'&&document.getElementById('kw').hidden===false", 10)
    ok("with a passage the rest is not sent, and the agent knows the way to it", "lantern" not in Parrot.asked[-1].split("Just after it")[0] and 'press "Whole chapter"' in Parrot.asked[-1], Parrot.asked[-1])
    made = Parrot.made
    b.tap("#q")
    b.type("now do it")
    b.tap("#kw")
    whole()
    same("what was typed stays in the box, and nothing is sent or changed by itself", (b.js("document.getElementById('q').value"), len(Parrot.asked) and "now do it" in Parrot.asked[-1], visible(b, "#kw"), s.text()), ("now do it", False, False, ONE))
    Parrot.says[:] = ["".join(f"<old>{x}</old><new>{y}</new>" for x, y in (("The Boat", "The Old Boat"), ("old and slow", "slow"), ("They had rowed", "They rowed"), ("The Shore", "A Shore"), ("did not wave", "waved"))) + " Five changes."]
    b.key("Enter")
    b.wait("document.getElementById('ok').disabled===false", 10)
    asked = Parrot.asked[-1]
    ok("the same conversation goes on, and is told about all of it", Parrot.made == made and "You can change all of it" in asked and "They come back" not in asked and "lantern" in asked, (Parrot.made, made, asked))
    ok("the hidden notes stay here", "sinks" not in asked and "only the author" not in asked, asked)
    seen = b.js("[].map.call(document.querySelectorAll('#p>.view'),function(e){e=e.cloneNode(true);[].forEach.call(e.querySelectorAll('del'),function(x){x.remove()});return e.textContent})")  # lines next to each other are one place
    same("changes from the title to the last line", (len(seen), [x in " ".join(seen) for x in ("The Old Boat", "They rowed", "A Shore", "waved.")]), (3, [True] * 4))
    Parrot.says[:] = ["<old>waved</old><new>waved back</new> One more."]
    talk(b, "more")
    b.wait("document.getElementById('r').textContent==='One more.'", 10)
    ok("it is introduced once", "You can change all of it" not in Parrot.asked[-1] and "<passage>" not in Parrot.asked[-1], Parrot.asked[-1])
    b.tap("#ok")
    want = ONE
    for x, y in (("The Boat", "The Old Boat"), ("old and slow", "slow"), ("They had rowed", "They rowed"), ("The Shore", "A Shore"), ("did not wave", "waved back")):
        want = want.replace(x, y)
    s.wait(lambda: s.text() == want, 5, s.text())
    b.wait("document.querySelectorAll('#p>.view').length===0", 5)
    click_text(b, "#n button", "Undo")
    s.wait(lambda: s.text() == ONE, 5, "one undo for all of it")
    # a change that waits for an answer is not lost by it
    time.sleep(.3)
    passage()
    Parrot.says[:] = ["<text>new and fast</text> Done."]
    talk(b, "the other way round")
    b.wait("document.getElementById('ok').disabled===false", 10)
    ok("with a change to decide on, that comes first", not visible(b, "#kw") and visible(b, "#ok"))
    b.tap("#no")
    b.wait("!document.querySelector('#p .ed')", 5)
    # from all of the LaTeX
    b.tap("#z")
    b.tap("#lk")
    b.wait("document.querySelector('#p .ed.s textarea')")
    b.js("(function(){var t=document.querySelector('#p .ed.s textarea'),i=t.value.indexOf('lantern');t.focus();t.setSelectionRange(i,i+7)})()")
    tool(b, "a")
    b.wait("document.body.classList.contains('talking')&&!document.getElementById('kw').hidden", 5)
    b.tap("#kw")
    whole()
    b.wait("!!document.querySelector('#p>h1')&&!!document.querySelector('#p>figure')", 5)
    Parrot.says[:] = ["<old>morning</old><new>dawn</new> Dawn."]
    talk(b, "dawn")
    b.wait("document.getElementById('ok').disabled===false", 10)
    b.js("history.back()")
    b.wait("!document.body.classList.contains('talking')", 5)
    ok("Back leaves the text as it was, and the page open", s.text() == ONE and b.js("location.href") == s.url)
    # a mark over several paragraphs, and then all of it
    asked = len(Parrot.asked)
    b.js("""(function(){var l=document.querySelectorAll('#p>p'),r=document.createRange(),s=getSelection();r.setStart(l[0].firstChild,0);r.setEnd(l[l.length-1].firstChild,3);s.removeAllRanges();s.addRange(r)})()""")
    b.wait("document.body.classList.contains('marked')", 5)
    b.tap("#pill")
    b.wait("/this passage/.test(document.getElementById('r').textContent)", 5)
    b.tap("#kw")
    b.wait("document.body.classList.contains('talking')", 5)
    whole()
    same("and nothing is sent before a question", len(Parrot.asked), asked)
    b.tap("#no")
    b.wait("!document.body.classList.contains('talking')", 5)
    # it cannot be had: the sheet goes, and the page can be written on
    passage()
    review = s.ed.page.review
    s.ed.page.review = lambda *a: "There is no visible text here to talk about"
    b.tap("#kw")
    b.wait("!document.body.classList.contains('talking')&&/no visible text/.test(document.getElementById('n').textContent)", 5)
    s.ed.page.review = review
    b.tap("#p>p")
    b.wait("!!document.querySelector('#p .ed textarea')&&!document.querySelector('#p .ed.talk')", 5)
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()

    # aloud, and a paper that has no chapters
    s, b = start("boats/boats.tex")
    b("Page.addScriptToEvaluateOnNewDocument", source=EAR)
    b.go(s.url + "?")
    b.wait("document.readyState==='complete'&&!!window.hears&&document.querySelectorAll('#p>*').length>1")
    mark(b, "Slow boats")
    b.wait("document.body.classList.contains('marked')", 5)
    b.tap("#pill")
    b.wait("document.body.classList.contains('talking')", 5)
    same("a paper is a text", text(b, "#kw"), "Whole text")
    b.tap("#m")
    asked = len(Parrot.asked)
    b.js("hears('The whole text.')")
    b.wait("/whole text/.test(document.getElementById('r').textContent)", 5)
    same("said aloud it does the same, and the microphone stays on", (len(Parrot.asked), text(b, "#m")), (asked, "Listening"))
    b.js("hears('the whole text')")
    s.wait(lambda: len(Parrot.asked) == asked + 1, 5, "for the question")
    ok("after that these are words like any others", Parrot.asked[-1].endswith("the whole text"), Parrot.asked[-1])
    same("no mistakes in the page, aloud", b.errors, [])
    b.close(), s.close()


MOUTH = """window.said=[];window.SpeechSynthesisUtterance=function(t){this.text=t};
Object.defineProperty(window,'speechSynthesis',{value:{getVoices:function(){return[{name:'Robot',voiceURI:'robot',lang:'en-GB'}]},cancel:function(){},speak:function(u){said.push(u.text);window.pace=u.rate;setTimeout(function(){u.onend()},20)}}});
Object.defineProperty(navigator,'languages',{get:function(){return['en-GB','pl-PL']}});
window.Audio=function(){return window.tape=document.createElement('audio')};"""


def part_voice():
    """ElevenLabs reads the answers, or the browser if that fails."""
    el = Eleven()

    def prepare(t):
        before(t)
        t.ELEVEN = el.url
    s, b = start(prepare=prepare)
    b("Page.addScriptToEvaluateOnNewDocument", source=MOUTH + EAR)
    b.go("about:blank")

    def again():
        b.go(s.url)
        b.wait("document.readyState==='complete'&&!!window.hears&&document.querySelectorAll('#p>p').length>1")

    def choose(v):
        b.js("(function(){var e=document.getElementById('lv');e.value=%s;e.dispatchEvent(new Event('change'))})()" % json.dumps(v))

    def heard(n, why):
        s.wait(lambda: len(el.said) >= n, 8, why)
    again()
    b.tap("#z")
    b.js("document.getElementById('l').scrollTop=1e4")
    b.tap("#lf")
    b.type("sk_wrong_wrong_wrong")
    b.key("Enter")
    b.wait("/Invalid API key/.test(document.getElementById('n').textContent)", 5)
    ok("a key that does not work is not kept", visible(b, "#lf") and not el.said)
    b.js("document.getElementById('lf').value=''")
    b.tap("#lf")
    b.type(el.KEY)
    b.tap("#lj")
    b.wait("document.getElementById('lf').hidden&&document.getElementById('lv').value==='eleven:voiceSara1'", 5)
    heard(1, "for the sample")
    same("with a key it reads at once, in the language one speaks", el.said[0], {"text": "This is how I will read to you.", "model_id": "eleven_v4_turbo", "language_code": "en", "voice": "voiceSara1"})
    same("its voices are beside the browser's own", b.js("[].map.call(document.querySelectorAll('#lv option'),function(o){return o.textContent})"), ["The browser's usual voice", "Robot", "Ada, my own", "Sara", "Zoe"])
    same("the key is not on the page", b.js("document.getElementById('lf').value+(document.documentElement.outerHTML.indexOf(%s)>=0)" % json.dumps(el.KEY)), "false")
    choose("eleven:voiceZoe02")
    heard(2, "for the sample of another")
    s.wait(lambda: s.ed.page.reader == ["voiceZoe02", "Zoe"], 5, "for the choice")
    for w, h in ((320, 640), (412, 915), (740, 360), (1280, 800)):
        b.screen(w, h, w < 1000)
        time.sleep(.2)
        b.js("document.getElementById('l').scrollTop=1e4")
        same(f"the settings with a key at {w}", b.js(SEEN % "'#l'"), [])
    b.screen(412, 915, True)
    n = len(el.said)
    same("it reads as fast as the voice speaks", (b.js("document.getElementById('lx').value"), b.js("tape.playbackRate")), ("1", 1))
    b.js("(function(){var e=document.getElementById('lx');e.value='1.35';e.dispatchEvent(new Event('change'))})()")
    heard(n + 1, "for the sample of the speed")
    same("or faster, and one hears how fast", b.wait("tape.playbackRate!==1&&[tape.playbackRate,tape.preservesPitch]", 5), [1.35, True])
    # it is there the next time, and reads the answers
    again()
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    b.tap("#m")
    Parrot.says[:], n = ["It is a quiet opening. I would keep it."], len(el.said)
    b.js("hears('what do you think')")
    heard(n + 1, "for the answer")
    same("the answer is read by the voice that was chosen", (el.said[-1]["text"], el.said[-1]["voice"]), ("It is a quiet opening. I would keep it.", "voiceZoe02"))
    b.wait("document.querySelector('#m span').textContent==='Listening'", 8)
    same("and the browser's own is silent", b.js("said"), [])
    same("the speed is kept", b.js("tape.playbackRate"), 1.35)
    # a long one, and one's own turn in the middle of it
    long = [f"This is sentence number {i}, and it goes on for a little while so that it takes some time to say." for i in range(30)]
    Parrot.says[:], n = [" ".join(long)], len(el.said)
    b.js("hears('tell me more')")
    heard(n + 3, "for the third part")
    got = "".join(x["text"] for x in el.said[n:])
    ok("a long answer comes in parts, in order, the first one short", " ".join(long).startswith(got.strip()) and len(el.said[n]["text"]) <= 200 and max(len(x["text"]) for x in el.said[n:]) <= 600, [len(x["text"]) for x in el.said[n:]])
    b.tap("#m")
    time.sleep(.1)
    n = len(el.said)
    time.sleep(1)
    same("a tap stops it, and nothing more is asked for", (len(el.said), text(b, "#m span")), (n, "Listening"))
    # it fails in the middle
    el.why["number 5,"] = "Quota exceeded."
    Parrot.says[:] = [" ".join(long[:8])]
    b.js("said.length=0;hears('and now')")
    b.wait("document.getElementById('n').textContent==='ElevenLabs: Quota exceeded. The browser reads meanwhile.'", 8)
    b.wait("document.querySelector('#m span').textContent==='Listening'&&said.length>0", 8)
    spoken, failed = b.js("said"), el.said[-1]["text"]
    same("as fast as the other", b.js("pace"), 1.35)
    same("the browser reads on from there, and nothing is left out", "".join(spoken), " ".join(long[:8])[" ".join(long[:8]).index(failed):])
    # the browser's own again
    b.tap("#no")
    b.wait("!document.body.classList.contains('talking')", 5)
    time.sleep(.2)
    b.tap("#z")
    b.wait("document.querySelectorAll('#lv optgroup option').length===3", 5)
    n = len(el.said)
    choose("robot")
    s.wait(lambda: s.ed.page.reader is None, 5, "for the browser's voice")
    time.sleep(.3)
    same("the browser's own voice can be had back", (len(el.said), b.js("document.getElementById('lv').value"), b.js("said[said.length-1]")), (n, "robot", "This is how I will read to you."))
    b.js("document.getElementById('l').scrollTop=1e4")
    b.tap("#lj")
    click_text(b, "#n button", "Remove")
    b.wait("!document.getElementById('lf').hidden&&document.querySelectorAll('#lv optgroup').length===0", 5)
    ok("the key is taken away", not os.path.exists(s.work + "/config/texadillo/elevenlabs.key"))
    same("no mistakes in the page", b.errors, [])
    b.close(), s.close()


def part_passages():
    doc = ("One line here.\n% PRIVATE COMMENT\nAnother line.\n\nТекст для книги.\n\n"
           "\\begin{secret}\n\\section{PRIVATE TITLE}\nPRIVATE PLAN\n\\end{secret}\n\nLast paragraph.\n")
    s, b = start("one.tex", files={"one.tex": doc})

    def question(answer, expected):
        b.wait("document.body.classList.contains('talking')")
        Parrot.says[:] = [answer]
        talk(b, "polish")
        b.wait("!document.getElementById('ok').disabled", 10)
        prompt = Parrot.asked[-1]
        ok("the selected passage reaches the agent", "<passage>\n" + expected + "\n</passage>" in prompt, prompt)
        ok("private text stays out of the passage, context and title", "PRIVATE" not in prompt, prompt)

    b.js("""(function(){var r=document.createRange(),s=getSelection();r.selectNodeContents(document.querySelector('#p>p'));
        s.removeAllRanges();s.addRange(r)})()""")
    b.wait("document.body.classList.contains('marked')")
    b.tap("#pill")
    question("<old>One line here.</old><new>Opening line.</new>", "One line here.\n% (hidden note 1)\nAnother line.")
    b.tap("#ok")
    doc = doc.replace("One line here.", "Opening line.")
    s.wait(lambda: s.text() == doc, 5, "for the comment to be put back")
    b.wait("document.querySelector('#p>p').textContent.includes('Opening line.')")
    mark(b, "Текст")
    b.wait("document.body.classList.contains('marked')")
    b.tap("#pill")
    question("<text>Глава</text>", "Текст")
    b.tap("#no")
    b.wait("!document.querySelector('#p .ed')")
    b.tap("#z")
    b.tap("#lk")
    b.wait("document.querySelector('#p .ed.s textarea')")
    b.js("""(function(){var t=document.querySelector('#p .ed.s textarea'),i=t.value.indexOf('paragraph');
        t.focus();t.setSelectionRange(i,i+9)})()""")
    tool(b, "a")
    question("<text>word</text>", "paragraph")
    b.tap("#ok")
    doc = doc.replace("paragraph", "word")
    s.wait(lambda: s.text() == doc, 5, "for a change in the source selection only")
    b.wait("!document.querySelector('#p .ed')")
    asked = len(Parrot.asked)
    b.js("""(function(){var r=document.createRange(),s=getSelection();r.selectNode(document.querySelector('#p>p'));
        s.removeAllRanges();s.addRange(r)})()""")
    b.wait("document.body.classList.contains('marked')")
    b.tap("#pill")
    b.wait("document.body.classList.contains('talking')")
    ok("a paragraph marked from outside is that paragraph, and never the whole", len(Parrot.asked) == asked and "this passage" in text(b, "#r"), text(b, "#r"))
    b.tap("#no")
    b.wait("!document.body.classList.contains('talking')")
    b.js("""(function(){var r=document.createRange(),s=getSelection();r.selectNodeContents(document.querySelector('#wf'));
        s.removeAllRanges();s.addRange(r)})()""")
    b.wait("document.body.classList.contains('marked')")
    b.tap("#pill")
    b.wait("document.getElementById('n').textContent.includes('Could not locate')")
    ok("an unmappable mark never starts a whole review", len(Parrot.asked) == asked and not b.js("document.body.classList.contains('talking')"))
    b.js("getSelection().removeAllRanges()")
    b.wait("!document.body.classList.contains('marked')")
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
    Parrot.says[:] = ["<old>Opening line.</old><new>A new beginning.</new>"]
    talk(b, "change the opening")
    b.wait("!document.getElementById('ok').disabled", 10)
    s.screen.press("c-home")
    s.screen.press("paste", "Important ")
    s.wait(lambda: s.text() == "Important " + doc)
    s.do("whole", who="other", n="new")
    b.tap("#ok")
    b.wait("document.getElementById('n').textContent.includes('Copy the new text')")
    same("a rejected stale suggestion can be copied and leaves the terminal edit intact", s.text(), "Important " + doc)
    same("no mistakes while marking passages", b.errors, [])
    b.close(), s.close()

    twice = "Repeated.\n\nRepeated.\n"
    s, b = start("one.tex", files={"one.tex": twice})
    b.tap("#p p")
    b.wait("document.querySelector('#p .ed textarea')")
    s.wait(lambda: s.ed.page.region)
    s.screen.press("c-home")
    s.screen.press("paste", "Important ")
    s.wait(lambda: s.text() == "Important " + twice)
    to_end(b)
    b.type(" Browser draft.")
    b.wait("document.getElementById('n').textContent.includes('changed in the terminal')")
    same("a conflicting draft stays in the browser for copying", value(b)[0], "Repeated. Browser draft.")
    same("the second copy is left alone", s.text(), "Important " + twice)
    b.close(), s.close()


PARTS = {k[5:]: v for k, v in list(globals().items()) if k.startswith("part_")}
for name in sys.argv[1:] or PARTS:
    at = time.time()
    n = list(N)
    try:
        PARTS[name]()
    except AssertionError as e:
        ok(name + " broke off", False, f"{e} (line {e.__traceback__.tb_next.tb_lineno if e.__traceback__.tb_next else '?'})")
    print(f"{name}: {N[0] - n[0]} ok, {N[1] - n[1]} BAD, {time.time() - at:.0f} s", flush=True)
sys.exit(bool(N[1]))
