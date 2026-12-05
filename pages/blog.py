import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import journals
    import marimo as mo
    import minimal_design

    from here import Embed

    def children():
        # Newest first.
        return [
            minimal_design.page_().named("minimalism"),
            *reversed(journals.page_().children),
        ]

    def page_():
        return Embed(__file__, globals()["app"], "Blog", children(), label="blog")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Blog
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.md("\n".join(f"- [{p.title.lstrip('# ')}]({p.href})" for p in children()))
    return


if __name__ == "__main__":
    app.run()
