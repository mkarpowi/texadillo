"""Git behind the page and the terminal: a bare repository plays the server, and a second copy the author's other device. No browser, no network.
Parts: commit, pull, merge, run, wait, keys. Without a name, all of them."""
import json, os, subprocess, sys, threading, time, urllib.request
from unittest.mock import patch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import Stage
from book import FILES

N = [0, 0]
PARTS = ["commit", "pull", "merge", "run", "wait", "keys"]
WANT = sys.argv[1:] or PARTS
assert not set(WANT) - set(PARTS), WANT


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[:700])


def same(what, got, want):
    ok(what, got == want, f"got {got!r}, not {want!r}")


def settings(more=""):
    """Never the author's own settings of git."""
    with open(os.environ["GIT_CONFIG_GLOBAL"], "w") as f:
        f.write("[user]\n name = A. Writer\n email = a@example.com\n[init]\n defaultBranch = main\n[protocol \"file\"]\n allow = always\n" + more)


def prepare(t):
    os.environ.update(GIT_CONFIG_GLOBAL=t.HOME + "/gitconfig", GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=t.HOME)
    settings()


s = Stage(FILES, "lake/one.tex", prepare)
t, ed, lake, other, server = s.t, s.ed, s.path("lake"), s.work + "/other", s.work + "/server.git"


def git(*a, at=None):
    r = subprocess.run(["git", *a], cwd=at or lake, capture_output=True, text=True)
    assert not r.returncode, (a, r.stderr)
    return r.stdout.strip()




def g(what, **m):
    with urllib.request.urlopen(urllib.request.Request(s.url + "do", json.dumps(dict(m, do="git", what=what, who="test")).encode()), timeout=90) as r:
        return json.loads(r.read())


paths = lambda: {f["path"]: (f["what"], f["on"]) for f in s.get("git")["files"]}


def elsewhere(name, old, new, message="From the other device"):
    git("pull", "-q", "--no-rebase", at=other)
    p = f"{other}/{name}"
    text = open(p).read() if os.path.exists(p) else ""
    assert old in text, (old, text)
    open(p, "w").write(text.replace(old, new) if old else text + new)
    git("add", "-A", at=other), git("commit", "-qm", message, at=other), git("push", "-q", at=other)


def write(old, new):
    """The author writes in the open file; it is not saved."""
    r = s.do("open", n=1, lo=s.text().split("\n").index(old), old=old, kind="p")
    assert r["ok"], r
    assert s.do("edit", n=1, old=old, text=new)["ok"]
    s.do("close", n=1)


# a folder without git, and the first commit
same("no git here", s.get("git"), {"git": False, "busy": "", "ok": True})
r = g("commit", message="x", files=["one.tex"])
ok("a commit without git is refused in words", not r["ok"] and "Traceback" not in r["why"], r)
r = g("begin")
ok("git begins, in the document's folder", r["ok"] and os.path.isdir(lake + "/.git") and not os.path.exists(s.path(".git")), r)
ok("what LaTeX leaves is not kept, nor the PDF of the book", {"*.aux", "/main.pdf"} <= set(open(lake + "/.gitignore").read().split("\n")))
open(lake + "/main.aux", "w").close()
same("only the document goes in by default", paths(), {n: ("new", n not in (".gitignore", "notes.tex"))
     for n in (".gitignore", "main.tex", "notes.tex", "one.tex", "three.tex", "two.tex")})
same("nothing to push yet", g("push")["why"], "Nothing is committed yet")
same("a commit needs words", g("commit", message="  ", files=["one.tex"])["why"], "Say in a few words what changed")
same("and a file", g("commit", message="x", files=["none.tex"])["why"], "Choose at least one file")
r = g("commit", message="The lake\n\n# as it is", files=list(paths()))
same("the first commit", (r.get("note"), git("log", "-1", "--format=%B")), ("Committed 6 files: The lake", "The lake\n\n# as it is"))
same("all is committed", (paths(), [x["what"] for x in s.get("git")["log"]]), ({}, ["The lake"]))

# sending it to a server
r = g("push")
ok("where to is asked", not r["ok"] and r.get("remote"), r)
for bad in ("--mirror=push", "two words", " "):
    r = g("push", address=bad)
    ok("an address is an address: " + bad, not r["ok"] and ("not an address" in r["why"] or r.get("remote")) and not git("remote"), r)
git("init", "-q", "--bare", "-b", "main", server, at=s.work)
r = g("push", address=server)
same("the first push", (r.get("note"), git("rev-parse", "main", at=server)), ("Pushed main to origin", git("rev-parse", "HEAD")))
same("then there is nothing to push", g("push")["note"], "Nothing to push: the server has everything that is committed")
git("clone", "-q", server, other, at=s.work)

