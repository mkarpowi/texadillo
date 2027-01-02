"""What the tests stand on: Texadillo with a made-up library and no terminal, and a real browser that is told what to do.
Nothing here touches the author's own settings, documents or browser."""
import atexit, base64, importlib.machinery, importlib.util, json, os, shutil, signal, socket, struct, subprocess, sys, tempfile, threading, time, urllib.request

sys.dont_write_bytecode = True
signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))  # cut off: what was started is still put away
HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.environ.get("TEXADILLO") or os.path.join(HERE, "..", "texadillo")


class Screen:
    """A terminal that nobody looks at."""
    def __init__(self):
        self.go, self.keys, self.rows = threading.Event(), [], []

    def key(self, timeout):
        if not self.keys:
            self.go.wait(min(timeout, .5))
        self.go.clear()
        k = self.keys.pop(0) if self.keys else None
        if k and k[0] == "leave":
            raise EOFError
        return k

    def wake(self):
        self.go.set()

    def press(self, *k):
        self.keys.append(k if len(k) == 2 else (k[0], None))
        self.go.set()

    def size(self):
        return 80, 30

    def paint(self, rows, cursor):
        self.rows = rows

    def wear(self, theme):
        pass

    def touch(self, on):
        pass


def program(work):
    """Texadillo itself, as a module, with a home of its own."""
    os.environ["XDG_CONFIG_HOME"], os.environ["XDG_STATE_HOME"] = work + "/config", work + "/state"
    loader = importlib.machinery.SourceFileLoader("texadillo", os.path.realpath(PROGRAM))
    t = importlib.util.module_from_spec(importlib.util.spec_from_loader("texadillo", loader))
    loader.exec_module(t)
    t.HOME = work
    t.open_url = lambda url: ""  # never the author's own browser
    t.open_pdf = lambda pdf: ""
    os.makedirs(work + "/config/texadillo", exist_ok=True)
    os.makedirs(work + "/state/texadillo", exist_ok=True)
    with open(work + "/config/texadillo/config", "w") as f:
        f.write(f"[texadillo]\nlibrary = {work}/library\nhide = secret\n")
    return t


