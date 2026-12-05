import datetime
import os
import shutil
from io import StringIO
from pathlib import Path
from typing import Sequence

import marimo
import polars as pl
from dotenv import load_dotenv
from marimo._runtime.watch._file import FileState

load_dotenv()
PATH_PAGES = Path(__file__).parent.parent.parent / "pages"
PATH_ASSETS = Path(__file__).parent.parent.parent / "assets"
PATH_MARKUP = Path(__file__).parent.parent.parent / "markup"
if "PROJECT_DIR" in os.environ:
    PROJECTS = Path(os.environ["PROJECT_DIR"])
else:
    PROJECTS = None


def compute_age(birth_date) -> int:
    today = datetime.date.today()
    years = today.year - birth_date.year
    if today.month < birth_date.month or (
        today.month == birth_date.month and today.day < birth_date.day
    ):
        years -= 1
    return years


def me():
    birth_date = datetime.date(2003, 8, 18)
    age = compute_age(birth_date)
    name = "Antonin"
    alias = "rambip"
    mail = "antonin.peronnet@telecom-paris.fr"
    return pl.DataFrame([{"age": age, "name": name, "alias": alias, "mail": mail}])


class Embed:
    """A page's declaration of its own place in the site: title, url, children.

    This is purely an authoring-time object (satisfies `marimo_pages.Embeddable`).
    It carries no execution or rendering logic — building and converting the
    site from a tree of `Embed`s is `marimo_pages`'s job, not this class's.
    """

    def __init__(
        self,
        path,
        app: marimo.App,
        title: str,
        children: Sequence["Embed"] = [],
        url=None,
        include: Sequence[FileState] = [],
        source: bool = True,
        label: str | None = None,
        listed: bool = True,
        links: Sequence[tuple[str, str]] = (),
    ):
        # `source`: offer the notebook for download / "open in marimo".
        # `label`: its name in the nav (by default, its title); `listed`:
        # whether it is in the nav; `links`: other links beside its children.
        self.source = source
        self.label = label or title.lstrip("# ") or Path(path).stem
        self.listed = listed
        self.links = tuple(links)
        self.path = Path(path)
        self.app = app
        self.children = tuple(children)
        self.url = f"{self.path.name}.html" if url is None else url
        self.title = title
        self.python_content = self._seeded_source(include)

    def _seeded_source(self, include: Sequence[FileState]) -> str:
        """Source text for the portable/"open in marimo" copy of this notebook.

        Rewrites the setup cell so that, if this file is exported and run
        standalone (without the rest of this repo checked out), it first
        recreates any `include`d markup files it depends on. Not used for
        this repo's own build, which reads `include`d files directly off disk.
        """
        seed_code = StringIO()
        seed_code.write(
            "with app.setup(hide_code=True):\n    from pathlib import Path as _Path\n"
        )
        for i, f in enumerate(include):
            markup_path = str(f._value)
            content = f.read_text()
            seed_code.write(
                f"    _included_file_to_generate_{i} = _Path({repr(markup_path)})\n"
                f"    if not _included_file_to_generate_{i}.exists():\n"
                f"        _included_file_to_generate_{i}.parent.mkdir(exist_ok=True, parents=True)\n"
                f"        with open(_included_file_to_generate_{i}, 'w') as f:\n"
                f"            f.write({repr(content)})\n"
                "\n"
            )
        source = self.path.read_text()
        return source.replace("with app.setup(hide_code=True):", seed_code.getvalue())

    def named(self, label: str) -> "Embed":
        """This page, called `label` in the nav."""
        self.label = label
        return self

    def hidden(self) -> "Embed":
        """This page, built but left out of the nav."""
        self.listed = False
        return self

    @property
    def href(self) -> str:
        """The page's link: `ai/index.html` is `/ai`."""
        return "/" + self.url.removesuffix("index.html").rstrip("/")

    def _repr_html_(self):
        return f'<a href="{self.href}">{self.title}</a>'


def asset(relative_path: str):
    target_path: Path = PATH_ASSETS / relative_path
    if not target_path.exists():
        if PROJECTS is None:
            return marimo.Html('<span style="color:orange">Can\'t access assets</span>')
        else:
            target_path.parent.mkdir(exist_ok=True)
            shutil.copy(PROJECTS / relative_path, target_path)
    extension = relative_path.split(".")[-1]
    assert extension == "pdf"
    if marimo.running_in_notebook():
        return marimo.pdf(target_path)
    return marimo.Html(f"<iframe src=/assets/{relative_path}></iframe>")
