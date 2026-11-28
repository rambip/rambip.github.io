import marimo

__generated_with = "0.19.9"
app = marimo.App(width="columns")


@app.function
def page_():
    from here import Embed

    return Embed(__file__, globals()["app"], "Paper implementation: sketch to SVG !")


@app.cell
async def _(path_onnx):
    from sketchy_svg import demo
    from importlib.util import find_spec
    if find_spec("js"):
        from skecthy_svg import patch_onnx
        await path_onnx()
    return (demo,)


@app.cell
async def _(demo):
    await demo.show_example("https://raw.githubusercontent.com/rambip/sketch-vectorization/refs/heads/main/data/sketches/dress.png")
    return


if __name__ == "__main__":
    app.run()
