import marimo

__generated_with = "0.26.0"
app = marimo.App(width="full", layout_file="layouts/presentation.slides.json")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from wigglystuff import Excalidraw
    import igraph as ig
    import pandas as pd
    rng = np.random.default_rng(42)
    return Excalidraw, ig, mo, np, pd, plt, rng


@app.cell(hide_code=True)
def _(Excalidraw, mo):
    e1 = mo.ui.anywidget(Excalidraw(path=mo.notebook_dir() / "title.excalidraw", show_controls=False))
    e1
    return (e1,)


@app.cell(hide_code=True)
def _(e1):
    e1.save()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Scale-free distributions. Scale-free distributions EVERYWHERE.

    - Frequency of **words** in English
    - **Population** in cities
    - Number of **citations** of papers
    - Number of **friends** on social platforms
    - Number of dependencies of a **library**
    - etc, etc.

    **But why**?
    """)


@app.cell(hide_code=True)
def _(Excalidraw, mo):
    e3 = mo.ui.anywidget(
        Excalidraw(
            path=mo.notebook_dir() / "attachment.excalidraw",
            height=400,
            width=400,
            show_controls=False,
        )
    )
    explanation = mo.md(r"""

    ## Preferential attachment (Barabasi-Albert)

    - start with $m_0$ nodes
    - at each step $t$, look at the degree
    - connect a new node with $m$ old nodes, each with probability $\propto k_i$ 

    :arrow_right: $P(k) \propto k^{-3}$

    """)
    mo.hstack([e3, mo.center(explanation)], justify="start", align="center")
    return (e3,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What about this scale-free distributions: the **number of emails** ?

    The paper claims B-A is not _**realist**_. Can you guess why?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    Degree is **hidden**
    """)


@app.cell(hide_code=True)
def _(Excalidraw, mo):
    e4 = mo.ui.anywidget(Excalidraw(path=mo.notebook_dir() / "causal.excalidraw", show_controls=False))
    e4
    return (e4,)


@app.cell(hide_code=True)
def _(e4):
    e4.save()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Content

    1. **Context**: proposing a more realist model (where degree can't be ovserved)
    2. Introduction of the model: **fitness**
    3. A more complex attachment rule
    5. Proof time!
    6. Application: Italian cities wiki
    7. Differences in topology
    8. Discussion
    """)


@app.cell(hide_code=True)
def _(e3):
    e3.save()
    None


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Context
    """)


@app.cell(hide_code=True)
def _(Excalidraw, mo):
    e2 = mo.ui.anywidget(Excalidraw(path=mo.notebook_dir() / "realism.excalidraw", show_controls=False))
    e2
    return (e2,)


