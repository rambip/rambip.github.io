import marimo

__generated_with = "0.23.14"
app = marimo.App(width="medium")

with app.setup(hide_code=True):
    import base64
    import gzip
    import json
    import os
    import re
    import time
    from concurrent.futures import ThreadPoolExecutor

    import altair as alt
    import marimo as mo
    import numpy as np
    import polars as pl
    import requests
    from sklearn import cluster, decomposition, manifold

    from here import Embed

    def page_():
        return Embed(
            __file__,
            globals()["app"],
            "Mapping public opinion with embeddings",
        )

    DATA_PAYLOAD = (
        "H4sIAAAAAAAC/+y97Y4jV5Il+CqsAhopYZmR35lSz4/crJRaiq6UUlBmSavZBhZO0hn0CtKd5e6MEGuxQD/G7u8B9kHmUfpJ1s4x"
        "s3uv051OZkTOj+ktYHqqKjLC/fr9sGt27Nix//3//GNWNrd5/X8Uiz/+8+PpH9tqW8z/+M9//Jj9Xkzm1bra1X+Un+a/t/LDX6vd"
        "ejFpV0UzydZNNdnkWSn/M2sn27q4ydp8sirqfDLP6kb+Fr9bVu1klk9m62x+/XryUP92U1yt+ONM/q6arfPNZFnV3WdUt2UuT7ld"
        "VZP5rq7zsl3vJ6vsBn/Ep01u8lUxX+cXf/y/psc+4ht5Yl5Prsvqdp0vrvJJmzdt/Jw/h59Xy0ld7eRfH13n+8m6mmdtUZXylTKS"
        "Qt6+zm+ysp3cFu1q0sjnltmNfEre5JNFtm96Q3gSh/D27cdfJkXpo23i2/kvzYrTJHOxycpF1lb1nnPhvz5pK07Uel3d5gv8r2qb"
        "15gleeZvVX092ZXyaw1GU+cPZMSTq6paTOo8a6qS099WY+P7RV80yWQW1sWmaJMRXmK5ymtdYfyCrB1fVmy2Vd1iRuSfykm+KZqG"
        "8yXzlK8n8iUyS8u83T/aZEXZ5mVWznP9x+lktmt1tHjcIl8WZdHmsriZ7Jtdk61lGPLOWd7e5jl2V74ZG/+7/Cqb7yc1tlTDqct/"
        "L5q2KK/kOfO8bGTW+nP/9PlkU5XtSjaYz/+2zpcys7IbR972EV+zkH1QLqrbzkzpc5a5fD4+fVIsMfS9npNVtphwuTEzt/h02fey"
        "jvLVYZC+nj558m+yJWTWF/zRNqtbbNNMlna7azHOSVVfZWXRcK+OzdHgWf64kkWX04F1laFgtyyqvCkftDwvGP1kUSxlTnIsnq/H"
        "So5eKd8lZ7wu5G8bHV16dH26p/ynTdW0PMZDT11UeN8cx+whN4ZM26aS/xU/Es/42y5bF+0+ngr8cMHDrWf0pmjkV2TKFlz7uRik"
        "vNrKX98Wa9mPs6aqZ7qNi1L2yIZTNqlgHNpik59zQNZ42z45vtVGttCkwepx3+mO59DaWp4lKybfuJcPw49mlZiOXSMvnFflsljw"
        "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"
        "LZzLuUGYnTM8c4vkxiYj1z95pvwDuxfRIabWGLve06KhzpA1QYe/P4/fBacTuZFMMdpuG+JgCOKXpQzO0FHl6Ysu5nPiDjWPhnxu"
        "R3CqwVl3a3VCOmv8VH1KlXgS9UXIAf0d/Ibx/c0JCCpHC3UQK+OnP3282a5cjXG+55mJeoz6g1mFvj2zvRboNBdaWJTKTMEDMIhP"
        "6bra5FGKiotSi0nVRTjQbxEuuU7PsqqPVPNo77Gk/6lS/q9KbHKj2G9hYlyujy4Har45dMEEkGEoYvlZr6XmJseeLppNR1BHdduQ"
        "Vyclt508EIQlp8Dag7T7SXFY4wuLCwU1wa1kKUG5XcdGLR+d0+ujcI+pM5neXwFkcZae4OZEYZeU2UvmpTVRCQ5IO3WKbkc+CP8/"
        "uXfaxxiS6vkkdMqcB3CqQBgoItYam8RolijuCI6A2JuvLYzQ/zZQTtUZ6LF7LSEbNg/GnzB0PZkLOfqHR/GfKiVdKHuKU3EA7I0+"
        "/ET48T1KW5puX9fKom7CucRCD5tiTl5P3jQdgk2/T2ZnFJ+h8Tb3gmuRBm94QB8tM26u5/eWnZRd134KT0YPyAPICW1dRaWo57sN"
        "vHwZ6gO82ZBXhPTKQZt63SXYpFVtjrajko40Fa0NMiPFE3o1eWzRceKd5qegl4dchvso5Xfh0ljwjLPDAIYVHznguIUqLgJmV8Gb"
        "a3V1QzsXcFPKEwf4fgmhQGt4IKq43fyOqYdFbqgxxWK7YBpQbFDQGwDvHWrzpikjWEDU/Jmk0JYd5Ll5Dx74I1KHqBFUR6Ao/fLS"
        "rcR2bxcXF55dAIwgrKyNVqwlLzxhTs69Vd8QQbHIVt5V5w/pQvSe/vTx/a2qMYE2MqTNTjtGPns5+qZjZvGbbKYMnPG/PncW3nb3"
        "8LLiTUj0PG9Cfil07NNmfMRxUtt0NM319BxmeZqGb2J3MqGqiCSepapVq4chw96ZuKTl9l95VqkuxDvkRGbNalaxoDXbjD5pLCb+"
        "OQmr4r8DPnMcIJs4F2upVKrUKx1979kL+WM/y/D0VGXqn5xvTjxHq0mNcK7t+i4Mz1XTysPryHQV4jcW4KNNHSjnF6OjOK0eRRc+"
        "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"
        "F40XDIxQ/U9//+//B8hgYYgYBQQA"
    )

    SOURCE_URL = (
        "https://data.yorkopendata.org/dataset/"
        "aec02387-48b4-4517-a616-bdf14295275d/resource/"
        "bf5d633e-8531-499e-a2bb-c08b30578b5b/download/"
        "taxi-licensing-policy-review-raw-data.xlsx"
    )