if "commit" in WANT:
    # what goes in, and what stays out
    write("They had rowed since \\emph{morning}. The distance was $d = v t$, and it did not get smaller.", "They had rowed since dawn. The distance was $d = v t$, and it did not get smaller.")
    ok("not saved yet", ed.buf.dirty)
    ok("git gets it from the file", s.do("store")["ok"] and not ed.buf.dirty and "since dawn" in s.read("lake/one.tex"))
    open(lake + "/plan.txt", "w").write("a plan\n")
    open(lake + "/a*ż.tex", "w").write("An odd name.\n")
    open(lake + "/a plain ż.tex", "w").write("The odd name, read as a pattern, means this one too.\n")
    s.do("part", title="The Storm", id="p")
    s.do("store")
    d = paths()
    same("a new chapter of the book goes in by itself, other new files do not",
         {k: v for k, v in d.items() if k != "one.tex"}, {"main.tex": ("changed", True), "The-Storm.tex": ("new", True), "plan.txt": ("new", False), "a*ż.tex": ("new", False), "a plain ż.tex": ("new", False)})
    s.do("go", path=lake + "/one.tex")
    p = g("changes", path="one.tex")["parts"]
    ok("what changed, word by word", ["-", "\\emph{morning}."] in p and ["+", "dawn."] in p and ["f", "one.tex"] in p, p)
    same("a new file is all new", g("changes", path="plan.txt")["parts"], [["t", "A new file"], ["+", "a plan\n"]])
    ok("no way out of the folder", not g("changes", path="../../gitconfig")["ok"])
    r = g("commit", message="An odd one", files=["a*ż.tex"])
    same("only what was chosen", (r.get("note"), git("-c", "core.quotepath=false", "show", "--name-only", "--format=", "HEAD")), ("Committed 1 file: An odd one", "a*ż.tex"))
    same("and not what its name could mean", paths()["a plain ż.tex"], ("new", False))
    os.unlink(lake + "/a plain ż.tex")
    git("add", "plan.txt")
    g("commit", message="The storm", files=["main.tex", "The-Storm.tex", "one.tex"])
    same("what was added elsewhere waits", (paths(), git("show", "--name-only", "--format=", "HEAD").split()), ({"plan.txt": ("new", True)}, ["The-Storm.tex", "main.tex", "one.tex"]))
    git("mv", "notes.tex", "old notes.tex")
    os.unlink(lake + "/plan.txt")
    same("a file with another name", paths()["old notes.tex"], ("renamed", True))
    r = g("commit", message="Another name", files=["old notes.tex"])
    same("goes in as one", (r["ok"], git("show", "--name-status", "--format=", "-M", "HEAD")), (True, "R100\tnotes.tex\told notes.tex"))
    g("commit", message="No plan", files=["plan.txt"])
    git("reset", "-q")
    d = s.get("git")
    same("ahead of the server", (d["ahead"], d["behind"], d["up"]), (3, 0, "origin/main"))
    same("pushed", g("push")["note"], "Pushed 3 commits to origin/main")
    r = g("changes", commit=s.get("git")["log"][1]["id"])
    ok("an earlier commit", r["parts"][0][0] == "t" and "The storm" in r["parts"][0][1] and ["f", "The-Storm.tex"] in r["parts"], r)
    for bad in ("HEAD", "--output=x", "ffffffff"):
        ok(f"no commit {bad}", not g("changes", commit=bad)["ok"] and not os.path.exists(lake + "/x"))