@app.cell(hide_code=True)
def _(e2):
    e2.save()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Idea: fitness

    Each node gets a fitness $x_i \in \mathbb R$

    - Each node fitness is independent and follows the same distribution $\rho$
    - Draw an edge between $i$ and $j$ acoording to $x_i$ and $x_j$
    - $\mathbb P(A_{ij}) = f(x_i, x_j)$ where f is increasing in both arguments
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ----
    Simplest $f$ to choose:
    $P(A_{ij}) \propto x_i \cdot x_j$

    Rings a bell?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---

    $P(A_{ij}) \propto k_i k_j$

    The probability of an edge in a configuration model.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    If the probability of an edge is: $P(A_{ij}) = \dfrac{x_i \cdot x_j}{x_M^2}$

    Then we have:

    ///note
    $$ \begin{align}
    p(k) &=
    \dfrac{x_M^2}{N \langle x \rangle} \rho \left(\frac{x^2M}{N\langle x \rangle}k\right) \\
    &\propto \rho \left(\frac{x^2M}{N\langle x \rangle}k\right) \\
    \end{align}$$
    ///
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The degree follows the same distribution as the fitness**
    """)


@app.cell
def _(ig, mo, np, plt):
    N_FITNESS = 3000
    GAMMAS = (2.5, 3.0, 4.0)


    def fitness_graph_naive(gamma, n, rng):
        """Graph whose fitness follows rho(x) ~ (1 + x)^-gamma, x >= 0:
        a power-law tail, flat near 0 so that low degrees are reachable."""
        x = rng.pareto(gamma - 1, n)
        s = (x / x.max()).astype(np.float32)  # P(A_ij) = s_i s_j
        adj = np.outer(s, s) > rng.random((n, n))
        return ig.Graph.Adjacency(adj)


    def degree_density(graphs):
        """P(k) averaged over `graphs`: the histogram of all their degrees, pooled."""
        graphs = list(graphs)
        degrees = np.concatenate([g.degree() for g in graphs])
        return np.bincount(degrees) / len(degrees)


    def plot_densities(densities, title):
        """Plot {gamma: P(k)} on log-log axes, next to the paper's figure."""
        fig, ax = plt.subplots(figsize=(6, 4.5))
        for gamma, p in densities.items():
            k = np.nonzero(p)[0]
            k = k[k > 0]
            (line,) = ax.loglog(k, p[k], ".", label=rf"$\rho(x) \sim x^{{-{gamma}}}$")
            # reference slope k^-gamma, anchored on the tail of the data
            ref = np.geomspace(1, 1000, 20)
            tail = k[len(k) // 2]
            ax.loglog(
                ref,
                p[tail] * (ref / tail) ** -gamma,
                "--",
                color=line.get_color(),
                alpha=0.5,
                label=rf"$k^{{-{gamma}}}$",
            )
        ax.set_ylim(0.5 * min(p[p > 0].min() for p in densities.values()), 1)
        ax.set_xlim(1, 200)
        ax.set_xlabel("$k$")
        ax.set_ylabel("$P(k)$")
        ax.set_title(title)
        ax.legend(ncol=2, fontsize="small")
        return mo.hstack(
            [
                fig,
                mo.image(
                    mo.notebook_dir() / "paper_powerlaws.png",
                    caption="The paper's figure",
                ),
            ],
            widths="equal",
            align="center",
        )

    return (
        GAMMAS,
        N_FITNESS,
        degree_density,
        fitness_graph_naive,
        plot_densities,
    )


@app.cell(hide_code=True)
def _(
    GAMMAS,
    N_FITNESS,
    degree_density,
    fitness_graph_naive,
    plot_densities,
    rng,
):
    plot_densities(
        {_g: degree_density([fitness_graph_naive(_g, N_FITNESS, rng)]) for _g in GAMMAS},
        f"Degree density, $N={N_FITNESS}$",
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Very noisy...

    Let's run the experiment 10 times and compute the average for each $k$
    """)


@app.cell
def _(
    GAMMAS,
    N_FITNESS,
    degree_density,
    fitness_graph_naive,
    mo,
    plot_densities,
    rng,
):
    _runs = 10
    _densities = {}
    with mo.status.progress_bar(total=len(GAMMAS) * _runs, title="Generating graphs") as _bar:
        for _g in GAMMAS:
            _graphs = []
            for _ in range(_runs):
                _graphs.append(fitness_graph_naive(_g, N_FITNESS, rng))
                _bar.update()
            _densities[_g] = degree_density(_graphs)

    plot_densities(
        _densities, f"Degree density, $N={N_FITNESS}$, averaged over {_runs} runs"
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # A more complex attachment rule
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Fitness: $\rho(x) = e^{-x}$

    Linking rule: $\mathbb P(A_{ij}) = \begin{cases} 1 \text{ if } x_i + x_j \geq z \\ 0 \text{ otherwise } \end{cases}$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Analogy: each player counts a series of tails 🪙 ($p = 2^{-n-1}$)

    Then, two players meet if their sum of tails is greater than $10$.


    Result: $p(k) \propto k^{-2}$
    """)


@app.cell
def _(ig, np, rng):
    def coin_graph(n, z, p=0.5):
        fitness = rng.geometric(p, n) - 1
        A = np.triu(np.add.outer(fitness, fitness) >= z, k=1)
        return ig.Graph(
            n=n,
            edges=np.argwhere(A).tolist(),
            vertex_attrs={"fitness": fitness},
        )

    return (coin_graph,)


@app.cell
def coin_graphs(coin_graph, ig, plt):
    _fig, _axes = plt.subplots(1, 3, figsize=(12, 4))
    for _ax in _axes:
        _g = coin_graph(15, 4)
        _fitness = _g.vs["fitness"]
        ig.plot(_g, _ax, layout=_g.layout_circle(), vertex_label=_fitness, vertex_size=[20*int(x) for x in _fitness])
    _fig


@app.cell(hide_code=True)
def _(coin_graph, np, plt):
    # Coin-flip model: link i and j when x_i + x_j >= z
    _N = 5000
    _z = 10


    def log_histogram(k, n):
        # limits of each (logarithmic) bin
        edges = (
            k.min()
            / np.sqrt(2)
            * 2.0 ** np.arange(np.log2(2 * n / k.min()) + 1)
        )
        sizes = 0.9 * (edges[1:] - edges[:-1])
        centers = np.sqrt(edges[1:] * edges[:-1])
        density, _ = np.histogram(k, bins=edges, density=True)
        mask = density > 0
        return density[mask], centers[mask], sizes[mask]

    _k = np.array(coin_graph(_N, _z).degree())
    _k = _k[_k > 0]

    _density, _centers, _sizes = log_histogram(_k, _N)

    _fig, _ax = plt.subplots(figsize=(6, 4))
    _ax.set_xscale("log")
    _ax.set_yscale("log")
    _ax.bar(
        _centers,
        _density,
        width=_sizes,
        label="simulated",
    )
    _ax.plot(
        _centers,
        _density[0] * (_centers / _centers[0]) ** -2.0,
        "--",
        c="red",
        label=r"$k^{-2}$",
    )
    _ax.set_xlabel("$k$")
    _ax.set_ylabel("$p(k)$")
    _ax.set_title(f"Coin-flip model, $N={_N}$, $z={_z}$")
    _ax.legend()
    _fig


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Proof time (on the board)

    - $\dfrac{x_M^2}{N \langle x \rangle} \rho \left(\frac{x^2M}{N\langle x \rangle}k\right)$
    - the more general version
    - $p(k) = k^{-2}$ for the exponential process
    - bounding the connectivity
    """)


@app.cell
def _(mo):
    mo.image("public/screenshot_math.png", height=500)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Application: Italian cities on Wikipedia

    This part is not based on the paper
    """)


