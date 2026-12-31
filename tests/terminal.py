"""The program itself in a terminal, without the page: it starts, sets things, writes, saves and leaves."""
import atexit, fcntl, json, os, pty, re, select, shutil, struct, subprocess, sys, tempfile, termios, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book import FILES
PROGRAM = os.environ.get("TEXADILLO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texadillo")
work = os.path.realpath(tempfile.mkdtemp(prefix="texadillo-test-"))
atexit.register(shutil.rmtree, work, True)
for name, text in FILES.items():
    os.makedirs(os.path.dirname(f"{work}/library/{name}"), exist_ok=True)
    open(f"{work}/library/{name}", "w").write(text)
os.makedirs(work + "/config/texadillo")
open(work + "/config/texadillo/config", "w").write(f"[texadillo]\nlibrary = {work}/library\n")
env = dict(os.environ, XDG_CONFIG_HOME=work + "/config", XDG_STATE_HOME=work + "/state", TERM="xterm", GIT_CONFIG_GLOBAL=work + "/gitconfig", GIT_CONFIG_NOSYSTEM="1", GIT_PAGER="cat", GIT_CEILING_DIRECTORIES=work)
open(work + "/gitconfig", "w").write("[user]\n name = A. Writer\n email = a@example.com\n[init]\n defaultBranch = main\n")
N = [0, 0]


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[-900:])


run = lambda *a: subprocess.run([sys.executable, PROGRAM, *a], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
ok("--version", re.fullmatch(r"texadillo \d+\.\d+\.\d+\n", run("--version").stdout))
ok("--help", "side panel" in run("--help").stdout, run("--help").stdout)
r = run("new", "The Lake")
ok("without a terminal new prints the created path", r.returncode == 0 and not r.stderr and
   r.stdout.strip() == work + "/library/The-Lake/The-Lake.tex" and os.path.isfile(r.stdout.strip()), r)
r2 = run("new", "The Lake")
ok("a title that is taken", r2.returncode and "already there" in r2.stderr and "Traceback" not in r2.stderr, r2.stderr)
subprocess.run(["git", "config", "--global", "user.name", r"TITLE & A^2 ~ B\C"], env=env, check=True)
r = run("new", r"The AUTHOR of A^2 ~ B\C & 50% {#$}_")
paper = r.stdout.strip()
source = open(paper).read() if not r.returncode else ""
ok("title and author are literal, including placeholder words",
   r"\title{The AUTHOR of A\textasciicircum{}2 \textasciitilde{} B\textbackslash{}C \& 50\% \{\#\$\}\_}" in source and
   r"\author{TITLE \& A\textasciicircum{}2 \textasciitilde{} B\textbackslash{}C}" in source, r)
if source:
    pdf = run("pdf", paper)
    ok("the escaped starter paper compiles", not pdf.returncode and os.path.isfile(paper[:-4] + ".pdf"), pdf)
subprocess.run(["git", "config", "--global", "user.name", "A. Writer"], env=env, check=True)
subprocess.run(["git", "init", "-q", "--bare", "-b", "main", work + "/server.git"], env=env, check=True)
with open(work + "/ssh", "w") as f:  # like ssh with a key that has a passphrase: without a terminal there is nobody to ask
    f.write("""#!/bin/sh
( : </dev/tty ) 2>/dev/null || { echo 'git@example.invalid: Permission denied (publickey).' >&2; exit 255; }
printf 'Passphrase: ' >/dev/tty; read x </dev/tty; [ "$x" = secret ] || exit 255
for last; do :; done; exec sh -c "$last"
""")
os.chmod(work + "/ssh", 0o755)
env["GIT_SSH_COMMAND"] = work + "/ssh"
pid, fd = pty.fork()
if not pid:
    os.execvpe(sys.executable, [sys.executable, PROGRAM, work + "/library/lake/one.tex"], env)
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 30, 80, 0, 0))


def see(want, keys=b"", secs=10):
    """Press these; then this has to be seen."""
    if keys:
        os.write(fd, keys)
    out, end = "", time.time() + secs
    while time.time() < end:
        if select.select([fd], [], [], .1)[0]:
            try:
                out += os.read(fd, 65536).decode("utf-8", "replace")
            except OSError:
                break
            if re.search(want, re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out)):
                return True
    ok(f"to see {want!r}", False, repr(out))


