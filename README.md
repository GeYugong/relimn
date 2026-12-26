<p align="center">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <img src="docs/relimn.png" width="148" alt="relimn quill and ink">
</p>

<h1 align="center">relimn</h1>

<p align="center">
  <strong>Turn paper text into figures you can edit in draw.io and PowerPoint.</strong>
</p>

<p align="center">
  <a href="https://github.com/GeYugong/relimn/releases/latest"><img alt="Download the skill" src="https://img.shields.io/badge/download-relimn.zip-6E5596?style=flat-square"></a>
  <a href="#install"><img alt="Python 3" src="https://img.shields.io/badge/Python-3-3572A5?style=flat-square"></a>
  <a href="https://www.drawio.com/"><img alt="Editable draw.io source" src="https://img.shields.io/badge/draw.io-editable-E58436?style=flat-square"></a>
  <a href="docs/pipeline.pptx"><img alt="Editable PowerPoint example" src="https://img.shields.io/badge/PowerPoint-editable-B7472A?style=flat-square"></a>
  <a href="https://github.com/GeYugong/relimn/tree/benchmark-gallery"><img alt="81 benchmark figures" src="https://img.shields.io/badge/gallery-81_figures-187A70?style=flat-square"></a>
</p>

<p align="center">
  <a href="#how-it-works">Workflow</a> ·
  <a href="#results">Results</a> ·
  <a href="#examples">Examples</a> ·
  <a href="#install">Install</a>
</p>

Give your agent a methods section, a paper, or pseudocode. The relimn skill helps it plan the layout and draw the method with native shapes, connectors, text, and reusable vector components. Each figure comes with a `.drawio` file and an editable `.pptx`. In PowerPoint, you can change labels, move groups, and adjust arrows.

## How it works

![The agent reads the source, studies examples, plans the figure, draws it, and checks the result. After corrections, it delivers editable draw.io and PowerPoint files plus PDF or PNG.](docs/pipeline.png)

Edit the workflow in [draw.io](docs/pipeline.drawio) or [PowerPoint](docs/pipeline.pptx).

The agent studies four paper figures and four component examples, then maps the dependencies and reserves space for labels and arrows. It checks the rendered figure against the source and uses `check_drawio.py --layout` to locate potential overlaps, crossings, and small text.

## Results

[![Nine systems on three benchmarks. Open the benchmark and method references.](docs/results.png)](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md)

**Pink** marks the highest score in each column. **Pale yellow** marks the second-highest distinct score, including ties.

GPT-6.3 Astra judged three tasks per benchmark. AIBench [\[1\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#1-aibench) measures accuracy across four levels of visual questions. PaperBananaBench [\[2\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#2-paperbananabench) compares each diagram with the authors’ figure (100 for a win, 50 for a tie, 0 for a loss). FigureBench [\[3\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#3-figurebench) uses a local eight-criterion rubric scored out of 10.

We compared the latest relimn redraws with earlier runs of AutoIllustrate [\[4\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#4-autoillustrate), FigTree [\[5\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#5-figtree) and FigArchitect [\[6\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#6-figarchitect) on the same tasks. Each baseline ran with GPT-6.3 Astra and Claude Opus 5.5.

[Benchmarks and methods](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md) · [Scores as CSV](https://github.com/GeYugong/relimn/blob/benchmark-gallery/scores.csv) · [Evaluation details](https://github.com/GeYugong/relimn/tree/benchmark-gallery#evaluation) · [PDF with linked citations](https://github.com/GeYugong/relimn/raw/main/docs/results.pdf) · [LaTeX](docs/results.tex)

## Examples

Five selected redraws from Codex, Claude Code, and Antigravity. Click the montage to zoom in, or [browse all 81 evaluated figures by task and system](https://github.com/GeYugong/relimn/tree/benchmark-gallery).

[![Five relimn outputs, including visual program synthesis, AtSpeed, human oversight, causal discovery, and neural comprehension](docs/example.png)](docs/example.png)

## Install

Download [`relimn.zip`](https://github.com/GeYugong/relimn/releases/latest/download/relimn.zip) and extract it into your agent’s skills directory, such as `~/.codex/skills/` or `~/.claude/skills/`. The benchmark gallery lives on its own branch and is excluded from the skill package.

For the current development version, run this command from your agent’s skills directory.

```sh
git clone --depth 1 --single-branch --branch main https://github.com/GeYugong/relimn.git
```

Install draw.io Desktop for previews and publication exports. In the agent’s Python environment, install the PowerPoint exporter dependency and PyMuPDF for file checks.

```sh
python -m pip install "python-pptx>=1.0.2,<2" PyMuPDF
```

To convert an existing diagram, run `python scripts/export_pptx.py figure.drawio` from the skill directory. Each page becomes a slide in `figure.pptx`. Supply a different output path as the second argument if that file already exists. Check fonts, equations, and routed arrows after conversion. Embedded images remain pictures.

Try asking your agent to “Read this paper and draw an editable method figure.” See [SKILL.md](SKILL.md) for the full workflow.

## Tests

```sh
python -B -m unittest discover -s test
```
