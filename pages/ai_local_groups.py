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
            "PauseIA’s local groups",
            url="ai/local-groups/index.html",
            label="local groups",
            source=False,
        )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
# PauseIA's local groups

From August to November 2026, I led the local initiatives team of [PauseIA](https://pauseia.fr), the French branch of PauseAI. 

I organized the PauseAI action week in Paris, Grenoble, Clermont-Ferrand, Périgueux, Toulouse, Lille and Bordeaux.

<div class="frame-crop"><iframe src="https://pauseia.fr/fr/groupes-locaux" title="PauseIA's local groups, on pauseia.fr" loading="lazy"></iframe></div>

[PauseIA's local groups page](https://pauseia.fr/fr/groupes-locaux).

[17 articles](https://pauseia.fr/fr/perte-de-controle#presse) appeared in the media.


In October 2026, I presented the campaign to the local groups: what we do, how a campaign,
a workshop or a flyering session is organized, how the team supports the groups' autonomy, and
the tools we work with.

## Slides

<div class="embed"><iframe src="https://docs.google.com/presentation/d/1WfFY0LKg2ZRtnZ4eqQN31nBU0RjsF38w2vOoLVK8kFE/embed?start=false&amp;loop=false" title="Slides: PauseIA's local groups" allowfullscreen></iframe></div>

[Open the slides in Google Slides](https://docs.google.com/presentation/d/1WfFY0LKg2ZRtnZ4eqQN31nBU0RjsF38w2vOoLVK8kFE/edit?usp=sharing), or [download them as a PDF](/slides/pauseia-groupes-locaux.pdf).

[Watch the presentation on YouTube](https://www.youtube.com/watch?v=eZKJqJhNxK8) (in French).
""")
    return


if __name__ == "__main__":
    app.run()
