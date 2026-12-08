"""Render pages from snapshots made with `marimo_website_api`.

`python -m here.build pages/*.py` runs the notebooks whose snapshot is
missing or stale, with `--export` so they can skip run buttons
(`"export" in mo.cli_args()`); `build_site` renders snapshots without
running anything.
"""

from __future__ import annotations

import base64
import html
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

import lzstring
import marimo_website_api.adapter as mw
from jinja2 import Template
from marimo._ast.parse import parse_notebook
from pygments import highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexers.python import PythonLexer

from here.previews import Preview, Previews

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
    href: str
    label: str
    listed: bool
    links: Sequence[tuple[str, str]]
    python_content: str
    children: Sequence[Page]
    source: bool


# A link of the nav: (label, href, state, the links under it). The state is
# "page" for the page shown, "open" for its ancestors, "" for the others.
Node = tuple[str, str, str, list["Node"]]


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


def _table(element: mw.Element) -> str:
    """A `marimo-table` as a plain `<table>`.

    Searching, sorting and paging call Python, so on a static page marimo's
    table only shows the rows it was sent, behind controls that do nothing.
    """
    data = json.loads(element.attributes["data-data"])
    # Inline rows are a JSON string inside the JSON attribute.
    assert isinstance(data, str), f"table data is not inline: {data!r}"
    rows = json.loads(data)
    types = json.loads(element.attributes["data-field-types"])
    columns = [name for name, _ in types] if types else list(rows[0] if rows else [])

    def cell(tag: str, value) -> str:
        return f"<{tag}>{html.escape('' if value is None else str(value))}</{tag}>"

    head = "".join(cell("th", c) for c in columns)
    body = "".join(
        "<tr>" + "".join(cell("td", row.get(c)) for c in columns) + "</tr>"
        for row in rows
    )
    # A count, or "too_many" when marimo did not count.
    total = element.attributes.get("data-total-rows", str(len(rows)))
    caption = (
        f"<caption>{len(rows)} of {total} rows</caption>"
        if total != str(len(rows))
        else ""
    )
    return (
        f'<table class="marimo-table">{caption}'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    )


def _html(
    node: mw.Node,
    snapshot: mw.Snapshot,
    skipped: set[str] = set(),
    warned: bool = False,
) -> str:
    """`node` as HTML; `warned` when an enclosing element already has a
    warning. Cells in `skipped` are not shown, so they need no warning."""
    if isinstance(node, str):
        return node
    if node.tag == "marimo-table":
        return _table(node)
    # Without a kernel, changing an element re-runs nothing: say so next to
    # it, and link to the first cell that may be out of date. Elements of a
    # form or batch share the warning of the whole.
    affected = [] if warned else snapshot.cells_affected_by(node)
    affected = [c for c in affected if c.id not in skipped]
    start = "".join(f' {k}="{html.escape(v)}"' for k, v in node.attributes.items())
    children = "".join(
        _html(child, snapshot, skipped, warned or bool(affected))
        for child in node.children
    )
    element = f"<{node.tag}{start}>{children}</{node.tag}>"
    if not affected:
        return element
    count = f"{len(affected)} cell{'s' if len(affected) > 1 else ''}"
    return (
        f'<div class="may-not-run">{element}<p>Static page: changing this may not'
        f' update <a href="#cell-{affected[0].id}">{count} below</a>.</p></div>'
    )


def _parents(root: Page) -> dict[str, Page]:
    """Each page's parent, by url: the first page that lists it."""
    parents: dict[str, Page] = {}

    def visit(page: Page) -> None:
        for child in page.children:
            if child.url not in parents and child.url != root.url:
                parents[child.url] = page
                visit(child)

    visit(root)
    return parents


def _nav(page: Page, root: Page, parents: dict[str, Page]) -> list[Node]:
    """The tree of pages, open down to `page`: each ancestor shows its
    children, as does `page` itself."""
    chain = [page]
    while chain[-1].url in parents:
        chain.append(parents[chain[-1].url])
    on_path = {p.url for p in chain}

    def node(p: Page) -> Node:
        state = "page" if p.url == page.url else "open" if p.url in on_path else ""
        under: list[Node] = []
        if state:
            under = [node(c) for c in p.children if c.listed]
            under += [(label, href, "", []) for label, href in p.links]
        return (p.label, p.href, state, under)

    return [node(root)]


def _slide_kinds(path: Path, cells: Sequence[mw.Cell]) -> dict[str, str]:
    """The kind of each cell in the notebook's slides layout, if it has one:
    "slide" (the default), "fragment" (of the previous slide), "skip", ...

    The layout lists one entry per cell, in file order.
    """
    layout = parse_notebook(path.read_text()).app.options.get("layout_file")
    if not layout:
        return {}
    data = json.loads((path.parent / layout).read_text())
    if data["type"] != "slides":
        return {}
    entries = data["data"]["cells"]
    return {cell.id: e.get("type", "slide") for cell, e in zip(cells, entries)}