@app.cell(hide_code=True)
def _():
    mo.md(r"""
    # Mapping public opinion with embeddings

    - Real comments from York's 2024 consultation on its draft taxi licensing policy
    - 573 consultation respondents
    - 331 respondents who supplied at least one comment
    - 1,291 comments covering ten policy questions
    - Public data published by City of York Council under the UK Open Government Licence
    - Respondent identifiers and demographic attributes are excluded
    - Public comments may contain offensive or discriminatory views
    """)
    return


@app.cell
def _():
    comments = pl.DataFrame(
        json.loads(gzip.decompress(base64.b64decode(DATA_PAYLOAD)))
    )
    comments
    return (comments,)


@app.cell(hide_code=True)
def _(comments):
    _topic_counts = comments.group_by("topic").len().sort("len", descending=True)
    mo.vstack(
        [
            mo.md(
                f"""
                ## Data

                - Source: [City of York Council — Taxi Licensing Policy Consultation 2024]({SOURCE_URL})
                - Licence: [Open Government Licence 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/)
                - Retrieved: 26 August 2026
                - Source workbook SHA-256: `481b4ae4b498fa09287497c2d6c42b25283735e6e181c404eba7fb499873d865`
                - Included fields: comment text and the policy question it answers
                - Excluded fields: source respondent ID and all demographic answers
                """
            ),
            _topic_counts,
        ]
    )
    return


@app.function
def split_into_opinions(frame: pl.DataFrame) -> pl.DataFrame:
    rows = []
    for _record in frame.iter_rows(named=True):
        for _text in re.split(r"[.!?\n;]+", _record["text"]):
            _text = _text.strip()
            if len(_text) > 10:
                rows.append(
                    {
                        "answer_id": _record["answer_id"],
                        "topic": _record["topic"],
                        "text": _text,
                        "length": len(_text),
                    }
                )
    return pl.DataFrame(rows).with_row_index("id")


