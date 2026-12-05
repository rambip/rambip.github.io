import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import ai_conference
    import ai_local_groups
    import marimo as mo

    from here import Embed

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "Antonin Peronnet — AI safety",
            [ai_conference.page_(), ai_local_groups.page_()],
            url="ai/index.html",
            label="ai",
            links=[("CV", "/ai/cv-ai-safety.pdf")],
            source=False,
        )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
# Antonin Peronnet @rambip ([Linkedin](https://www.linkedin.com/in/antonin-peronnet/), [CV](/ai/cv-ai-safety.pdf) ).

**You should hire or fund me to work on AI safety and outreach.** Here is why.

## 1. I'm AGI-pilled and motivated

I started worrying about AI risks in 2020. For a long time I was frustrated not to be in the right environment to contribute, so I set out to change that.

- I co-founded [PIAF](https://piaf-saclay.org/), a student association dedicated to outreach on AI risks. We organized [4 conferences](https://piaf-saclay.org/evenements-passes.html).
- I volunteered 300 hours at PauseIA between August and November 2026: flyering, and managing local initiatives.
- I did the BlueDot Impact strategy course, and I read AI safety content about 10 hours a week.
- I initiated [the Paris-Saclay call to regulate frontier AI](https://encadrer-ia-frontiere.fr/). We got 200 signatures in 3 days, and we plan to get university directors to sign.

## 2. I'm a strong community builder

- I gave [a talk in front of 40 people at my university](/ai/conference).
- I led PauseIA's [local groups team](/ai/local-groups) and presented our campaign to the groups.
- I was a member of [Aster](https://forumaster.fr/), a career fair oriented towards beneficial impact. We reached out to thousands of companies.
- I know how to build clean websites: [my PauseIA page](https://pauseia.rambip.fr/), [the Paris-Saclay call website](https://encadrer-ia-frontiere.fr/).
- I led a reading group on AI safety, explaining one topic to the audience every month (watermarking, oversight, data poisoning, emergent misalignment, self-awareness).

## 3. I know the research and software development ecosystems

- A 6-month internship at CEA: explainable AI for audio models, in the AI robustness and safety team (SAEs, attribution methods).
- A 6-month internship at Open Source Politics: building software for participatory democracy.
- I took part in an [Apart Research hackathon on software verification](https://github.com/rambip/rafty/blob/main/README.md).
- I have written prize-winning ML notebooks: [one on interpretability](/jack_sparse_row.html) and [one on sketch vectorization](/sketchy.html).
- I have opened [400 GitHub issues](https://github.com/search?q=is%3Aissue+author%3Arambip&type=issues) over the years.

## 4. I make good stuff

- [A clip for laypeople about AI incidents, in 8 languages](https://nouvellemachine.com/song).
- [A hackathon project on AI for radiology](https://github.com/puushtab/radio-gaga): our team was in the top 10%.
- A tool to analyze answers to open questions in surveys.
""")
    return


if __name__ == "__main__":
    app.run()