@app.cell
def _(mo, pd):
    df_cities = pd.read_parquet(mo.notebook_dir() / "data/cities.parquet")
    df_cities = df_cities.sort_values("population", ascending=False)
    df_cities
    return (df_cities,)


@app.cell
def _(mo, pd):
    df_links = pd.read_parquet(mo.notebook_dir() / "data/links.parquet")
    df_links
    return (df_links,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What can we use as _**fitness**_?
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Population!
    """)


@app.cell
def _(df_cities):
    population = df_cities["population"]
    return (population,)


@app.cell(hide_code=True)
def _(alpha_slider, gamma_slider):
    alpha = alpha_slider.value
    gamma = gamma_slider.value
    K = 1.1*alpha**(gamma - 1)
    return K, alpha, gamma


@app.cell(hide_code=True)
def _(K, alpha, df_cities, gamma, np, plt, population):
    _slices = np.linspace(0, 1, len(df_cities))
    _population = np.linspace(0, population.max(), len(_slices))
    plt.scatter(population, _slices)
    plt.plot(_population, K*(_population+alpha)**(1-gamma), c="red")
    plt.title(f"The population distribution for {len(df_cities)} Italian cities")
    plt.xlabel("population")
    plt.ylabel("density")
    plt.xscale("log")
    plt.yscale("log")
    plt.gca()


@app.cell
def _(mo):
    alpha_slider = mo.ui.slider(1, 10000, value=3800, label="alpha", show_value=True)
    gamma_slider = mo.ui.slider(2, 3, value=2.5, label="gamma", show_value=True, step=0.1)
    mo.vstack([alpha_slider, gamma_slider])
    return alpha_slider, gamma_slider


@app.cell(hide_code=True)
def in_degree(df_cities, df_links, ig, np, plt):
    g = ig.Graph(directed=True)
    g.add_vertices(df_cities["qid"])
    g.add_edges(df_links[["source_qid", "target_qid"]].to_numpy())
    N = g.vcount()

    _slices = np.linspace(0, 1, N)
    _fig, (_ax_in, _ax_out) = plt.subplots(1, 2, figsize=(15, 4), sharey=True)

    _k_in = np.arange(1, max(g.indegree()) + 1)
    _ax_in.scatter(np.sort(g.indegree())[::-1], _slices)
    _ax_in.plot(_k_in, 17 * (_k_in + 3.5) ** -1.9, c="red", label=r"$17\,(k+3.5)^{-1.9}$")
    _ax_in.set_title("In-degree distribution of the wikipedia graph")
    _ax_in.set_xscale("log")
    _ax_in.set_yscale("log")
    _ax_in.set_xlabel("degree")
    _ax_in.set_ylabel("density")
    _ax_in.legend()

    _ax_out.scatter(np.sort(g.outdegree())[::-1], _slices)
    _ax_out.set_title("Out-degree distribution of the wikipedia graph")
    _ax_out.set_xscale("log")
    _ax_out.set_yscale("log")
    _ax_out.set_xlabel("degree")
    _ax_out.set_ylim(1 / N, 1.5)

    _fig
    return N, g


@app.cell(hide_code=True)
def degree_vs_pop(df_cities, g, np, pd, plt):
    # align populations with the vertex order of g
    _pop = df_cities.set_index("qid").loc[g.vs["name"], "population"].to_numpy()
    _rho_in = np.corrcoef(pd.Series(_pop).rank(), pd.Series(g.indegree()).rank())[0, 1]
    _rho_out = np.corrcoef(pd.Series(_pop).rank(), pd.Series(g.outdegree()).rank())[0, 1]
    _fig, (_ax_in, _ax_out) = plt.subplots(1, 2, figsize=(15, 4), sharex=True)

    _ax_in.scatter(_pop, g.indegree(), s=5, alpha=0.3)
    _ax_in.set_title(f"In-degree vs population (Spearman $\\rho$ = {_rho_in:.2f})")
    _ax_in.set_xscale("log")
    _ax_in.set_yscale("log")
    _ax_in.set_xlabel("population")
    _ax_in.set_ylabel("in-degree")

    _ax_out.scatter(_pop, g.outdegree(), s=5, alpha=0.3)
    _ax_out.set_title(f"Out-degree vs population (Spearman $\\rho$ = {_rho_out:.2f})")
    _ax_out.set_xscale("log")
    _ax_out.set_yscale("log")
    _ax_out.set_xlabel("population")
    _ax_out.set_ylabel("out-degree")

    _fig


@app.cell(hide_code=True)
def degree_vs_page_len(df_cities, g, np, pd, plt):
    # align page lengths with the vertex order of g
    _len = df_cities.set_index("qid").loc[g.vs["name"], "page_len"].to_numpy()
    _rho_in = np.corrcoef(pd.Series(_len).rank(), pd.Series(g.indegree()).rank())[0, 1]
    _rho_out = np.corrcoef(pd.Series(_len).rank(), pd.Series(g.outdegree()).rank())[0, 1]
    _fig, (_ax_in, _ax_out) = plt.subplots(1, 2, figsize=(15, 4), sharex=True)

    _ax_in.scatter(_len, g.indegree(), s=5, alpha=0.3)
    _ax_in.set_title(f"In-degree vs page length (Spearman $\\rho$ = {_rho_in:.2f})")
    _ax_in.set_xscale("log")
    _ax_in.set_yscale("log")
    _ax_in.set_xlabel("page length (bytes)")
    _ax_in.set_ylabel("in-degree")

    _ax_out.scatter(_len, g.outdegree(), s=5, alpha=0.3)
    _ax_out.set_title(f"Out-degree vs page length (Spearman $\\rho$ = {_rho_out:.2f})")
    _ax_out.set_xscale("log")
    _ax_out.set_yscale("log")
    _ax_out.set_xlabel("page length (bytes)")
    _ax_out.set_ylabel("out-degree")

    _fig


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Modeling choices:
    1. Out-degree depends on page length (longer page, more links).
    2. In-degree depends on population.
    3. The fitness is a power law of the observed quantities, plus a delta

    $$P(A_{ij}) \propto (c + L_i^\beta) \cdot (d + x_j^\gamma)$$
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **fitting the values**:

    $$P(A=a \mid c, \beta, d, \gamma) = \prod_{i \neq j}\left[K(c+L_i^\beta)(d + x_j^\gamma)\right]^{a_{i,j}}\left [ 1 - K(c+L_i^\beta)(d + x_j^\gamma) \right ]^{1-a_{i, j}}$$

    Then, compute log-likelihood and maximise with `scipy`
    """)