@app.cell
def _(comments):
    opinions = split_into_opinions(comments)
    mo.md(
        f"""
        ## Opinions

        - `{len(comments):,}` comments
        - `{len(opinions):,}` atomic opinions after splitting on sentence boundaries
        - `{opinions['answer_id'].n_unique():,}` respondents represented
        - A respondent can contribute to more than one opinion region
        """
    )
    return (opinions,)


@app.class_definition
class OpenRouterClient:
    def __init__(
        self,
        api_key: str,
        embedding_model: str,
        generation_model: str,
        workers: int = 5,
    ):
        self.api_key = api_key
        self.embedding_model = embedding_model
        self.generation_model = generation_model
        self.workers = workers
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "X-OpenRouter-Title": "Mapping public opinion with embeddings",
        }
        self._embedding_cache = {}
        self._generation_cache = {}

    def _post(self, endpoint: str, payload: dict) -> dict:
        for _attempt in range(5):
            try:
                _response = requests.post(
                    f"{self.base_url}/{endpoint}",
                    headers=self.headers,
                    json=payload,
                    timeout=120,
                )
                _response.raise_for_status()
                return _response.json()
            except (requests.RequestException, ValueError):
                if _attempt == 4:
                    raise
                time.sleep(2**_attempt)
        raise AssertionError("unreachable")

    def embed(self, texts, title="Embedding opinions") -> np.ndarray:
        _texts = list(texts)
        _batches = [tuple(_texts[i : i + 100]) for i in range(0, len(_texts), 100)]
        _results = []
        for _batch in mo.status.progress_bar(_batches, title=title):
            if _batch not in self._embedding_cache:
                _response = self._post(
                    "embeddings",
                    {
                        "model": self.embedding_model,
                        "input": list(_batch),
                        "encoding_format": "float",
                    },
                )
                self._embedding_cache[_batch] = np.asarray(
                    [_item["embedding"] for _item in _response["data"]],
                    dtype=np.float64,
                )
            _results.append(self._embedding_cache[_batch])
        return np.vstack(_results)

    def chat_json(self, prompt: str) -> dict:
        if prompt not in self._generation_cache:
            _response = self._post(
                "chat/completions",
                {
                    "model": self.generation_model,
                    "messages": [
                        {
                            "role": "system",
                            "content": "Return only valid JSON matching the requested format.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.3,
                    "response_format": {"type": "json_object"},
                },
            )
            _content = _response["choices"][0]["message"]["content"]
            self._generation_cache[prompt] = json.loads(_content)
        return self._generation_cache[prompt]

    def chat_json_many(self, prompts, title: str):
        _prompts = list(prompts)
        _results = []
        for _start in mo.status.progress_bar(
            range(0, len(_prompts), self.workers),
            total=len(_prompts),
            title=title,
        ):
            _batch = _prompts[_start : _start + self.workers]
            with ThreadPoolExecutor(max_workers=self.workers) as _executor:
                _results.extend(_executor.map(self.chat_json, _batch))
        return _results


@app.cell
def _():
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    embedding_model = "qwen/qwen3-embedding-8b"
    generation_model = "mistralai/mistral-small-3.2-24b-instruct"
    llm = OpenRouterClient(api_key, embedding_model, generation_model)
    start = mo.ui.run_button(label="Run the analysis")
    mo.vstack(
        [
            mo.md(
                f"""
                ## Models

                - Embeddings: `{embedding_model}`
                - Generation: `{generation_model}`
                - Authentication: `OPENROUTER_API_KEY`
                - API key available: `{bool(api_key)}`
                """
            ),
            start,
        ]
    )
    return api_key, llm, start


@app.cell
def _(api_key, opinions, start):
    # The site build runs with `--export`: no one is there to press the button.
    mo.stop(
        not (start.value or "export" in mo.cli_args()),
        mo.md("- Select **Run the analysis** to call OpenRouter."),
    )
    assert api_key, "Set OPENROUTER_API_KEY before running the analysis"
    short_opinions = opinions.filter(pl.col("length") < 100)
    assert len(short_opinions) >= 200
    calibration_sample = short_opinions.sample(200, seed=42)
    return (calibration_sample,)


@app.cell
def _(calibration_sample, llm):
    _prompts = [
        f"""
        - Survey: City of York consultation on its draft taxi licensing policy
        - Policy topic: {_row['topic']}
        - Original opinion: {_row['text']}

        Write two opinions that clearly express the same idea as the original.

        - Change style and register.
        - Vary their length.
        - Preserve meaning.

        Return JSON: {{"opinions": ["first", "second"]}}
        """
        for _row in calibration_sample.iter_rows(named=True)
    ]
    _outputs = llm.chat_json_many(_prompts, "Generating paraphrases")
    _rows = []
    for _source, _output in zip(calibration_sample.iter_rows(named=True), _outputs):
        for _paraphrase in _output["opinions"]:
            _rows.append(
                {
                    "topic": _source["topic"],
                    "original": _source["text"],
                    "paraphrase": _paraphrase,
                }
            )
    paraphrases = pl.DataFrame(_rows)
    return (paraphrases,)


@app.cell
def _(llm, paraphrases):
    _template = (
        "Survey: City of York consultation on its draft taxi licensing policy\n"
        "Policy topic: {topic}\nOpinion: {text}"
    )
    _original_inputs = [
        _template.format(topic=_row["topic"], text=_row["original"])
        for _row in paraphrases.iter_rows(named=True)
    ]
    _paraphrase_inputs = [
        _template.format(topic=_row["topic"], text=_row["paraphrase"])
        for _row in paraphrases.iter_rows(named=True)
    ]
    original_embeddings = llm.embed(_original_inputs, "Embedding original opinions")
    paraphrase_embeddings = llm.embed(_paraphrase_inputs, "Embedding paraphrases")
    _pca = decomposition.PCA(n_components=20, random_state=42)
    _pca.fit(original_embeddings - paraphrase_embeddings)
    rewording_axes = _pca.components_
    rewording_variance = float(_pca.explained_variance_ratio_.sum())
    return rewording_axes, rewording_variance


@app.cell
def _(calibration_sample, llm):
    _prompts = [
        f"""
        - Survey: City of York consultation on its draft taxi licensing policy
        - Policy topic: {_row['topic']}
        - Survey response: {_row['text']}

        Write two short opinions:

        - One clearly supporting the response's position.
        - One clearly opposing the response's position.
        - Use at most 20 words for each.
        - Preserve the original register.

        Return JSON: {{"supporting": "...", "opposing": "..."}}
        """
        for _row in calibration_sample.iter_rows(named=True)
    ]
    _outputs = llm.chat_json_many(_prompts, "Generating opposing opinions")
    oppositions = pl.DataFrame(
        [
            {
                "topic": _source["topic"],
                "supporting": _output["supporting"],
                "opposing": _output["opposing"],
            }
            for _source, _output in zip(
                calibration_sample.iter_rows(named=True), _outputs
            )
        ]
    )
    return (oppositions,)


@app.cell
def _(llm, oppositions, rewording_axes):
    _template = (
        "Survey: City of York consultation on its draft taxi licensing policy\n"
        "Policy topic: {topic}\nOpinion: {text}"
    )
    _supporting = llm.embed(
        [
            _template.format(topic=_row["topic"], text=_row["supporting"])
            for _row in oppositions.iter_rows(named=True)
        ],
        "Embedding supporting opinions",
    )
    _opposing = llm.embed(
        [
            _template.format(topic=_row["topic"], text=_row["opposing"])
            for _row in oppositions.iter_rows(named=True)
        ],
        "Embedding opposing opinions",
    )
    _differences = _supporting - _opposing
    _differences -= (_differences @ rewording_axes.T) @ rewording_axes
    _pca = decomposition.PCA(n_components=15, random_state=42)
    _pca.fit(_differences)
    opinion_axes = _pca.components_
    opinion_variance = float(_pca.explained_variance_ratio_.sum())
    return opinion_axes, opinion_variance


@app.cell
def _(llm, opinion_axes, opinions, rewording_axes):
    embedding_template = (
        "Survey: City of York consultation on its draft taxi licensing policy\n"
        "Policy topic: {topic}\nOpinion: {text}"
    )
    _inputs = [
        embedding_template.format(topic=_row["topic"], text=_row["text"])
        for _row in opinions.iter_rows(named=True)
    ]
    _raw = llm.embed(_inputs, "Embedding all opinions")
    _empty = llm.embed(
        [
            embedding_template.format(topic="General", text=_text)
            for _text in ["", ".", "-", "N/A", "\n"]
        ],
        "Embedding empty responses",
    ).mean(axis=0)
    _reworded = _raw - _empty
    _reworded -= (_reworded @ rewording_axes.T) @ rewording_axes
    _clean = _reworded + (_reworded @ opinion_axes.T) @ opinion_axes
    _median_norm = np.median(np.linalg.norm(_clean, axis=1))
    embeddings = _clean / _median_norm
    return (embeddings,)


@app.cell(hide_code=True)
def _(opinion_variance, rewording_variance):
    mo.md(f"""
    ## Calibration

    - Paraphrase pairs: `400`
    - Rewording directions removed: `20`
    - Rewording variance represented: `{rewording_variance:.1%}`
    - Opposition pairs: `200`
    - Opinion directions amplified: `15`
    - Opposition variance represented: `{opinion_variance:.1%}`
    """)
    return


@app.cell
def _():
    def dendrogram_to_tree(children) -> pl.DataFrame:
        _n = len(children) + 1
        _parent = list(np.argsort(children.ravel()) // 2 + _n) + [None]
        return pl.DataFrame(
            {"id": range(2 * _n - 1), "parent": _parent, "root": 2 * _n - 2}
        )

    def compute_hierarchy(tree: pl.DataFrame) -> pl.DataFrame:
        _children = tree.select("parent", "id").rows_by_key("parent")
        _root = tree.filter(pl.col("parent").is_null())["id"].item()
        _ancestors = {_node: [] for _node in tree["id"]}
        _ancestors[_root] = [_root]
        _stack = [_root]
        while _stack:
            _node = _stack.pop()
            for (_child,) in _children.get(_node, []):
                _ancestors[_child] = [_child, *_ancestors[_node]]
                _stack.append(_child)
        return (
            tree.select("id")
            .with_columns(
                pl.col("id")
                .replace_strict(_ancestors, return_dtype=pl.List(pl.Int64))
                .alias("ancestor")
            )
            .explode("ancestor")
        )

    def cut_tree(tree: pl.DataFrame, roots) -> tuple[pl.DataFrame, pl.DataFrame]:
        _children = tree.select("parent", "id").rows_by_key("parent")
        _root = tree.filter(pl.col("parent").is_null())["id"].item()
        _groups = {_node: _root for _node in tree["id"]}
        _parents = dict(tree.select("id", "parent").iter_rows())
        _nodes = []
        for _new_root in roots:
            _stack = [_new_root]
            while _stack:
                _node = _stack.pop()
                _nodes.append(_node)
                _groups[_node] = _new_root
                _stack.extend(_child for (_child,) in _children.get(_node, []))
        _subtrees = pl.DataFrame({"id": _nodes}).select(
            "id",
            root=pl.col("id").replace_strict(_groups),
            parent=pl.col("id").replace_strict(_parents, default=None),
        )
        _trunk = tree.filter(
            pl.col("id")
            .replace_strict(_parents, default=_root)
            .replace_strict(_groups, default=_root)
            .eq(_root)
        )
        return _subtrees, _trunk

    def compute_depth(tree: pl.DataFrame) -> pl.DataFrame:
        _root = tree.filter(pl.col("parent").is_null())["id"].item()
        _children = tree.select("parent", "id").rows_by_key("parent")
        _depth = {_root: 0}
        _stack = [_root]
        while _stack:
            _node = _stack.pop()
            for (_child,) in _children.get(_node, []):
                _depth[_child] = _depth[_node] + 1
                _stack.append(_child)
        return tree.select("id").with_columns(
            pl.col("id").replace_strict(_depth).alias("depth")
        )

    def compute_layout(tree: pl.DataFrame) -> pl.DataFrame:
        _root = tree.filter(pl.col("parent").is_null())["id"].item()
        _children = tree.select("parent", "id").rows_by_key("parent")
        _x = {_root: 0}
        _y = {}
        _stack = [_root]
        _previous_leaf = False
        _vertical = 0.0
        while _stack:
            _node = _stack.pop()
            if _previous_leaf:
                _vertical += 5 + 10 * (0.8 ** _x[_node])
            _y[_node] = _vertical
            for (_child,) in _children.get(_node, []):
                _x[_child] = _x[_node] + 1
                _stack.append(_child)
            _previous_leaf = not _children.get(_node, [])
        return tree.select("id").with_columns(
            x=pl.col("id").replace_strict(_x),
            y=pl.col("id").replace_strict(_y),
        )

    def nested_tree(tree: pl.DataFrame, info: pl.DataFrame) -> dict:
        _root = tree.filter(pl.col("parent").is_null())["id"].item()
        _children = tree.select("parent", "id").rows_by_key("parent")
        _records = info.rows_by_key("id", unique=True, named=True)
        _stack = [_root]
        while _stack:
            _node = _stack.pop()
            _records[_node]["children"] = []
            for (_child,) in _children.get(_node, []):
                _records[_node]["children"].append(_records[_child])
                _stack.append(_child)
        return _records[_root]

    return (
        compute_depth,
        compute_hierarchy,
        compute_layout,
        cut_tree,
        dendrogram_to_tree,
        nested_tree,
    )


@app.cell
def _(dendrogram_to_tree, embeddings):
    clustering = cluster.AgglomerativeClustering(
        distance_threshold=0,
        n_clusters=None,
    ).fit(embeddings)
    tree = dendrogram_to_tree(clustering.children_)
    return (tree,)


@app.cell
def _(compute_hierarchy, embeddings, opinions, tree):
    ancestry = compute_hierarchy(tree).join(opinions.select("id"), on="id")
    _answer_by_opinion = dict(opinions.select("id", "answer_id").iter_rows())
    _stats = []
    for (_ancestor,), _group in ancestry.group_by("ancestor"):
        _ids = _group["id"].to_numpy()
        _mean = embeddings[_ids].mean(axis=0)
        _stats.append(
            {
                "id": _ancestor,
                "cardinality": len({_answer_by_opinion[int(_id)] for _id in _ids}),
                "mean": _mean.tolist(),
                "spread": float(np.linalg.norm(embeddings[_ids] - _mean)),
            }
        )
    stats = pl.DataFrame(_stats)
    tree_with_stats = tree.join(stats, on="id")
    _proposed = int(
        tree_with_stats.select(pl.col("spread").ge(10).sum().clip(10, 21)).item()
    )
    region_count = mo.ui.slider(
        10,
        21,
        value=_proposed,
        show_value=True,
        debounce=True,
        label="Opinion regions",
    )
    region_count
    return ancestry, region_count, stats, tree_with_stats


@app.cell
def _(cut_tree, region_count, tree, tree_with_stats):
    n_regions = region_count.value
    threshold = tree_with_stats["spread"].sort(descending=True)[n_regions - 2]
    regions = (
        tree_with_stats.join(
            tree_with_stats,
            left_on="parent",
            right_on="id",
            suffix="_parent",
        )
        .filter(pl.col("spread_parent") >= threshold, pl.col("spread") < threshold)
        .select("id", region=pl.col("id"))
    )
    subtrees, taxonomy = cut_tree(tree, regions["region"])
    return n_regions, regions, taxonomy, threshold


@app.cell
def _(ancestry, llm, opinions, taxonomy):
    _samples = (
        ancestry.join(taxonomy, left_on="ancestor", right_on="id")
        .join(opinions, on="id")
        .group_by(id="ancestor")
        .agg(
            pl.struct("topic", "text")
            .sample(10, with_replacement=True, seed=42)
            .alias("samples")
        )
    )
    _prompts = []
    for _row in _samples.iter_rows(named=True):
        _examples = "\n".join(
            f"- [{_sample['topic']}] {_sample['text']}"
            for _sample in _row["samples"]
        )
        _prompts.append(
            f"""
            The following opinions come from one cluster in York's taxi licensing consultation:

            {_examples}

            - Write two representative opinion statements.
            - Use no more than five words per statement.
            - Do not claim that every respondent agrees.

            Return JSON: {{"statements": ["first", "second"]}}
            """
        )
    _outputs = llm.chat_json_many(_prompts, "Labelling opinion regions")
    topics = pl.DataFrame(
        {
            "id": _samples["id"],
            "topic": ["\n".join(_output["statements"]) for _output in _outputs],
        }
    )
    return (topics,)


@app.cell
def _():
    def coordinates_2d(matrix: np.ndarray) -> pl.DataFrame:
        _model = manifold.TSNE(
            n_components=2,
            early_exaggeration=20,
            init="pca",
            random_state=42,
        )
        _coords = _model.fit_transform(matrix)
        return pl.DataFrame(
            {"x": _coords[:, 0], "y": _coords[:, 1], "id": range(len(matrix))}
        )

    def matrix_frame(matrix: np.ndarray) -> pl.DataFrame:
        _i, _j = np.indices(matrix.shape)
        return pl.DataFrame(
            {"i": _i.ravel(), "j": _j.ravel(), "value": matrix.ravel()}
        )

    return coordinates_2d, matrix_frame


@app.cell
def _(
    ancestry,
    compute_depth,
    compute_layout,
    coordinates_2d,
    embeddings,
    matrix_frame,
    n_regions,
    opinions,
    regions,
    stats,
    taxonomy,
    topics,
    tree,
):
    alt.theme.enable("carbong10")
    _layout = compute_layout(taxonomy)
    _taxonomy_topics = (
        taxonomy.join(topics, on="id")
        .join(tree.select("id", "parent"), on="id")
        .join(regions, on="id", how="left")
        .join(stats, on="id")
        .select(
            "topic",
            "id",
            "region",
            "cardinality",
            topic_text=pl.format("{}: {}", pl.col("id"), pl.col("topic").fill_null("")),
            parent=pl.col("parent"),
            is_region=pl.col("region").is_not_null(),
        )
    )
    _selection = alt.selection_point(fields=["region"])
    _opinion_data = (
        coordinates_2d(embeddings)
        .join(opinions, on="id")
        .join(ancestry, on="id")
        .rename({"ancestor": "region"})
        .join(_taxonomy_topics, on="region")
        .join(compute_depth(tree), on="id")
        .with_columns(size=1 / pl.col("depth"))
    )
    _cloud = (
        alt.Chart(_opinion_data)
        .mark_point(strokeWidth=1)
        .encode(
            alt.X("x", axis=None),
            alt.Y("y", axis=None),
            alt.Tooltip(["text", "topic", "topic_text"]),
            alt.Size("size", legend=None),
            alt.Shape("region:N"),
            alt.Color("region:N"),
            opacity=alt.condition(_selection, alt.value(1), alt.value(0.25)),
        )
        .add_params(_selection)
    )
    _tree_data = _taxonomy_topics.join(_layout, on="id")
    _paths = (
        taxonomy.filter(pl.col("parent").is_not_null())
        .with_columns(_endpoint=pl.lit([0, 1]))
        .explode("_endpoint")
        .with_columns(
            _join_id=pl.when(pl.col("_endpoint") == 0).then("id").otherwise("parent")
        )
        .join(_layout, left_on="_join_id", right_on="id")
    )
    _x_max = float(_layout["x"].max())
    _y_max = float(_layout["y"].max())
    _categories = alt.layer(
        alt.Chart(_paths)
        .mark_line(interpolate="step-before", color="black")
        .encode(alt.X("x", axis=None), alt.Y("y", axis=None), alt.Detail("id")),
        alt.Chart(_tree_data)
        .mark_point(size=200, strokeWidth=3)
        .encode(
            alt.X("x:Q", axis=None, scale=alt.Scale(domain=[-1, _x_max * 2])),
            alt.Y("y:Q", axis=None, scale=alt.Scale(reverse=True, domain=[-0.5, _y_max])),
            alt.Tooltip(["topic_text:N", "cardinality:Q"]),
            opacity=alt.condition(_selection, alt.value(1), alt.value(0.25)),
            color="region:N",
            shape=alt.condition(alt.datum.is_region, "region:N", alt.value("square")),
        )
        .add_params(_selection),
        alt.Chart(_tree_data)
        .mark_text(dx=15, align="left", lineBreak="\n", baseline="middle")
        .encode(
            alt.X("x"),
            alt.Y("y"),
            text=alt.condition(alt.datum.is_region, "topic_text", alt.value("")),
            opacity=alt.condition(_selection, alt.value(1), alt.value(0.25)),
        ),
    )
    _topic_data = (
        regions.join(_layout, on="id")
        .join(topics, on="id")
        .join(stats, on="id")
        .sort("y")
        .with_row_index("idx")
    )
    _means = np.vstack(_topic_data["mean"].to_numpy())
    _means /= np.linalg.norm(_means, axis=1, keepdims=True)
    _heatmap_data = (
        matrix_frame(1 - _means @ _means.T)
        .join(_topic_data.select("idx", "topic", "region"), left_on="i", right_on="idx")
        .join(
            _topic_data.select("idx", "topic", "region"),
            left_on="j",
            right_on="idx",
            suffix="_other",
        )
        .with_columns(
            horizontal=pl.format("{}: {}", pl.col("region"), pl.col("topic")),
            vertical=pl.format("{}: {}", pl.col("region_other"), pl.col("topic_other")),
        )
    )
    _heatmap = (
        alt.Chart(_heatmap_data)
        .mark_rect()
        .encode(
            alt.X("horizontal:N", sort=alt.EncodingSortField("i"), axis=alt.Axis(labelAngle=-45)),
            alt.Y("vertical:N", sort=alt.EncodingSortField("j")),
            alt.Color("value:Q"),
            alt.Tooltip(["topic", "topic_other", "value"]),
        )
    )
    visualization = alt.vconcat(
        _cloud.properties(
            width=800,
            height=600,
            title="Opinion space — select a point to highlight its region",
        ),
        _categories.properties(
            width=800,
            height=int(40 * n_regions),
            title="Opinion taxonomy",
        ),
        _heatmap.properties(
            width=500,
            height=500,
            title="Distance between opinion regions",
        ),
    ).resolve_legend(color="shared", fill="shared")
    visualization
    return


@app.cell
def _(ancestry, nested_tree, opinions, stats, taxonomy, threshold, topics):
    _samples = (
        ancestry.join(
            taxonomy.select(pl.col("id").alias("ancestor")),
            on="ancestor",
        )
        .join(opinions, on="id")
        .group_by(region="ancestor")
        .agg(pl.col("text").sample(5, with_replacement=True, seed=42))
    )
    _info = (
        topics.join(taxonomy, on="id")
        .join(stats, on="id")
        .join(_samples, left_on="id", right_on="region", how="left")
        .select(
            "id",
            typical_opinion=pl.when(pl.col("spread") < 1.5 * threshold).then("topic"),
            respondents="cardinality",
            samples="text",
        )
    )
    report_data = nested_tree(taxonomy, _info)

    return (report_data,)


@app.cell
def _(llm, report_data):
    _prompt = f"""
    Create a concise report from this automated analysis of York's taxi licensing consultation.

    - Return JSON with one field named "bullets" containing a list of strings.
    - Use bullets only, not paragraphs.
    - Cover major themes, consensus, and disagreement.
    - Mention approximate respondent counts.
    - Include short examples grounded in the supplied samples.
    - Treat cluster labels and counts as approximate.

    Data:
    {json.dumps(report_data, ensure_ascii=False)}
    """
    report_bullets = llm.chat_json(_prompt)["bullets"]
    mo.md("## Findings\n\n" + "\n".join(f"- {_item}" for _item in report_bullets))
    return


if __name__ == "__main__":
    app.run()