if "pull" in WANT:
    # pulling
    same("nothing new", g("pull")["note"], "Nothing new on the server")
    elsewhere("one.tex", "who did not wave", "who waved")
    # Pause just after the network round trip, before the editor can merge.
    second = s.path("copy")
    git("clone", "-q", lake, second)
    git("remote", "set-url", "origin", server, at=second)
    git("fetch", "-q", at=second)
    def tips():
        return [(git("rev-parse", "HEAD", at=p), open(p + "/one.tex").read()) for p in (lake, second)]

    def delayed(change):
        before, pending, resume = tips(), threading.Event(), threading.Event()
        fetch, result = ed.git.fetch, []
        def wait(*args):
            target = fetch(*args)
            pending.set()
            assert resume.wait(20)
            return target
        with patch.object(ed.git, "fetch", wait):
            thread = threading.Thread(target=lambda: result.append(g("pull")))
            thread.start()
            try:
                assert pending.wait(20), result
                change()
            finally:
                resume.set()
                thread.join(20)
        ok("a changed pull target stops the merge", result and not result[0]["ok"] and "upstream changed" in result[0]["why"], result)
        same("neither worktree nor tip changed", tips(), before)

    delayed(lambda: s.do("go", path=second + "/one.tex"))
    assert s.do("go", path=lake + "/one.tex")["ok"]
    delayed(lambda: git("checkout", "-qb", "alternate"))
    git("checkout", "-q", "main")
    delayed(lambda: git("branch", "--unset-upstream"))
    # A branch with no upstream picks its matching remote branch on the next pull.
    r = g("pull")
    ok("a pull says what came", r.get("note") == "Pulled 1 commit: one.tex", r)
    ok("and the text follows at once", "who waved" in s.text() and not ed.buf.dirty)
    elsewhere("two.tex", "Nobody asked", "Nobody ever asked")
    write("On the shore stood a man with a \\textbf{lantern}, who waved.", "On the shore stood a man with a \\textbf{lantern}, who waved twice.")
    ok("unsaved words are saved, and stay", g("pull")["ok"] and "waved twice" in s.read("lake/one.tex") and "ever asked" in s.read("lake/two.tex"))
    elsewhere("one.tex", "who waved", "who sang")
    now, head = s.read("lake/one.tex"), git("rev-parse", "HEAD")
    r = g("pull")
    ok("changes that are not committed are not run over", not r["ok"] and "Commit first" in r["why"] and "one.tex" in r["why"], r)
    same("nothing moved", (s.read("lake/one.tex"), git("rev-parse", "HEAD")), (now, head))
    g("commit", message="Twice", files=["one.tex"])
    r = g("push")
    ok("a push that has to wait for a pull", not r["ok"] and r.get("pull"), r)
    now, head = s.read("lake/one.tex"), git("rev-parse", "HEAD")
    r = g("pull")
    ok("the same place changed on both sides", not r["ok"] and r.get("clash") and "one.tex" in r["why"], r)
    same("everything is as it was", (s.read("lake/one.tex"), git("rev-parse", "HEAD"), git("status", "--porcelain"), s.get("git")["unfinished"]), (now, head, "", ""))
    r = g("pull", keep="mine")
    ok("mine stays there", r["ok"] and "waved twice" in s.read("lake/one.tex") and "who sang" not in s.text() and not git("status", "--porcelain"), r)
    same("and it can be pushed", g("push")["ok"], True)
    elsewhere("one.tex", "twice", "three times")
    write("On the shore stood a man with a \\textbf{lantern}, who waved twice.", "On the shore stood a man with a \\textbf{lantern}, who waved often.")
    s.do("store"), g("commit", message="Often", files=["one.tex"])
    ok("theirs comes", g("pull", keep="theirs")["ok"] and "three times" in s.text() and "often" not in s.text())
    g("push")
    # the author's git is set to rebase: the same words mean the same
    settings("[pull]\n rebase = true\n")
    for keep, stays in (("mine", "seven times"), ("theirs", "six times")):
        line = next(l for l in s.text().split("\n") if l.startswith("On the shore"))
        elsewhere("one.tex", line, "On the shore stood a man, six times.")
        write(line, "On the shore stood a man, seven times.")
        s.do("store"), g("commit", message="Seven", files=["one.tex"])
        r = g("pull")
        ok("with rebase, a clash is found and put back", r.get("clash") and not s.get("git")["unfinished"] and "seven times" in s.text(), r)
        r = g("pull", keep=keep)
        ok(f"with rebase, {keep}", r["ok"] and stays in s.text() and s.get("git")["branch"] == "main" and not git("rev-list", "--merges", "@{u}..HEAD"), (r, s.text()[-200:]))
        ok("pushed after a rebase", g("push")["ok"])
        write("On the shore stood a man, " + stays + ".", "On the shore stood a man with " + keep + ".")
        s.do("store"), g("commit", message="On", files=["one.tex"]), g("push")
    settings()
    # a file that is there already, and one that is gone on the other side
    elsewhere("map.tex", "", "Their map.\n")
    open(lake + "/map.tex", "w").write("My map.\n")
    r = g("pull")
    ok("a file that is not in git is not run over", not r["ok"] and "map.tex" in r["why"] and s.read("lake/map.tex") == "My map.\n", r)
    os.unlink(lake + "/map.tex")
    ok("then it comes", g("pull")["ok"] and s.read("lake/map.tex") == "Their map.\n")
    git("pull", "-q", at=other), git("rm", "-q", "map.tex", at=other), git("commit", "-qm", "No map", at=other), git("push", "-q", at=other)
    open(lake + "/map.tex", "a").write("Mine too.\n")
    g("commit", message="My map", files=["map.tex"])
    r = g("pull", keep="mine")
    ok("deleted there, changed here: nothing is guessed", not r["ok"] and not r.get("clash") and not s.get("git")["unfinished"] and "Mine too" in s.read("lake/map.tex"), r)
    git("reset", "-q", "--hard", "@{u}")
    # the open file changed on disk as well, and is not saved here
    write(next(l for l in s.text().split("\n") if l.startswith("On the shore")), "Unsaved words.")
    open(lake + "/one.tex", "a").write("From another program.\n")
    r = g("pull")
    ok("which version is asked, before anything", not r["ok"] and (r.get("outside") or "Nothing new" in str(r)), r)
    ok("and the unsaved words are here", "Unsaved words." in s.text() and s.do("save", take="mine")["ok"])

