# Probabl Skills

A set of skills to steer your AI-assisted machine learning experiments in
[sk](https://github.com/probabl-ai/sk), the notebook-like app where you and your
coding harness build models together. The skills help you:

- build your machine learning pipeline with core data science libraries
  (e.g. scikit-learn, skrub, skore, pandas, polars) while ensuring
  your agent follows correct methodologies
- run every step as a cell of the sk session, so the session is the notebook
- evaluate and store your results as skore reports, then audit them
- iterate on your next experiments from an audit and from your own ideas,
  with the skore project journal: the goal, the context, the modelling
  decisions, and every experiment (ideas, backlog, history) of the project,
  shared by every session

The skills assume sk: they run Python with `sk cell add --run`, ask with
`sk ask`, and read reports with `sk report`. They need skore 0.30 or later
for the journal API (`project.journal()`, `project.experiments`,
`skore.agent.create_experiment`, and `Experiment.run`). Workspace setup, the Python
environment, and git belong to sk and its own skills (`sk-env`, `sk-git`).

Probabl skills let you focus on the science while AI agents handle the implementation,
guided by two important ingredients: core data science libraries for maintainability  and
methodological best practices for running your machine learning experiments properly.

In practice, from a prompt such as:

```text
╭────────────────────────────────────────────────────────────────────────╮
│ > Given the context in the file `data/README.md` and the data located  │
│   in `data/`, let's build a first machine learning pipeline that will  │
│   serve as baseline for the next experiments that we are going to run  │
│   together.                                                            │
╰────────────────────────────────────────────────────────────────────────╯
```

you can expect your agent to start experimenting with you. The skills work well with
models such as Claude Opus and Sonnet and produce great results with smaller models such
as Qwen 3.7 Flash or DeepSeek v4.1 Flash. Each skill declares `metadata.modelTier`
(`small`, `medium`, or `big`). The eval maps those tiers to Qwen3.8 27B,
DeepSeek v4.1 Flash, and Qwen3.8 Max. A skill may also declare `metadata.role`
(`entry` or `helper`) when its caller continues after it loads. A helper runs on at
most its caller's tier, so a skill never loads a helper of a higher tier;
`tools/validate_catalog.py` enforces it.

The skills run in sk with any harness sk drives (pi, Claude Code, Codex, Gemini
CLI, OpenCode). The model results above come from the evals of the earlier
terminal version of the skills; the sk version has not been measured yet.

## Install

### In an sk workspace

Install the skills into the workspace's `.agents/skills/` folder, where every
harness sk drives finds them (Claude Code reads `.claude/skills/`, so link each
skill there too). From a clone of this repository:

```bash
WS=~/sk-lab   # your sk workspace
mkdir -p "$WS/.agents/skills" "$WS/.claude/skills"
for s in skills/*/; do
  n=$(basename "$s")
  rsync -a --exclude evals "$s" "$WS/.agents/skills/$n/"
  ln -sfn "../../.agents/skills/$n" "$WS/.claude/skills/$n"
done
```

The `skore` installer below writes the same folders.

### With the skore installer

The skills installer is the `skore` command, included in the [`skore`](https://github.com/probabl-ai/skore)
package on PyPI and conda-forge.

```bash
# with pip
pip install skore
# with uv
uv tool install skore
# with pixi
pixi global install skore
# with conda
conda install conda-forge::skore
```

`skore skills install` with no arguments opens a picker for the source, the
skills, the agent, and the project or user directory. Without a terminal, that
same command prints the catalog.

Install a workflow pack by id when you do not need every skill:

```bash
skore skills install data_analysis  # data exploration
skore skills install model  # frame, build, smoke-test, evaluate, audit
skore skills install loop   # triage, explore, model, audit, backlog, research
```

The `setup` and `export` packs are gone: sk sets up the workspace, the
environment, and git, and the session is the notebook. The skills
`setup-ml-project`, `setup-workspace`, `setup-python-env`, `setup-git`,
`persist-ml-git`, `add-python-package`, `choose-python-library`,
`export-ml-project`, `export-ml-notebook`, `export-ml-site`,
`sync-ml-reports`, `review-ml-choices`, and `model-ml-pipeline` are removed.
`shape-user-idea` and `review-ml-experiment` are now modes of
`manage-ml-backlog`, and `search-ml-literature` is a mode of
`research-ml-practice`.

`skore skills install ml-experimentation` and `skore skills install all`
(or `--all`) install every skill in the catalog.

You can use `uvx` or `pixi exec` to install `skore` and run the installer in
an isolated environment:

```bash
uvx --from skore skore skills install
```

or

```bash
pixi exec --spec skore skore skills install
```

If you prefer `npx`, then you can use:

```bash
npx skills add probabl-ai/skore-skills
```

### Alternative — Claude Code plugin marketplace

If you only use Claude Code and prefer the native plugin flow, this repo is
also a [Claude Code plugin marketplace](https://docs.claude.com/en/docs/claude-code/plugin-marketplaces):

```bash
/plugin marketplace add probabl-ai/skore-skills
```

```bash
/plugin install probabl-skills@probabl-skills
```

`/plugin update` pulls new releases.

## Skills in detail

### Entry

| Skill | Description |
| --- | --- |
| [triage-ml-task](skills/triage-ml-task/SKILL.md) | Session owner: list installed entry skills and ask which to run. |

### ML pipeline lifecycle

| Skill | Description |
| --- | --- |
| [explore-ml-data](skills/explore-ml-data/SKILL.md) | Explore the dataset before designing any model. |
| [frame-ml-problem](skills/frame-ml-problem/SKILL.md) | Record the problem, deployment setting, metric, baseline, and fold count before any model code, in the skore project journal. |
| [build-ml-pipeline](skills/build-ml-pipeline/SKILL.md) | Declare a skrub DataOps graph from the data source to the predictor after framing is locked. |
| [smoke-test-ml-pipeline](skills/smoke-test-ml-pipeline/SKILL.md) | Structural smoke test: prediction count must match the predict-grid row count. |
| [evaluate-ml-pipeline](skills/evaluate-ml-pipeline/SKILL.md) | Evaluate one sklearn-compatible learner with the locked validation scheme and persist structured skore reports, through the running experiment of the skore journal (`exp.run`). |
| [audit-ml-pipeline](skills/audit-ml-pipeline/SKILL.md) | Audit a persisted skore report read-only and produce a reusable digest. |

### Ideas, backlog, and research

| Skill | Description |
| --- | --- |
| [manage-ml-backlog](skills/manage-ml-backlog/SKILL.md) | Show the skore project journal, turn reports and user ideas into experiments that wait aside, and triage them into the backlog. |
| [research-ml-practice](skills/research-ml-practice/SKILL.md) | Literature and web research for an ML methodology concern or a new idea, recorded as one research note (a markdown cell). |

### Helpers

| Skill | Description |
| --- | --- |
| [plot-ml-figure](skills/plot-ml-figure/SKILL.md) | Pick pandas, seaborn, plotly, or matplotlib before writing figure code. |

## Website

The getting-started page lives in `site/` and is published at
<https://probabl-ai.github.io/skore-skills/>.

Build it with the `site` Pixi environment, which provides Node.js:

```bash
pixi run -e site site-build
```

Pull requests that change `site/`, `.catalog.json`, or the Pixi manifest build
the site in CI. GitHub Pages builds it from `main` when those same paths change.
A repo admin turns this on once: Settings → Pages → Source **GitHub Actions**.
If Pages is enabled after that workflow is already on `main`, run the **Pages**
workflow with **Run workflow**. Catalog edits still go through `pixi run check`.