@app.cell(hide_code=True)
def _(df_cities, g, np):
    from scipy.optimize import minimize

    _nodes = df_cities.set_index("qid").loc[g.vs["name"]]
    _L = _nodes["page_len"].to_numpy(float)
    _x = _nodes["population"].to_numpy(float)
    _k_out = np.array(g.outdegree(), float)
    _k_in = np.array(g.indegree(), float)


    def _fit_factor(k, u):
        u_med = np.median(u)
        v = u / u_med

        def neg_ll(params):
            shift, e = params
            f = shift + v**e
            return -(k @ np.log(f) - k.sum() * np.log(f.sum()))

        res = minimize(neg_ll, x0=[1.0, 1.0], bounds=[(0, None), (0.01, 5)], method="L-BFGS-B")
        shift, e = res.x
        return shift * u_med**e, e


    _c, _beta = _fit_factor(_k_out, _L)
    _d, _gamma = _fit_factor(_k_in, _x)
    _f = _c + _L**_beta
    _g = _d + _x**_gamma
    _K = g.ecount() / (_f.sum() * _g.sum())
    fit_params = {
        "c": _c,
        "beta": _beta,
        "d": _d,
        "gamma": _gamma,
        "K": _K,
        "max_p": _K * _f.max() * _g.max(),
    }
    return (fit_params,)