if "merge" in WANT:
    # a merge that was begun in a terminal
    g("commit", message="Mine", files=["one.tex"])
    elsewhere("one.tex", "The boat was old", "The boat was new")
    write(next(l for l in s.text().split("\n") if l.startswith("The boat was old")), "The boat was blue.")
    s.do("store"), g("commit", message="Blue", files=["one.tex"]), git("fetch", "-q")
    subprocess.run(["git", "merge", "-q", "origin/main"], cwd=lake, capture_output=True)
    s.do("follow")
    d = s.get("git")
    same("a merge is not finished", (d["unfinished"], paths().get("one.tex")), ("merge", ("in conflict", True)))
    ok("no pull over it", "merge is not finished" in g("pull")["why"])
    ok("marks of both versions do not go in", "both versions" in g("commit", message="Joined", files=["one.tex"])["why"])
    text = s.read("lake/one.tex")
    open(lake + "/one.tex", "w").write(text[:text.index("<<<<<<<")] + "The boat was blue and new." + text[text.index(">>>>>>>"):].partition("\n")[2])
    r = g("commit", message="Joined", files=["one.tex"])
    ok("it is finished with a commit", r["ok"] and git("log", "-1", "--format=%P").count(" ") == 1 and not s.get("git")["unfinished"], r)
    g("push"), s.do("follow")

if "run" in WANT:
    # any command
    r = g("run", text="git log --oneline -1")
    ok("a command, and what it says", r["ok"] and "The lake" in r["text"] or len(WANT) > 1 and r["text"], r)
    same("as a phone writes quotation marks", (g("run", text="commit --allow-empty -m “In two words”")["ok"], git("log", "-1", "--format=%s")), (True, "In two words"))
    ok("nothing is run but git", "not a git command" in g("run", text="; touch x")["text"] + g("run", text="'log; touch x'")["text"] and not os.path.exists(lake + "/x"))
    same("half a quotation", g("run", text='commit -m "half')["why"], "A quotation mark is missing")
    r = g("run", text="commit")
    ok("no editor is waited for", r["ok"], r)
    open(lake + "/one.tex", "a").write("To be lost.\n")
    for text in ("reset --hard", "checkout one.tex", "restore one.tex", "-c a.b=c checkout -- .", "clean -fd", "push -f", "push origin +main", "push origin :main", "branch -D x", "stash drop", "switch -f main", "checkout -qf main"):
        r = g("run", text=text)
        ok(f"asked before: {text}", not r["ok"] and r.get("risky") and "To be lost" in s.read("lake/one.tex"), r)
    for text in ("status", "log -p -1", "restore --staged one.tex", "clean -n", "branch -a", "stash list", "reset", "checkout -b trial", "switch main", "push --dry-run", "reflog"):
        r = g("run", text=text)
        ok(f"not asked: {text}", r["ok"], r)
    s.wait(lambda: "To be lost" in s.text(), 6, "for the text")
    ok("sure", g("run", text="reset --hard", sure=True)["ok"] and "To be lost" not in s.read("lake/one.tex") and "To be lost" not in s.text())
    git("switch", "-q", "-c", "short"), git("rm", "-q", "one.tex"), git("commit", "-qm", "Without"), git("switch", "-q", "main")
    s.do("follow")
    r = g("run", text="switch short")
    ok("the open file is not in that version: it is said, and its text stays", "one.tex is not there" in r["note"] and "The boat" in s.text(), r)
    g("run", text="switch main")
    ok("and it is back", "The boat" in s.read("lake/one.tex") and not ed.buf.dirty)

