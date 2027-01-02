"""The voice of ElevenLabs, with a stand-in in its place. No browser, no key and no network."""
import json, os, stat, urllib.request
from stage import Eleven, Stage

el = Eleven()
s = Stage({"one.tex": "One.\n"}, "one.tex", lambda t: setattr(t, "ELEVEN", el.url))
file = s.work + "/config/texadillo/elevenlabs.key"


def ask(**m):
    with urllib.request.urlopen(urllib.request.Request(s.url + "voice", json.dumps(m).encode()), timeout=30) as r:
        body = r.read()
        assert el.KEY.encode() not in body, "the page is never told the key"
        return r.headers["Content-Type"], body if r.headers["Content-Type"] == "audio/mpeg" else json.loads(body)


none = {"ok": True, "key": False, "list": [], "reader": None}
assert ask()[1] == none and not el.keys, "without a key nobody is asked"
assert ask(text="Hello.", voice="voiceSara1", lang="en")[1]["why"] == "No voice of ElevenLabs is chosen" and not el.keys

# a key that is not one, or does not work, is not kept
assert "does not look like a key" in ask(key="hello\r\nX: y")[1]["why"] and not el.keys
assert ask(key="sk_wrong_wrong_wrong")[1] == dict(none, ok=False, why="ElevenLabs: Invalid API key") and not os.path.exists(file)

# one that works: only the author can read it, and a voice that every account has is taken
os.umask(0)
r = ask(key=" " + el.KEY + "\n")[1]
assert r == {"ok": True, "key": True, "list": [["voiceMine1", "Ada, my own"], ["voiceSara1", "Sara"], ["voiceZoe02", "Zoe"]], "reader": ["voiceSara1", "Sara"]}, r
assert stat.S_IMODE(os.stat(file).st_mode) == 0o600 and open(file).read().strip() == el.KEY
assert not any(el.KEY in open(os.path.join(d, f), errors="replace").read() for d, _, l in os.walk(s.work) for f in l if os.path.join(d, f) != file), "the key is nowhere else"
with s.ed.page.more:
    told = json.dumps(s.ed.page.message("test", set()))
assert '"reader": ["voiceSara1", "Sara"]' in told and el.KEY not in told

kind, sound = ask(text="Dzie\u0144 dobry.", voice="voiceSara1", lang="pl")
assert kind == "audio/mpeg" and sound == el.sound
assert el.said == [{"text": "Dzie\u0144 dobry.", "model_id": "eleven_v4_turbo", "language_code": "pl", "voice": "voiceSara1"}], el.said
assert ask(text="Hello.", voice="../v1/user", lang="en")[1]["why"] == "No voice of ElevenLabs is chosen" and len(el.said) == 1
el.why["costly"] = "You have 3 credits left."
assert ask(text="A costly one.", voice="voiceSara1", lang="en")[1]["why"] == "ElevenLabs: You have 3 credits left"

# another voice, kept for the next time
assert ask(reader="voiceZoe02")[1]["reader"] == ["voiceZoe02", "Zoe"]
assert type(s.ed.page)(s.ed.cfg, lambda: None).reader == ["voiceZoe02", "Zoe"]

# sent elsewhere, the key does not go along
other = Eleven()
el.away, before = other.url + "/away", len(el.keys)
s.ed.page.voices = None
assert not ask()[1]["ok"] and len(el.keys) == before + 1 and other.keys == [None], other.keys
el.away = ""

# without a network one can still go back to the browser's voice, and take the key away
s.t.ELEVEN = "http://127.0.0.1:1"
assert ask()[1]["why"] == "ElevenLabs cannot be reached"
assert ask(reader="")[1]["reader"] is None
r = ask(key="")[1]
assert r == none and not os.path.exists(file), r
assert not s.fell
s.close()
print("voice: the key, the voices, the sound and what goes wrong ok")