@app.cell(hide_code=True)
def _(fit_params, mo):
    mo.md(f"""
    | parameter | value |
    |---|---|
    | $c$ | {fit_params["c"]:.3g} |
    | $\\beta$ | {fit_params["beta"]:.2f} |
    | $d$ | {fit_params["d"]:.3g} |
    | $\\gamma$ | {fit_params["gamma"]:.2f} |
    | $K$ | {fit_params["K"]:.3g} |
    | $\\max p_{{ij}}$ | {fit_params["max_p"]:.2f} |

    $\max p_{{i, j}} > 1$:  needs clipping
    """)


@app.cell
def _(N, df_cities, fit_params, g, ig, np):
    _nodes = df_cities.set_index("qid").loc[g.vs["name"]]
    fitness_out = fit_params["c"] + _nodes["page_len"].to_numpy(float) ** fit_params["beta"]
    fitness_in = fit_params["d"] + _nodes["population"].to_numpy(float) ** fit_params["gamma"]

    _rng = np.random.default_rng(0)
    _edges = []
    for _i0 in range(0, N, 500):
        _p = np.minimum(1, fit_params["K"] * np.outer(fitness_out[_i0 : _i0 + 500], fitness_in))
        _p[np.arange(len(_p)), np.arange(_i0, _i0 + len(_p))] = 0
        _src, _dst = np.nonzero(_rng.random(_p.shape) < _p)
        _edges.append(np.c_[_src + _i0, _dst])
    g_fit = ig.Graph(n=N, edges=np.concatenate(_edges).tolist(), directed=True)
    g_fit.vs["name"] = g.vs["name"]
    return fitness_in, fitness_out, g_fit


