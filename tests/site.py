"""The public website in Chrome. Run with CHROME=/path/to/chrome-headless-shell."""
import json, mimetypes, os, tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from stage import Browser

INDEX = Path(__file__).resolve().parents[1] / "docs/index.html"
SITE = "https://mkarpowi.github.io/texadillo/"


def check_preview():
    # Link crawlers read the original markup before any scripts run.
    meta = {}

    class Head(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag == "meta":
                attrs = dict(attrs)
                for field, prefix in (("property", "og:"), ("name", "twitter:")):
                    key = attrs.get(field, "")
                    if key.startswith(prefix):
                        assert key not in meta and attrs.get("content", "").strip(), key
                        meta[key] = attrs["content"]

    Head().feed(INDEX.read_text(encoding="utf-8").partition("</head>")[0])
    assert meta["og:url"] == SITE
    assert b.js("document.querySelector('link[rel=canonical]').href") == SITE
    assert meta["twitter:card"] == "summary_large_image"
    for key in ("title", "description", "image:alt"):
        assert meta["og:" + key] and meta["twitter:" + key], key
    url = meta["og:image"]
    assert url.startswith(SITE) and url == meta["twitter:image"], url
    page = b.js("""JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)""")
    assert page["url"] == SITE and page["primaryImageOfPage"]["url"] == url
    assert meta["og:image:secure_url"] == url
    image = (INDEX.parent / unquote(urlsplit(url[len(SITE):]).path)).resolve()
    assert INDEX.parent in image.parents and image.is_file(), image
    assert meta["og:image:type"] == mimetypes.guess_type(image.name)[0], image
    assert (meta["og:image:width"], meta["og:image:height"]) == ("1200", "630")
    size = b.js("""(async () => {
        const image = new Image()
        image.src = %s
        await image.decode()
        return [image.naturalWidth, image.naturalHeight]
    })()""" % json.dumps(image.as_uri()))
    assert size == [1200, 630], size
    print("Open Graph, Twitter and structured data share a decoded 1200×630 image")


def check_phone_sizes():
    # Resize the same tab, as when unfolding a phone or rotating it.
    b.js("window.scrollTo(0,0)")
    for w, h in ((320, 740), (344, 882), (360, 780), (393, 852), (412, 915),
                 (430, 932), (640, 760), (673, 799), (756, 850), (768, 866), (802, 370)):
        b.screen(w, h, True)
        for scale in (100, 135, 200):
            b.js(f"document.body.style.webkitTextSizeAdjust = '{scale}%'")
            sizes = b.js("""(() => {
                const box = s => document.querySelector(s).getBoundingClientRect()
                const width = document.documentElement.clientWidth
                const brand = box('.masthead .brand img:last-child'), nav = box('nav')
                const image = box('.illustration'), heading = box('h1'), controls = box('.actions')
                return {
                    width,
                    content: document.body.scrollWidth,
                    clear: brand.right <= nav.left || brand.bottom <= nav.top,
                    sideBySide: image.left >= heading.right - 1,
                    buttons: controls.bottom,
                    art: image.bottom
                }
            })()""")
            case = w, h, scale, sizes
            assert sizes["content"] <= sizes["width"] <= w, case
            assert sizes["clear"], case
            assert sizes["sideBySide"] == (w >= 640), case
            if scale == 100:
                assert sizes["buttons"] <= h and sizes["art"] <= h, case
    b.js("document.body.style.removeProperty('-webkit-text-size-adjust')")
    print("phone, landscape and foldable layouts passed at 100%, 135% and 200% text")


def click(selector):
    b.js("document.querySelector(" + json.dumps(selector) + ").scrollIntoView({block:'center'})")
    b.tap(selector)


with tempfile.TemporaryDirectory(prefix="texadillo-site-") as work:
    b = Browser(os.environ["CHROME"], work)
    try:
        for width, height in ((390, 844), (1280, 800)):
            b.screen(width, height, width < 760)
            b.go(INDEX.as_uri())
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
                assert b.js("document.body.scrollWidth <= document.documentElement.clientWidth"), (width, system)
            assert b.js("document.querySelector('#android-steps').textContent.includes('lmodern')")
            assert b.js("[...document.querySelectorAll('a[href^=\"#\"]')].every(a => document.getElementById(a.hash.slice(1)))")
            assert not b.errors, b.errors
            print(f"site at {width}px: repeated FAQ links, tour, platform steps and anchors passed")
        check_preview()
        check_phone_sizes()
    finally:
        b.close()
