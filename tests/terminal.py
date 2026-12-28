"""The program itself in a terminal, without the page: it starts, sets things, writes, saves and leaves."""
import atexit, fcntl, os, pty, re, select, shutil, struct, subprocess, sys, tempfile, termios, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from book import FILES
PROGRAM = os.environ.get("TEXINK") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texink")
work = os.path.realpath(tempfile.mkdtemp(prefix="texink-test-"))
atexit.register(shutil.rmtree, work, True)
for name, text in FILES.items():
    os.makedirs(os.path.dirname(f"{work}/library/{name}"), exist_ok=True)
    open(f"{work}/library/{name}", "w").write(text)
os.makedirs(work + "/config/texink")
open(work + "/config/texink/config", "w").write(f"[texink]\nlibrary = {work}/library\n")
env = dict(os.environ, XDG_CONFIG_HOME=work + "/config", XDG_STATE_HOME=work + "/state", TERM="xterm")
N = [0, 0]


def ok(what, fine, seen=""):
    N[not fine] += 1
    if not fine:
        print("BAD", what, "|", str(seen)[-900:])


run = lambda *a: subprocess.run([sys.executable, PROGRAM, *a], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=30)
ok("--version", re.fullmatch(r"texink \d+\.\d+\.\d+\n", run("--version").stdout))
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
ok("and stays off", "talk = off" in open(work + "/config/texink/config").read())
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
print(f"terminal: {N[0]} ok, {N[1]} BAD")
sys.exit(bool(N[1]))
