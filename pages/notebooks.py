import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    from pathlib import Path

    import distil
    import lambda_calc
    import marimo as mo
    import rubiks

    from here import Embed

    # Runs on molab (GPU): its committed export is rendered, never re-run here,
    # and a stale export fails the build.
    JACK = Embed(
        Path(__file__).parent.parent / "vendor/jack-sparse-row/notebook.py",
        None,
        "Jack Sparse-Row",
        label="jack",
        url="jack_sparse_row.html",
    )
    SKETCHY = Embed(
        Path(__file__).parent.parent / "vendor/sketchy-svg/notebooks/walkthrough.py",
        None,
        "Paper implementation: sketch to SVG",
        label="sketchy",
        url="sketchy.html",
    )
    # A course presentation, copied with its drawings and slides layout. It
    # needs igraph and wigglystuff, so its snapshot is made with the course's
    # own environment and only rendered here.
    SCALE_FREE = Embed(
        Path(__file__).parent / "intrinsic_scale_free/presentation.py",
        None,
        "Scale-free networks from intrinsic fitness",
        label="scale-free",
        url="intrinsic_scale_free.html",
    )

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "Notebooks",
            [
                JACK,
                lambda_calc.page_().named("lambda"),
                distil.page_().named("distil"),
                SKETCHY,
                rubiks.page_().named("rubiks"),
                SCALE_FREE,
            ],
            label="notebooks",
        )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Notebooks

    Interactive notebooks, written with [marimo](https://marimo.io).
    Two of them won prizes: on interpretability (Jack Sparse-Row) and on sketch
    vectorization.
    """)
    return


@app.cell
def _():
    JACK
    return


@app.cell
def _():
    lambda_calc.page_()
    return


@app.cell
def _():
    distil.page_()
    return


@app.cell
def _():
    SKETCHY
    return


@app.cell
def _():
    rubiks.page_()
    return


@app.cell
def _():
    SCALE_FREE
    return


if __name__ == "__main__":
    app.run()
