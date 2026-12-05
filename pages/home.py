import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import os
    from pathlib import Path

    import academic
    import ai_about
    import blog
    import digestion
    import marimo as mo
    import notebooks
    from jinja2 import Environment, FileSystemLoader

    from here import PATH_MARKUP, Embed
    from here.build import build_site
    from here.previews import Previews

    ROOT = Path(__file__).parent.parent

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "Antonin Peronnet (rambip)",
            [
                notebooks.page_(),
                ai_about.page_(),
                blog.page_(),
                academic.page_().hidden(),
                digestion.page_().hidden(),
            ],
            url="index.html",
            label="rambip",
            links=[
                ("github", "https://github.com/rambip"),
                ("linkedin", "https://www.linkedin.com/in/antonin-peronnet/"),
            ],
        )

    def generate_website():
        """Build the static site from `marimo export session` snapshots. Only
        reachable via `uv run pages/home.py`: marimo never runs the
        `__main__` guard, so this can't recurse into itself."""
        dest = ROOT / "web"
        dest.mkdir(exist_ok=True)
        template = Environment(loader=FileSystemLoader(PATH_MARKUP)).get_template(
            "template.jinja"
        )
        # CI uses the committed previews: a new link's preview is fetched by
        # a local build, which then commits `link-previews.json`.
        previews = Previews(ROOT / "link-previews.json", offline="CI" in os.environ)
        written = build_site(page_(), template, dest, previews=previews)
        print(f"wrote {len(written)} pages")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Antonin Peronnet

    Hi, I'm Antonin, aka @rambip.

    - [Notebooks](/notebooks.py.html): interactive notebooks, two of them prize-winning
    - [AI](/ai): my work on AI safety and outreach
    - [Blog](/blog.py.html)

    Elsewhere: [GitHub](https://github.com/rambip), [LinkedIn](https://www.linkedin.com/in/antonin-peronnet/).
    """)
    return


if __name__ == "__main__":
    generate_website()
