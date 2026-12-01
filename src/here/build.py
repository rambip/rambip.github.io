"""Render pages from snapshots made with `marimo_website_api`.

`python -m here.build pages/*.py` runs the notebooks whose snapshot is
missing or stale, with `--export` so they can skip run buttons
(`"export" in mo.cli_args()`); `build_site` renders snapshots without
running anything.
"""

from __future__ import annotations

import base64
import html
import sys
from collections.abc import Mapping, Sequence
from html.parser import HTMLParser
from pathlib import Path
from typing import Protocol

import lzstring
import marimo_website_api.adapter as mw
from jinja2 import Template
from pygments import highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexers.python import PythonLexer

_LEXER = PythonLexer()
_FORMATTER = HtmlFormatter()
# Built from the marimo fork until the bundle is released.
ELEMENTS_BUNDLE = (
    Path(__file__).parents[2] / "vendor" / "marimo" / "marimo" / "_static" / "elements"
)


class Page(Protocol):
    path: Path
    url: str
    title: str
    python_content: str
    children: Sequence[Page]


def _pages(root: Page) -> list[Page]:
    """Return each page once, with children before their parents."""
    ordered: list[Page] = []
    visited: set[Path] = set()

    def visit(page: Page) -> None:
        path = page.path.resolve()
        if path in visited:
            return
        visited.add(path)
        for child in page.children:
            visit(child)
        ordered.append(page)

    visit(root)
    return ordered


class _SetAttributes(HTMLParser):
    """Copy HTML through, overriding attributes of the given tags."""

    def __init__(self, attributes: Mapping[str, Mapping[str, str]]) -> None:
        super().__init__(convert_charrefs=False)
        self.attributes = attributes
        self.parts: list[str] = []

    def _tag(self, tag: str, attrs: list[tuple[str, str | None]], end: str) -> None:
        merged = dict(attrs) | dict(self.attributes.get(tag, {}))
        rendered = "".join(
            f" {k}" if v is None else f' {k}="{html.escape(v)}"'
            for k, v in merged.items()
        )
        self.parts.append(f"<{tag}{rendered}{end}>")

    def handle_starttag(self, tag, attrs):
        self._tag(tag, attrs, "")

    def handle_startendtag(self, tag, attrs):
        self._tag(tag, attrs, " /")

    def handle_endtag(self, tag):
        self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        self.parts.append(data)

    def handle_entityref(self, name):
        self.parts.append(f"&{name};")

    def handle_charref(self, name):
        self.parts.append(f"&#{name};")

    def handle_comment(self, data):
        self.parts.append(f"<!--{data}-->")

    def handle_decl(self, decl):
        self.parts.append(f"<!{decl}>")


def set_attributes(source: str, attributes: Mapping[str, Mapping[str, str]]) -> str:
    parser = _SetAttributes(attributes)
    parser.feed(source)
    parser.close()
    return "".join(parser.parts)


def _render(
    page: Page,
    template: Template,
    store: mw.FolderStore,
    bundle: str,
    *,
    is_home: bool,
    nav: Sequence[tuple[str, str]],
    attributes: Mapping[str, Mapping[str, str]],
) -> str:
    snapshot = mw.load(page.path)
    assert not snapshot.stale, (
        f"{page.path} changed since its last run: run `python -m here.build {page.path}`"
    )
    # Setup cells show nothing in marimo; molab adds its own widget there.
    cells = [c for c in snapshot.cells if c.id != "setup"]
    content: list[tuple[str | None, str | None, str]] = []
    for cell in cells:
        code = None
        if not cell.config.get("hide_code") and not cell.config.get("disabled"):
            code = highlight(cell.code, _LEXER, _FORMATTER)
        # Errors (mostly `mo.stop`) are left out, as marimo's app view does.
        output = "".join(
            mw.output_html(o, store)
            for o in cell.outputs
            if "application/vnd.marimo+error" not in o.formats
        )
        output = output or None
        if output is not None:
            output = set_attributes(output, attributes)
        stdout = "".join(
            str(text)
            for o in cell.console
            if o.stream == "stdout"
            for text in o.formats.values()
        )
        content.append((code, output, stdout))
    outputs = [o for cell in cells for o in cell.outputs]
    models = mw.widget_models_html(mw.widget_models_used_by(snapshot, outputs), store)

    source = page.python_content
    return template.render(
        title=page.title,
        name=page.path.name,
        content=content,
        bundle=bundle,
        models=models,
        home_page_url="/index.html",
        is_home=is_home,
        nav=nav,
        current=f"/{page.url}",
        python_content_encoded=base64.b64encode(source.encode()).decode(),
        python_filename=page.path.name,
        python_content_for_marimo=lzstring.LZString.compressToEncodedURIComponent(
            source
        ),
    )


def build_site(
    root: Page,
    template: Template,
    dest: Path,
    *,
    nav: Sequence[tuple[str, str]] = (),
    attributes: Mapping[str, Mapping[str, str]] = {},
) -> list[Path]:
    """Write every page under `dest`, with assets and the elements bundle.

    `nav` is the `(label, url)` links shown on top of every page.
    """
    store = mw.FolderStore(dest / "assets" / "marimo", "/assets/marimo")
    bundle = mw.elements_bundle_html(store, ELEMENTS_BUNDLE)
    written = []
    for page in _pages(root):
        output = dest / page.url
        output.write_text(
            _render(
                page,
                template,
                store,
                bundle,
                is_home=page is root,
                nav=nav,
                attributes=attributes,
            )
        )
        written.append(output)
    return written


def refresh(notebook: Path) -> None:
    """Run `notebook` and save its snapshot, unless the saved one is current."""
    try:
        if not mw.load(notebook).stale:
            return
    except FileNotFoundError:
        pass
    print(f"running {notebook}", file=sys.stderr)
    mw.save(mw.run(notebook, args=["--export"]), notebook)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        refresh(Path(arg))