if "wait" in WANT:
    # a server that does not answer, one that wants a password, and stopping
    ssh = s.work + "/ssh"
    open(ssh, "w").write("#!/bin/sh\ncat '%s/said' >&2; test -e '%s/slow' && sleep 60; exit 255\n" % (s.work, s.work))
    os.chmod(ssh, 0o755)
    os.environ["GIT_SSH_COMMAND"] = ssh
    git("remote", "set-url", "origin", "git@example.invalid:book.git")
    for said, want, more in (("git@example.invalid: Permission denied (publickey).", "password", "login"), ("Host key verification failed.", "password", "login"),
                             ("ssh: Could not resolve hostname example.invalid: Name or service not known", "online", None)):
        open(s.work + "/said", "w").write(said + "\n")
        r = g("pull")
        ok("said in plain words: " + said[:40], want in r["why"] and (not more or r.get(more)), r)
    open(s.work + "/slow", "w").close()
    got = []
    th = threading.Thread(target=lambda: got.append(g("pull")))
    at = time.time()
    th.start()
    s.wait(lambda: s.get("git")["busy"] == "pull", 10, "for it to begin")
    s.wait(lambda: ed.git.p, 10, "for git")
    ok("one thing at a time", "still at work" in g("push")["why"])
    ok("the writing goes on meanwhile", s.do("store")["ok"])
    g("stop")
    th.join(20)
    ok("it stops when it is told to", got and got[0]["why"] == "Stopped" and time.time() - at < 50, got)
    same("and nothing hangs on", s.get("git")["busy"], "")
    os.unlink(s.work + "/slow"), os.environ.pop("GIT_SSH_COMMAND")
    git("remote", "set-url", "origin", server)
    settings()
    c = open(os.environ["GIT_CONFIG_GLOBAL"]).read()
    open(os.environ["GIT_CONFIG_GLOBAL"], "w").write("[user]\n useConfigOnly = true\n")
    open(lake + "/one.tex", "a").write("More.\n")
    r = g("commit", message="Who am I", files=["one.tex"])
    ok("a git that does not know the author", "who you are" in r["why"], r)
    open(os.environ["GIT_CONFIG_GLOBAL"], "w").write(c)
    same("nobody asks for what does not exist", g("fly")["ok"], False)

if "keys" in WANT:
    # the terminal: the same, with keys
    open(lake + "/one.tex", "a").write("More.\n")
    seen = lambda what: s.wait(lambda: any(what in r for r in s.screen.rows), 15, f"for {what!r} in {[r for r in s.screen.rows if r.strip()][-6:]}")
    s.wait(lambda: "More." in s.text(), 6, "for the text")
    elsewhere("two.tex", "asked whose", "wondered whose")
    s.screen.press("c-d")
    seen("1 changed file")
    s.screen.press("enter")
    seen("✓ one.tex")
    s.screen.press("down"), s.screen.press("enter")
    seen("Commit 0 files")
    s.screen.press("enter")
    seen("Commit 1 file")
    s.screen.press("up"), s.screen.press("enter")
    seen("What changed?")
    s.screen.press("text", "By keys")
    s.screen.press("enter")
    seen("Committed 1 file: By keys")
    same("a commit by keys", git("log", "-1", "--format=%s"), "By keys")
    s.screen.press("up"), s.screen.press("enter")
    seen("Pulled 1 commit: two.tex")
    s.screen.press("down"), s.screen.press("enter")
    seen("to origin/main")
    same("pushed by keys", git("rev-parse", "main", at=server), git("rev-parse", "HEAD"))
    line = next(l for l in s.text().split("\n") if l.startswith("More."))
    s.screen.press("esc")
    elsewhere("one.tex", "More.", "Less.")
    open(lake + "/one.tex", "w").write(s.text().replace("More.", "Much more."))
    s.wait(lambda: "Much more." in s.text(), 8, "for the text")
    g("commit", message="Much", files=["one.tex"])
    s.screen.press("c-d")
    seen("everything is committed")
    s.screen.press("down"), s.screen.press("enter")
    seen("keep mine there")
    s.screen.press("text", "m")
    seen("Pulled 1 commit")
    ok("mine, by keys", "Much more." in s.text() and "Less." not in s.text() and not s.get("git")["unfinished"])
    s.screen.press("esc")
    s.do("go", path=s.path("boats/boats.tex"))
    s.screen.press("c-d")
    seen("No git in boats yet")
    s.screen.press("esc")
    time.sleep(.3)
    ok("no is no", not os.path.exists(s.path("boats/.git")))

ok("nothing broke", not s.fell, s.fell)
s.close()
print(f"git {' '.join(sys.argv[1:]) or 'all'}: {N[0]} ok, {N[1]} BAD")
sys.exit(bool(N[1]))
