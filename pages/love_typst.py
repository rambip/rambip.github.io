import marimo

__generated_with = "0.19.4"
app = marimo.App(width="medium")

with app.setup:
    # Initialization code that runs before all other cells
    import marimo as mo
    import typst as typst_lib


@app.function(hide_code=True)
def page_():
    from here import Embed

    return Embed(__file__, globals()["app"], "The greatest markup language")


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    I 💖 [typst](https://typst.app/)
    """)
    return


@app.cell
def _():
    header = """
    #set page(width: auto, height: auto, margin: 10pt)
    #set text(size: 20pt)
    """

    def typst_math(input):
        source = (header + input).encode("utf-8")
        svg = typst_lib.compile(source, format="svg")
        return mo.Html(svg.decode("utf-8"))
    return (typst_math,)


@app.cell
def _(typst_math):
    typst_math("$(oo -> oo) / (1 eq 1)$")
    return


if __name__ == "__main__":
    app.run()