class Stage:
    def __init__(self, files, first, before=None):
        self.work = os.path.realpath(tempfile.mkdtemp(prefix="texadillo-test-"))
        atexit.register(shutil.rmtree, self.work, True)
        for name, text in files.items():
            p = os.path.join(self.work, "library", name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        self.t = program(self.work)
        if before:
            before(self.t)
        self.screen = Screen()
        self.ed = self.t.Editor(self.t.Config(), self.screen)
        assert self.ed.open(self.path(first)), self.ed.msg
        self.t.signal = type("Quiet", (), {"signal": lambda *a: None, "SIGHUP": 1, "SIGTERM": 15})  # not in a thread, and not here
        self.fell = []
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        self.wait(lambda: self.ed.page and self.ed.page.state)
        self.url = self.ed.page.url

    def run(self):
        try:
            self.ed.run(True)
        except EOFError:
            pass
        except BaseException as e:
            self.fell.append(e)
            raise

    def path(self, name):
        return os.path.join(self.work, "library", name)

    def read(self, name):
        with open(self.path(name), encoding="utf-8") as f:
            return f.read()

    def text(self):
        return self.ed.buf.data().decode()

    def get(self, what):
        with urllib.request.urlopen(self.url + what, timeout=30) as r:
            return json.loads(r.read())

    def do(self, what, **m):
        body = json.dumps(dict(m, do=what, who=m.get("who", "test"))).encode()
        with urllib.request.urlopen(urllib.request.Request(self.url + "do", body), timeout=30) as r:
            return json.loads(r.read())

    @staticmethod
    def wait(f, secs=20, why=""):
        """Until it is so. Only time awake counts: a phone may stop everything for a minute and then go on."""
        last = time.time()
        while secs > 0:
            r = f()
            if r:
                return r
            time.sleep(.03)
            now = time.time()
            secs, last = secs - min(now - last, .25), now
        raise AssertionError(f"waited in vain {why}")

    def close(self):
        self.screen.press("leave")
        self.thread.join(5)
        shutil.rmtree(self.work, ignore_errors=True)


class Eleven:
    """In the place of ElevenLabs, on this computer: it knows one key, and keeps what it was asked."""
    KEY = "sk_" + "0123456789abcdef" * 3

    def __init__(self):
        import http.server, io, wave
        me, self.said, self.keys, self.why, self.away = self, [], [], {}, ""
        out = io.BytesIO()
        with wave.open(out, "wb") as w:  # a moment of silence
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(8000), w.writeframes(bytes(2 * 1600))
        self.sound = out.getvalue()

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def tell(self, code, body, kind="application/json"):
                self.send_response(code)
                if code == 302:
                    self.send_header("Location", me.away)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def refused(self, code, why):
                self.tell(code, json.dumps({"detail": {"status": "x", "message": why}}).encode())

            def known(self):
                me.keys.append(self.headers.get("xi-api-key"))
                if me.away and not self.path.startswith("/away"):
                    self.tell(302, b"")
                elif me.keys[-1] != me.KEY:
                    self.refused(401, "Invalid API key")
                else:
                    return True

            def do_GET(self):
                if self.known():
                    page = "next_page_token=two" in self.path
                    v = [("voiceZoe02", "Zoe", "premade")] if page else [("voiceMine1", "Ada, my own", "cloned"), ("voiceSara1", "Sara", "premade")]
                    self.tell(200, json.dumps({"voices": [{"voice_id": a, "name": b, "category": c} for a, b, c in v], "has_more": not page, "next_page_token": None if page else "two"}).encode())

            def do_POST(self):
                m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.known():
                    me.said.append(dict(m, voice=self.path.split("?")[0].rsplit("/", 1)[1]))
                    why = next((w for x, w in me.why.items() if x in m["text"]), "")
                    self.refused(402, why) if why else self.tell(200, me.sound, "audio/mpeg")
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()


class Browser:
    """Chrome, over its own debugging line."""
    def __init__(self, chrome, folder):
        self.p = subprocess.Popen([chrome, "--headless", "--no-sandbox", "--no-zygote", "--disable-gpu", "--in-process-gpu", "--disable-dev-shm-usage", "--disable-extensions", "--renderer-process-limit=1", "--no-first-run", "--window-size=1400,1200",
                                   "--user-data-dir=" + folder, "--remote-debugging-port=0", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, start_new_session=True)  # no sandbox: there is none in proot, and only texadillo's own page is opened
        atexit.register(self.close)
        for line in self.p.stderr:
            if "DevTools listening on" in line:
                port = int(line.split("ws://")[1].split("/")[0].split(":")[1])
                break
        threading.Thread(target=lambda: [None for _ in self.p.stderr], daemon=True).start()
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list") as r:
            at = [x for x in json.loads(r.read()) if x["type"] == "page"][0]["webSocketDebuggerUrl"].split(str(port), 1)[1]
        self.s = socket.create_connection(("127.0.0.1", port))
        self.s.sendall(f"GET {at} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        self.f, self.n, self.errors = self.s.makefile("rb"), 0, []
        while self.f.readline().strip():
            pass
        self("Page.enable"), self("Runtime.enable")

    def __call__(self, method, **params):
        self.n += 1
        data, mask = json.dumps({"id": self.n, "method": method, "params": params}).encode(), os.urandom(4)
        size = bytes([128 | len(data)]) if len(data) < 126 else b"\xfe" + struct.pack(">H", len(data)) if len(data) < 65536 else b"\xff" + struct.pack(">Q", len(data))
        self.s.sendall(b"\x81" + size + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(data)))
        while True:
            d = self.hear()
            if d.get("method") == "Runtime.exceptionThrown":
                x = d["params"]["exceptionDetails"]
                self.errors.append(x.get("exception", {}).get("description") or x["text"])
            if d.get("id") == self.n:
                if "error" in d:
                    raise AssertionError(f"{method}: {d['error']}")
                return d["result"]

    def hear(self):
        out = b""
        while True:
            a, b = self.f.read(2)
            n = b & 127
            n = struct.unpack(">H", self.f.read(2))[0] if n == 126 else struct.unpack(">Q", self.f.read(8))[0] if n == 127 else n
            out += self.f.read(n)
            if a & 128:
                return json.loads(out)

    def js(self, code):
        r = self("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True, userGesture=True)
        if "exceptionDetails" in r:
            raise AssertionError(r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"]["text"])
        return r["result"].get("value")

    def wait(self, code, secs=20):
        """Until this is so. While the page changes, what it asks about may not be there yet."""
        return Stage.wait(lambda: self.js("(function(){try{var v=(" + code + ");return v&&v.nodeType?true:v}catch(e){return null}})()"), secs, "for " + code)

    def screen(self, w, h, touch=False, dark=False):
        self("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=touch)
        self("Emulation.setTouchEmulationEnabled", enabled=touch)
        self("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark" if dark else "light"}])

    def go(self, url):
        self("Page.navigate", url=url)

    def at(self, sel):
        """The middle of an element, which must be what a finger would meet there."""
        return self.js("""(function(){var e=document.querySelector(%s);if(!e)return null;var r=e.getBoundingClientRect(),x=(r.left+r.right)/2,y=(r.top+r.bottom)/2,t=document.elementFromPoint(x,y);
          return {x:x,y:y,met:!!t&&(t===e||e.contains(t)),by:t&&(t.id||t.className||t.tagName)}})()""" % json.dumps(sel))

    def tap(self, sel, dx=0, dy=0):
        p = Stage.wait(lambda: self.at(sel), 10, "for " + sel)
        for _ in range(40):  # it may still be sliding in
            if p["met"]:
                break
            time.sleep(.05)
            p = self.at(sel)
        assert p["met"], f"{sel} is covered by {p['by']}"
        self.click(p["x"] + dx, p["y"] + dy)

    def click(self, x, y):
        for kind in ("mousePressed", "mouseReleased"):
            self("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", clickCount=1)

    def type(self, text):
        self("Input.insertText", text=text)

    def key(self, key, code=0, mods=0, text=None):
        """mods: 1 Alt, 2 Ctrl, 8 Shift."""
        code = code or {"Enter": 13, "Escape": 27, "Backspace": 8}.get(key) or (ord(key.upper()) if len(key) == 1 else 0)
        text = text or ("\r" if key == "Enter" and not mods & 3 else None)
        self("Input.dispatchKeyEvent", type="keyDown" if text else "rawKeyDown", key=key, windowsVirtualKeyCode=code, modifiers=mods, **({"text": text} if text else {}))
        self("Input.dispatchKeyEvent", type="keyUp", key=key, windowsVirtualKeyCode=code, modifiers=mods)

    def drag(self, x, y, dx, dy=0, steps=8):
        """One finger across the page."""
        self("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
        for i in range(1, steps + 1):
            self("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": x + dx * i / steps, "y": y + dy * i / steps}])
            time.sleep(.012)
        self("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])

    def shot(self, path):
        with open(path, "wb") as f:
            f.write(base64.b64decode(self("Page.captureScreenshot", format="png")["data"]))

    def close(self):
        """Chrome and all its helpers, which are a group of their own."""
        try:
            os.killpg(self.p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.p.wait()