@app.cell
def degree_table(
    df_cities,
    fit_params,
    fitness_in,
    fitness_out,
    g,
    g_fit,
    mo,
    pd,
):
    _K, _f, _g = fit_params["K"], fitness_out, fitness_in
    _S = (_f * _g).sum()


    def _dist2(graph, v, mode):
        return len(graph.neighborhood(v, order=2, mode=mode, mindist=2))


    _index = {_q: _i for _i, _q in enumerate(g.vs["name"])}
    _mid = len(df_cities) // 2
    _picks = pd.concat(
        [
            df_cities.head(5).assign(group="top"),
            df_cities.iloc[_mid - 2 : _mid + 3].assign(group="middle"),
            df_cities.tail(5).assign(group="bottom"),
        ]
    )

    _rows = []
    for _, _city in _picks.iterrows():
        _v = _index[_city["qid"]]
        _row = {"city": _city["name"]}
        for _mode in ("in", "out"):
            _row[f"k_{_mode} (real)"] = g.degree(_v, mode=_mode)
            _row[f"k_{_mode} (sim)"] = g_fit.degree(_v, mode=_mode)
            _row[f"k2_{_mode} (real)"] = _dist2(g, _v, _mode)
            _row[f"k2_{_mode} (sim)"] = _dist2(g_fit, _v, _mode)
        _rows.append(_row)
    _groups = [
        ("k_in", "k<sub>in</sub>"),
        ("k_out", "k<sub>out</sub>"),
        ("k2_in", "k<sup>(2)</sup><sub>in</sub>"),
        ("k2_out", "k<sup>(2)</sup><sub>out</sub>"),
    ]
    _style = """
    <style>
    .deg { border-collapse: collapse; font-size: 15px; font-variant-numeric: tabular-nums; margin: auto; }
    .deg th, .deg td { padding: 6px 14px; }
    .deg thead th { font-weight: 600; border-bottom: 1px solid #ccc; }
    .deg thead tr:first-child th { font-size: 17px; }
    .deg .grp { border-left: 1px solid #ccc; }
    .deg .city { text-align: left; padding-right: 24px; }
    .deg .real { text-align: right; }
    .deg .sim { text-align: right; opacity: 0.75; }
    .deg tbody tr:nth-child(odd) { background: rgba(127, 127, 127, 0.07); }
    .deg tbody tr.sep td { border-top: 1px solid #ccc; }
    </style>
    """
    _head1 = "<th class='city' rowspan='2'>city</th>" + "".join(
        f"<th class='grp' colspan='2'>{_label}</th>" for _, _label in _groups
    )
    _head2 = "".join("<th class='grp real'>real</th><th class='sim'>sim</th>" for _ in _groups)
    _body = ""
    for _i, _row in enumerate(_rows):
        _cells = "".join(
            f"<td class='grp real'>{_row[f'{_key} (real)']}</td><td class='sim'>{_row[f'{_key} (sim)']}</td>"
            for _key, _ in _groups
        )
        _sep = " class='sep'" if _i in (5, 10) else ""
        _body += f"<tr{_sep}><td class='city'>{_row['city']}</td>{_cells}</tr>"
    mo.Html(
        f"{_style}<table class='deg'><thead><tr>{_head1}</tr><tr>{_head2}</tr></thead><tbody>{_body}</tbody></table>"
    )


