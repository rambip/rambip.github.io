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
import sys
from collections.abc import Sequence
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


def _html(node: mw.Node, snapshot: mw.Snapshot, warned: bool = False) -> str:
    """`node` as HTML; `warned` when an enclosing element already has a warning."""
    if isinstance(node, str):
        return node
    if node.tag == "marimo-table":
        return _table(node)
    # Without a kernel, changing an element re-runs nothing: say so next to
    # it, and link to the first cell that may be out of date. Elements of a
    # form or batch share the warning of the whole.
    affected = [] if warned else snapshot.cells_affected_by(node)
    start = "".join(f' {k}="{html.escape(v)}"' for k, v in node.attributes.items())
    children = "".join(
        _html(child, snapshot, warned or bool(affected)) for child in node.children
    )
    element = f"<{node.tag}{start}>{children}</{node.tag}>"
    if not affected:
        return element
    count = f"{len(affected)} cell{'s' if len(affected) > 1 else ''}"
    return (
        f'<div class="may-not-run">{element}<p>Static page: changing this may not'
        f' update <a href="#cell-{affected[0].id}">{count} below</a>.</p></div>'
    )


def _render(
    page: Page,
    template: Template,
    store: mw.FolderStore,
    bundle: str,
    *,
    is_home: bool,
    nav: Sequence[tuple[str, str]],
) -> str:
    snapshot = mw.load(page.path)
    assert not snapshot.stale, (
        f"{page.path} changed since its last run: run `python -m here.build {page.path}`"
    )
    # Setup cells show nothing in marimo; molab adds its own widget there.
    cells = [c for c in snapshot.cells if c.id != "setup"]
    content: list[tuple[str, str | None, str | None, str]] = []
    for cell in cells:
        code = None
        if not cell.config.get("hide_code") and not cell.config.get("disabled"):
            code = highlight(cell.code, _LEXER, _FORMATTER)
        # Errors (mostly `mo.stop`) are left out, as marimo's app view does.
        output = "".join(
            _html(node, snapshot)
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
