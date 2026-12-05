"""The previews shown when the mouse rests on a link to another site (a Substack article,
most often): its site, title, picture and first lines, read once from the page's OpenGraph tags
and kept in a JSON cache that is committed with the site, so that a build needs no network
(`--offline`). The page carries them in its links (data-preview-*), and tippy.js draws the card
in the browser (templates/previews.html)."""

import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from typing import TypedDict
from urllib.parse import urljoin, urlparse


class Preview(TypedDict, total=False):
    site: str
    title: str
    description: str
    image: str


FIELDS = ("site", "title", "description", "image")
LINK = re.compile(r'<a href="(https?://[^"]+)"')
# A link to a page of this site, whose preview the build makes.
LOCAL_LINK = re.compile(r'<a href="(/[^"#?]*)"')
# Links that get no preview: the videos (they are on the page already), local pages, and GitHub's
# searches (their preview is GitHub's home page).
SKIP = re.compile(
    r"^https?://(?:(?:[\w-]+\.)*(?:youtube\.com|youtu\.be|localhost)(?:[:/]|$)|github\.com/search)",
    re.I,
)
TIMEOUT = 6  # seconds
MAX_BYTES = 300_000  # the meta tags are in the page's head


class _MetaTags(HTMLParser):
    """The first value of each <meta> name or property, and the <title>."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: dict[str, str] = {}
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            if key and a.get("content") and key not in self.tags:
                self.tags[key] = a["content"].strip()
        self._in_title = tag == "title" and not self.title

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def parse(html: str, url: str) -> Preview:
    """A page's OpenGraph (or Twitter, or plain) site name, title, description and picture."""
    meta = _MetaTags()
    meta.feed(html)

    def pick(*keys: str) -> str | None:
        return next((meta.tags[k] for k in keys if meta.tags.get(k)), None)

    found = {
        "site": pick("og:site_name") or urlparse(url).hostname.removeprefix("www."),
        "title": pick("og:title", "twitter:title") or meta.title.strip(),
        "description": pick("og:description", "twitter:description", "description"),
        "image": (img := pick("og:image", "twitter:image")) and urljoin(url, img),
    }
    return Preview(**{k: v for k, v in found.items() if v})


def fetch(url: str) -> Preview | None:
    """The preview of the page at `url`, or None if it can't be read."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (link preview)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            if "html" not in res.headers.get("Content-Type", ""):
                return None
            charset = res.headers.get_content_charset() or "utf-8"
            return parse(res.read(MAX_BYTES).decode(charset, "replace"), url)
    except (OSError, ValueError):
        return None


class Previews:
    """The cache of previews, by URL (None: a page that couldn't be read, tried again next time)."""

    def __init__(self, path: Path, offline: bool = False) -> None:
        self.path = path
        self.offline = offline
        self.cache: dict[str, Preview | None] = (
            json.loads(path.read_text()) if path.exists() else {}
        )

    def annotate(self, html: str, local: dict[str, Preview] | None = None) -> str:
        """`html` with each link carrying its preview: for this site's pages, from `local` (by
        href); for other sites, from the cache, the links not seen before being read now (all at
        once), unless offline."""
        links = {unescape(m[1]) for m in LINK.finditer(html)}
        missing = sorted(
            u for u in links if not SKIP.match(u) and not self.cache.get(u)
        )
        if missing and not self.offline:
            with ThreadPoolExecutor(max_workers=8) as pool:
                self.cache.update(zip(missing, pool.map(fetch, missing), strict=True))
            self.save()

        def with_preview(m: re.Match[str], p: Preview | None) -> str:
            if not p or not p.get("title"):
                return m[0]
            data = "".join(
                f' data-preview-{k}="{escape(p[k])}"' for k in FIELDS if p.get(k)
            )
            return m[0] + data

        def local_href(m: re.Match[str]) -> str:
            return unescape(m[1]).removesuffix("index.html").rstrip("/") or "/"

        html = LINK.sub(lambda m: with_preview(m, self.cache.get(unescape(m[1]))), html)
        local = local or {}
        return LOCAL_LINK.sub(lambda m: with_preview(m, local.get(local_href(m))), html)

    def save(self) -> None:
        text = json.dumps(self.cache, indent=2, ensure_ascii=False, sort_keys=True)
        self.path.write_text(text + "\n")
