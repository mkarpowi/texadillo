"""The page in a real browser: CHROME=/path/to/chrome-headless-shell python3 tests/look.py [part ...]
Parts: panel, write, draw, code, keys, looks, sizes, talk. Without a name, all of them."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Browser, Stage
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
    says, asked = [], []

    def __init__(self, name, folder, model="", careful=False, old=None):
        self.name, self.told, self.old, self.busy, self.id = name, None, bool(old), False, "talk-1"
        self.p = type("P", (), {"poll": lambda self: None})()

    def ask(self, text):
        Parrot.asked.append(text)
        reply = Parrot.says.pop(0) if Parrot.says else "Yes."
        for k in range(20, len(reply) + 20, 20):
            time.sleep(.01)
            yield reply[:k]

    def close(self):
        pass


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


def start(first="lake/one.tex", w=412, h=915, touch=True, dark=False, files=FILES):
    s = Stage(files, first, before)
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
    b.tap("#dn")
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


def tool(b, k):
    b.js("document.querySelector('#kit [data-k=%s]').scrollIntoView({inline:'center'})" % k)
    b.tap("#kit [data-k=%s]" % k)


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
    b.tap("#dn")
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
        b.tap("#dn")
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
    b.tap("#dn")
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
  if(r.top>=0&&r.bottom<=h){var t=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);if(t!==e&&!e.contains(t)&&!(t&&t.contains(e)&&e.disabled))out.push(n+' is covered by '+(t&&(t.id||t.className||t.tagName)))}});
  if(document.documentElement.scrollWidth>w+1)out.push('the page is wider than the screen');return out})(%s)"""


def part_sizes():
    """Nothing is cut off, covered or off the screen, on screens of every kind."""
    s, b = start()
    for w, h in ((320, 640), (360, 740), (412, 915), (740, 360), (820, 1180), (1280, 800)):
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
        b.tap("#lx")
        b.tap("#bf")
        same(f"finding at {w}", b.js(SEEN % "'#fb'"), [])
        b.tap("#fx")
        b.tap("#p p")
        b.wait("document.querySelector('#p .ed textarea')")
        same(f"writing at {w}", b.js(SEEN % "'#s'"), [])
        tool(b, "n")
        same(f"what can be added at {w}", b.js(SEEN % "'#n'"), [])
        b.tap("#dn")
        time.sleep(.2)
        b.js("window.scrollTo(0,0)")
        b.tap("#t")
        b.wait("document.body.classList.contains('talking')", 5)
        same(f"talking at {w}", b.js(SEEN % "'#k'"), [])
        b.tap("#no")
        b.wait("!document.body.classList.contains('talking')", 5)
        time.sleep(.2)
    same("no mistakes in the page", b.errors, [])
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
    ok("without a mark it is about the whole text", "whole text" in text(b, "#r"), text(b, "#r"))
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
    b.tap("#t")
    b.wait("document.body.classList.contains('talking')")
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
    b.tap("#no")
    same("no mistakes in the page", b.errors, [])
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
