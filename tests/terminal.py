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
env = dict(os.environ, XDG_CONFIG_HOME=work + "/config", XDG_STATE_HOME=work + "/state", TERM="xterm")
N = [0, 0]


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[-900:])


run = lambda *a: subprocess.run([sys.executable, PROGRAM, *a], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
ok("--version", re.fullmatch(r"texadillo \d+\.\d+\.\d+\n", run("--version").stdout))
ok("--help", "side panel" in run("--help").stdout, run("--help").stdout)
r = run("new", "The Lake")
r2 = run("new", "The Lake")
ok("a title that is taken", r2.returncode and "already there" in r2.stderr and "Traceback" not in r2.stderr, r2.stderr)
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