@app.cell(hide_code=True)
def ba_graph(N, df_cities, g, ig):
    g_ba = ig.Graph.Barabasi(N, m=round(g.ecount() / N), directed=True, zero_appeal=3.5)
    g_ba.vs["name"] = df_cities["qid"].tolist()  # oldest node = biggest city
    return (g_ba,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What about the geography?
    """)


@app.cell(hide_code=True)
def _(g, g_ba, g_fit, mo):
    mo.md(rf"""
    - Clustering of the real graph: `{round(100*g.transitivity_undirected(), 2)}%`
    - Clustering of our model: `{round(100*g_fit.transitivity_undirected(), 2)}%`
    - Clustering of the BA version: `{round(100*g_ba.transitivity_undirected(), 2)}%`
    """)


@app.cell(hide_code=True)
def clustering_vs_degree(g, g_ba, g_fit, np, plt):
    _fig, _ax = plt.subplots(figsize=(7, 4.5))
    for _name, _graph in [("real", g), ("BA", g_ba), ("intrinsic fitness", g_fit)]:
        _u = _graph.as_undirected(mode="collapse")
        _k = np.array(_u.degree())
        _c = np.array(_u.transitivity_local_undirected(mode="nan"))
        _ok = _k >= 2
        _edges = np.unique(np.geomspace(2, _k.max() + 1, 25).astype(int))
        _bins = np.digitize(_k[_ok], _edges)
        _kb = [_k[_ok][_bins == _b].mean() for _b in np.unique(_bins)]
        _cb = [_c[_ok][_bins == _b].mean() for _b in np.unique(_bins)]
        _ax.plot(_kb, _cb, "o-", label=_name)
    _ax.set_xscale("log")
    _ax.set_yscale("log")
    _ax.set_xlabel("degree $k$")
    _ax.set_ylabel("mean local clustering $C(k)$")
    _ax.set_title("Clustering vs degree")
    _ax.legend()
    _fig


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Intrinsic fitness is still a _**global model**_, without geometry and communities.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    But "intrinsic fitness" beats Barabási–Albert on **k-core**.
    """)


@app.cell(hide_code=True)
def kcore_map(g, g_ba, g_fit, np, plt):
    _fig, _ax = plt.subplots(figsize=(7, 4.5))
    for _name, _graph in [("real", g), ("BA", g_ba), ("intrinsic fitness", g_fit)]:
        _core = np.array(_graph.as_undirected().coreness())
        _k = np.arange(1, _core.max() + 1)
        _ax.plot(_k, [(_core >= _kk).sum() for _kk in _k], "o-", label=_name)
    _ax.set_yscale("log")
    _ax.set_xlabel("$k$")
    _ax.set_ylabel("size of the $k$-core")
    _ax.set_title("k-core decomposition")
    _ax.legend()
    _fig


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Summary

    - Power-laws are universal, but simple models that cause them are **rare**.
    - _Rich get richer_ (Barabási–Albert) was the only candidate, but sometimes it's **not realist**.
    - We can use _Good get richer_ (**fitness**) with an **attachment rule** to generate graphs.
    - Very flexible framework: any fitness distribution, any attachment rule. Multiple ways to get power laws
    - Still ignores communities
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Discussion
    - The paper is a "Letter", a proof of concept. Short and very few experiments
    - They do not compare their results to real graphs (ex: clustering)
    - > In a future publication we will explore, in a more systematic way, the necessary and sufficient conditions for the fitness distribution and attaching rule under which well-behaved SF networks are generated.
    - In reality, real processes have both a "rich get richer" and "good get richer" behaviour.
       - > Bianconi & Barabási (2001), "Competition and multiscaling in evolving networks"
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    _The end_
    """)


if __name__ == "__main__":
    app.run()
