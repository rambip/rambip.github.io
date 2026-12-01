import marimo

__generated_with = "0.19.9"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    from pathlib import Path

    import academic
    import ascii
    import digestion
    import distil
    import journals
    import lambda_calc
    import love_typst
    import marimo as mo
    import media_test
    import minimal_design
    import rubiks
    import sketchy
    from jinja2 import Environment, FileSystemLoader

    from here import PATH_MARKUP, Embed
    from here.build import build_site

    # Runs on molab (GPU): its committed export is rendered, never re-run here,
    # and a stale export fails the build.
    JACK = Embed(
        Path(__file__).parent.parent / "vendor/jack-sparse-row/notebook.py",
        None,
        "Jack Sparse-Row",
        url="jack_sparse_row.html",
    )

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "Rambip's website",
            [
                ascii.page_(),
                rubiks.page_(),
                love_typst.page_(),
                journals.page_(),
                minimal_design.page_(),
                academic.page_(),
                lambda_calc.page_(),
                digestion.page_(),
                distil.page_(),
                sketchy.page_(),
                media_test.page_(),
                JACK,
            ],
            url="index.html",
        )

    def generate_website():
        """Build the static site from `marimo export session` snapshots. Only
        reachable via `uv run pages/home.py`: marimo never runs the
        `__main__` guard, so this can't recurse into itself."""
        dest = Path(__file__).parent.parent / "web"
        dest.mkdir(exist_ok=True)
        template = Environment(loader=FileSystemLoader(PATH_MARKUP)).get_template(
            "template.jinja"
        )
        no_table_tools = {
            f"data-{name}": "false"
            for name in ("show-search", "show-download", "show-column-explorer")
        }
        root = page_()
        labels = {
            "ascii.py": "ascii",
            "rubiks.py": "rubiks",
            "love_typst.py": "typst",
            "journals.py": "blog",
            "minimal_design.py": "minimalism",
            "academic.py": "work",
            "lambda_calc.py": "lambda",
            "digestion.py": "digestion",
            "distil.py": "distil",
            "sketchy.py": "sketchy",
            "media_test.py": "media",
            "notebook.py": "jack",
        }
        nav = [(labels[page.path.name], f"/{page.url}") for page in root.children]
        written = build_site(
            root,
            template,
            dest,
            nav=nav,
            attributes={"marimo-table": no_table_tools},
        )
        print(f"wrote {len(written)} pages")

@app.cell
def _():
    from here import me

    return (me,)


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Antonin's Website

    Hey ! It's me, Antonin @rambip

    As you probably notice, this is not a very usual website. But I bet you will love it !
    """)
    return


@app.cell
def _(me):
    rambip = me()
    rambip
    return


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    ## The stuff
    """)
    return


@app.cell
def _():
    journals.page_()
    return


@app.cell
def _():
    rubiks.page_()
    return


@app.cell
def _():
    ascii.page_()
    return


@app.cell
def _():
    lambda_calc.page_()
    return


@app.cell
def _():
    love_typst.page_()
    return


@app.cell
def _():
    academic.page_()
    return


@app.cell
def _():
    minimal_design.page_()
    return


@app.cell
def _():
    media_test.page_()
    return


@app.cell
def _():
    distil.page_()
    return


if __name__ == "__main__":
    generate_website()
