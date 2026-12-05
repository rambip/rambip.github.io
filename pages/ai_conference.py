import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import marimo as mo

    from here import Embed

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "IA : où en sommes-nous ? — talk at Télécom Paris",
            url="ai/conference/index.html",
            label="talk",
            source=False,
        )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
# IA : où en sommes-nous ?

<div class="intro">
<figure>
<img src="/ai/conf-telecom-crop.jpg" alt="Antonin giving the talk in a lecture hall at Télécom Paris">
<figcaption>Sorry for the image quality.</figcaption>
</figure>
<div>
<p>A talk I gave at Télécom Paris on 23 September 2026
(<a href="https://luma.com/2q0n7c9p">event page</a>). About 40 people came.</p>
<p>The window to act on the trajectory of frontier AI is closing. The talk explains why: the human
brain is far from the limit of cognitive abilities, cognitive abilities give a lot of power,
misalignment emerges from optimization, and it is hard to detect.</p>
</div>
</div>

## Slides

<div class="slides">
<a href="/slides/ia-ou-en-sommes-nous.pdf#page=1"><img src="/ai/talk-slide-1.jpg" alt="Slide 1: IA : où en sommes-nous ?"></a>
<a href="/slides/ia-ou-en-sommes-nous.pdf#page=32"><img src="/ai/talk-slide-32.jpg" alt="Slide 32: Leçon amère (Bitter lesson)"></a>
<a href="/slides/ia-ou-en-sommes-nous.pdf#page=54"><img src="/ai/talk-slide-54.jpg" alt="Slide 54: Désalignement émergent"></a>
</div>

[All 75 slides (PDF, in French)](/slides/ia-ou-en-sommes-nous.pdf).
""")
    return


if __name__ == "__main__":
    app.run()
