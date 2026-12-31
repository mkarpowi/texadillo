"""The public website in Chrome. Run with CHROME=/path/to/chrome-headless-shell."""
import json, os, tempfile
from pathlib import Path
from stage import Browser


def click(selector):
    b.js("document.querySelector(" + json.dumps(selector) + ").scrollIntoView({block:'center'})")
    b.tap(selector)


with tempfile.TemporaryDirectory(prefix="texadillo-site-") as work:
    b = Browser(os.environ["CHROME"], work)
    try:
        for width, height in ((390, 844), (1280, 800)):
            b.screen(width, height, width < 760)
            b.go((Path(__file__).resolve().parents[1] / "docs/index.html").as_uri())
            b.wait("document.readyState === 'complete' && document.querySelector('.tour figure button')")
            b.js("document.fonts.ready.then(() => true)")
            link = '.selector a[href="#sent"]'
            b.js("document.querySelector(" + json.dumps(link) + ").closest('details').open = true")
            for attempt in range(3):
                if attempt == 2:
                    b.js("document.querySelector(" + json.dumps(link) + ").closest('details').querySelector('figure button').click()")
                    b.wait("document.querySelector('#gallery').open")
                    click('#gallery .zoom')
                    click('#gallery a[href="#sent"]')
                else:
                    click(link)
                b.wait("location.hash === '#sent' && document.querySelector('#sent').open && !document.querySelector('#gallery').open")
                b.wait("document.querySelector('#sent summary').getBoundingClientRect().top < innerHeight")
                click('#sent summary')
                b.wait("!document.querySelector('#sent').open")
            for system in ("ubuntu", "android"):
                click('label[for="' + system + '"]')
                b.wait(f"document.getElementById('{system}-steps').offsetWidth > 0")
                assert b.js("document.body.scrollWidth <= innerWidth"), (width, system)
            assert b.js("document.querySelector('#android-steps').textContent.includes('lmodern')")
            assert b.js("[...document.querySelectorAll('a[href^=\"#\"]')].every(a => document.getElementById(a.hash.slice(1)))")
            assert not b.errors, b.errors
            print(f"site at {width}px: repeated FAQ links, tour, platform steps and anchors passed")
    finally:
        b.close()
