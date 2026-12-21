<p align="center"><img src="assets/icon.png" width="96" alt="relimn icon"></p>

# relimn

An agent skill that plans and draws editable draw.io figures for papers: method overviews, algorithm figures, architectures, and mechanism diagrams. Every figure is a native `.drawio` source built from editable primitives and a library of hand-drawn vector components.

![Method figure drawn by Claude Code with relimn](docs/example.png)

## How it works

![relimn pipeline](docs/pipeline.png)

The agent reads the paper, views four reference figures and four component examples, plans relationships, area, components, and arrows, then writes the `.drawio` source. `scripts/check_drawio.py --layout` and a rendered review send framework or local errors back to planning. Components worth reusing go into the library.

## Results

![Benchmark results](docs/results.png)

Three tasks per benchmark, judged by GPT-6.3 Astra. AIBench reports the mean answer accuracy over four levels, PaperBananaBench scores win, tie, and loss against the author's figure as 100, 50, and 0, and FigureBench uses an eight-dimension reference score out of 10. Bold marks the best result in each column and underline the second best. The table source is [docs/results.tex](docs/results.tex).

## Install

Copy this folder into your agent's skills directory as `relimn`, for example `~/.codex/skills/relimn` or `.claude/skills/relimn`. The scripts need Python 3; checking exported PNG, SVG, and PDF files also needs PyMuPDF. Exporting uses draw.io Desktop.

Ask for a figure in plain words, for example "Read this paper and draw an editable method figure." The workflow and rules are in [SKILL.md](SKILL.md).

## Tests

```sh
python -B -m unittest discover -s test
```
