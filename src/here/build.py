"""Render pages from the session snapshots written by `marimo export session`."""

from __future__ import annotations

import base64
import html
import json
import shutil
from collections.abc import Mapping, Sequence
from html.parser import HTMLParser
from pathlib import Path
from typing import Protocol

import lzstring
import marimo
from jinja2 import Template
from pygments import highlight
from pygments.formatters.html import HtmlFormatter
from pygments.lexers.python import PythonLexer

_LEXER = PythonLexer()
_FORMATTER = HtmlFormatter()
_OUTPUT_MIMETYPES = ("text/html", "text/markdown")
# Built by `pnpm build:elements`; not a public marimo path yet.
MARIMO_ELEMENTS = Path(marimo.__file__).parent / "_static" / "elements"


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


def _output_html(cell: marimo.snapshot.Cell) -> str | None:
    for output in cell.outputs:
        if output["type"] != "data":
            continue
        for mimetype in _OUTPUT_MIMETYPES:
            if value := output["data"].get(mimetype):
                return str(value)
    return None


def _model_scripts(notebook: marimo.snapshot.Notebook, outputs: str, dest: Path) -> str:
    """Embed the widget models `outputs` use, copying their files to `dest`.

    Widgets reference child models (e.g. a layout) as `IPY_MODEL_<id>`
    in their state, so the references are followed.
    """
    models = notebook.models
    pending = [i for i in models if i in outputs]
    used: dict[str, str] = {}
    while pending:
        model_id = pending.pop()
        if model_id in used:
            continue
        state = json.dumps(models[model_id]["state"])
        used[model_id] = state
        pending += [i for i in models if i in state]

    def publish(name: str) -> str:
        # Saved files are named by content hash, so they can share a folder.
        target = dest / "assets" / "widgets" / Path(name).name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(notebook.snapshot_path.parent / name, target)
        return f"/assets/widgets/{target.name}"

    scripts = []
    for model_id in used:
        model = dict(models[model_id])
        model["buffers"] = [publish(b) for b in model["buffers"]]
        if (spec := model["esm_spec"]) and "://" not in spec["url"]:
            model["esm_spec"] = spec | {"url": publish(spec["url"])}
        body = json.dumps(model).replace("</", "<\\/")
        scripts.append(
            '<script type="application/vnd.marimo.model+json" '
            f'data-model-id="{model_id}">{body}</script>'
        )
    return "".join(scripts)


def _render(
    page: Page,
    template: Template,
    dest: Path,
    *,
    is_home: bool,
    attributes: Mapping[str, Mapping[str, str]],
) -> str:
    notebook = marimo.snapshot.load(page.path)
    assert not notebook.stale, (
        f"{page.path} changed since its last export: "
        f"run `marimo export session {page.path}`"
    )
    content: list[tuple[str | None, str | None, str]] = []
    for cell in notebook.cells:
        code = None
        if not cell.config.hide_code and not cell.config.disabled:
            code = highlight(cell.code, _LEXER, _FORMATTER)
        output = _output_html(cell)
        if output is not None:
            output = set_attributes(output, attributes)
        stdout = "".join(
            item["text"]
            for item in cell.console
            if item["type"] == "stream" and item["name"] == "stdout"
        )
        content.append((code, output, stdout))
    models = _model_scripts(notebook, "".join(o for _, o, _ in content if o), dest)

    source = page.python_content
    return template.render(
        title=page.title,
        name=page.path.name,
        content=content,
        models=models,
        home_page_url="/index.html",
        is_home=is_home,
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
    attributes: Mapping[str, Mapping[str, str]] = {},
) -> list[Path]:
    """Write every page under `dest`, plus marimo's elements bundle."""
    shutil.copytree(MARIMO_ELEMENTS, dest / "assets" / "marimo", dirs_exist_ok=True)
    written = []
    for page in _pages(root):
        output = dest / page.url
        output.write_text(
            _render(page, template, dest, is_home=page is root, attributes=attributes)
        )
        written.append(output)
    return written