ok("the text", see("The boat was old"))
ok("the settings have Talk", see(r"Talk +on", b"\x0c"))
ok("which can be turned off", see(r"Talk +off, only read and write", b"\x1b[B\x1b[B\r"))
ok("and stays off", "talk = off" in open(work + "/config/texadillo/config").read())
ok("back to the text", see("The boat was old", b"\x1b"))
ok("a folder without git", see("No git in lake yet", b"\x04"))
ok("git begins, and its menu opens", see(r"Another git command", b"y") and os.path.isdir(work + "/library/lake/.git"))
time.sleep(.3)
ok("git gets the terminal", see(r"No commits yet[\s\S]*Enter goes back", b"another\rstatus\r"))
ok("and gives it back", see("Another git command", b"\r"))
time.sleep(.3)
ok("a question before work is lost", see("throw away work", b"another\rclean -fd\r") and os.path.exists(work + "/library/lake/one.tex"))
ok("which can be answered with no", see("Another git command", b"\x1b"))
time.sleep(.3)
ok("a commit", see("Commit 4 files", b"commit\r") and see("What changed", b"\r") and see("Committed 4 files: The lake", b"The lake\r", 20))
time.sleep(.3)
ok("the earlier commits", see(r"The lake +\d+ \w+", b"earlier\r"))
time.sleep(.2)
ok("and what changed in one", see(r"A. Writer[\s\S]*Enter goes back", b"\r"))
ok("the menu again", see("Another git command", b"\r"))
time.sleep(.3)
ok("a server is asked for", see("Address to push to", b"push\r"))
ok("a key with a passphrase: git asks for it in the terminal", see("Passphrase", f"ssh://example.invalid{work}/server.git\r".encode(), 20))
ok("and then it works", see("Enter goes back", b"secret\r", 20) and see("Pushed", b"\r"))
same = [subprocess.run(["git", "rev-parse", "main"], cwd=work + x, env=env, capture_output=True, text=True).stdout for x in ("/server.git", "/library/lake")]
ok("it is on the server", same[0] and same[0] == same[1], same)
time.sleep(.3)
ok("the text again", see("The boat was old", b"\x1b"))
time.sleep(.2)
os.write(fd, b"Now ")
time.sleep(.3)
ok("the outline of all files", see("The Lantern", b"\x0f"))
os.write(fd, b"\x1b")
time.sleep(.3)
ok("leaving asks", see("Save before leaving", b"\x11"))
os.write(fd, b"y")
end = time.time() + 10
code = None
while time.time() < end and code is None:
    if select.select([fd], [], [], .1)[0]:
        try:
            os.read(fd, 65536)
        except OSError:
            pass
    p, st = os.waitpid(pid, os.WNOHANG)
    code = os.waitstatus_to_exitcode(st) if p else None
ok("it leaves in peace", code == 0, code)
ok("what was written is there", "Now " in open(work + "/library/lake/one.tex").read())

# it was called texink: what it kept comes along, once, when it is really started
env.update(XDG_CONFIG_HOME=work + "/config2", XDG_STATE_HOME=work + "/state2")
os.makedirs(work + "/config2/texink")
os.makedirs(work + "/state2/texink/removed")
was = {"config2/texink/config": f"[texink]\nwidth = 60\nlibrary = {work}/library\n", "state2/texink/removed/a.tex": "gone", "state2/texink/b.unsaved": "not saved",
       "state2/texink/talks.json": json.dumps({"/x/a.tex": {"claude": "one", "kept": True}, "/x/b.tex": {"codex": "two"}})}
for name, text in was.items():
    open(f"{work}/{name}", "w").write(text)
kept = lambda name: all(os.path.exists(f"{work}/{n.replace('/texink/', f'/{name}/')}") and open(f"{work}/{n.replace('/texink/', f'/{name}/')}").read() == x for n, x in was.items())
run("--version"), run("--help")
ok("asking for help moves nothing", kept("texink") and not os.path.exists(work + "/config2/texadillo"))
r = run("new", "A Second Paper")
ok("all of it is there under the new name", kept("texadillo") and not os.path.exists(work + "/config2/texink") and not os.path.exists(work + "/state2/texink"), r.stderr)
ok("the old settings count", any("Second" in f for f in os.listdir(work + "/library")), [r.stderr, os.listdir(work + "/library")])
ok("and where Claude's conversations began", json.load(open(work + "/state2/texadillo/texink.json")) == {"folder": work + "/state2/texink/talk", "ids": ["one"]})
os.makedirs(work + "/config2/texink")
open(work + "/config2/texink/config", "w").write("[texink]\nwidth = 99\n")
run("new", "A Third Paper")
ok("later nothing is moved over it", kept("texadillo") and "99" in open(work + "/config2/texink/config").read())
print(f"terminal: {N[0]} ok, {N[1]} BAD")
sys.exit(bool(N[1]))