def _content(page: Page, store: mw.FolderStore):
    """The cells of `page` as (id, code, output, stdout), its widget models,
    and the class of each cell in a slides layout: "slide" for the cells that
    start one, "fragment" for those that add to it.

    Cells a slides layout skips are left out: they are not part of the talk.
    """
    snapshot = mw.load(page.path)
    assert not snapshot.stale, (
        f"{page.path} changed since its last run: run `python -m here.build {page.path}`"
    )
    kinds = _slide_kinds(page.path, snapshot.cells)
    skipped = {id for id, kind in kinds.items() if kind == "skip"}
    # Setup cells show nothing in marimo; molab adds its own widget there.
    cells = [c for c in snapshot.cells if c.id != "setup" and c.id not in skipped]
    content: list[tuple[str, str | None, str | None, str]] = []
    for cell in cells:
        code = None
        hidden = cell.config.get("hide_code") or cell.config.get("disabled")
        if not hidden and cell.code.strip():
            code = highlight(cell.code, _LEXER, _FORMATTER)
        # Errors (mostly `mo.stop`) are left out, as marimo's app view does.
        output = "".join(
            _html(node, snapshot, skipped)
            for o in cell.outputs
            if "application/vnd.marimo+error" not in o.formats
            for node in mw.output_nodes(o, store)
        )
        output = output or None
        stdout = "".join(
            str(text)
            for o in cell.console
            if o.stream == "stdout"
            for text in o.formats.values()
        )
        content.append((cell.id, code, output, stdout))
    outputs = [o for cell in cells for o in cell.outputs]
    models = mw.widget_models_html(mw.widget_models_used_by(snapshot, outputs), store)
    # A slide that shows nothing gets no separator.
    shown = {id for id, code, output, stdout in content if code or output or stdout}
    slides = {
        id: "fragment" if kinds[id] == "fragment" else "slide"
        for id in shown
        if kinds.get(id) in ("slide", "sub-slide", "fragment")
    }
    return content, models, slides


_PARAGRAPH = re.compile(r'<(?:p|span class="paragraph")>(.*?)</(?:p|span)>', re.S)
_IMAGE = re.compile(r'<img src="((?:/|https?://)[^"]+)"')


def _preview(page: Page, content) -> Preview:
    """The card of a link to `page`: its title, first paragraph and picture."""
    text = "".join(o for _, _, o, _ in content if o)
    preview = Preview(site="rambip.fr", title=page.title.lstrip("# "))
    for m in _PARAGRAPH.finditer(text):
        words = html.unescape(re.sub(r"<[^>]+>", "", m[1])).split()
        if words:
            description = " ".join(words)
            preview["description"] = description[:300]
            break
    if image := _IMAGE.search(text):
        preview["image"] = image[1]
    return preview


def _render(
    page: Page,
    template: Template,
    bundle: str,
    content,
    models: str,
    slides: dict[str, str],
    *,
    nav: list[Node],
) -> str:
    # The bundle is 3.5 MB: leave it out of pages that use no marimo element,
    # such as pages of plain markdown.
    uses_elements = models or any("<marimo-" in (o or "") for _, _, o, _ in content)
    source = page.python_content
    return template.render(
        title=page.title.lstrip("# "),
        name=page.path.name,
        content=content,
        slides=slides,
        bundle=bundle if uses_elements else "",
        models=models,
        nav=nav,
        source=page.source and page.children == (),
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
    previews: Previews | None = None,
) -> list[Path]:
    """Write every page under `dest`, with assets and the elements bundle.

    Each page shows the tree of pages down to it on top. `previews` adds a
    card to the links of its cells, to this site's pages or to others.
    """
    store = mw.FolderStore(dest / "assets" / "marimo", "/assets/marimo")
    bundle = mw.elements_bundle_html(store, ELEMENTS_BUNDLE)
    parents = _parents(root)
    pages = [(page, *_content(page, store)) for page in _pages(root)]
    internal = {page.href: _preview(page, content) for page, content, _, _ in pages}
    written = []
    for page, content, models, slides in pages:
        if previews:
            content = [
                (id, code, output and previews.annotate(output, internal), stdout)
                for id, code, output, stdout in content
            ]
        output = dest / page.url
        output.parent.mkdir(parents=True, exist_ok=True)
        nav = _nav(page, root, parents)
        output.write_text(
            _render(page, template, bundle, content, models, slides, nav=nav)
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
