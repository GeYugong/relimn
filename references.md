# Benchmarks and comparison methods

[Results table](https://github.com/GeYugong/relimn#results) · [81 scored figures](README.md) · [Task list](README.md#tasks) · [Scores](scores.csv)

The table reports a nine-task comparison. We sampled three tasks from each benchmark with seed 42. GPT-6.3 Astra judged the rendered figures without system names. The papers below describe the benchmarks and methods. The scores come from our runs.

## Benchmarks

### [1] AIBench

**Can a reader recover the method from the drawing?** AIBench tests whether components appear, how they connect, how stages fit together, and what the whole figure means. For A1–A3, the judge answered 60 multiple-choice questions per system. We pooled answers within each level and averaged the four accuracies with equal weight. The percentage excludes the separate UniPercept aesthetics score.

Z. Liao, K. Jiang, Z. Liu, et al. “[AIBench: Evaluating Visual-Logical Consistency in Academic Illustration Generation](https://arxiv.org/abs/2603.28068).” *arXiv:2603.28068*, 2026. [Evaluation code](https://github.com/ali-vilab/AIBench)

### [2] PaperBananaBench

**How does the generated diagram compare with the paper’s own figure?** For P1–P3, the judge saw the method text, caption and both figures. Faithfulness and readability took priority. Conciseness and aesthetics broke ties. We averaged 100 points for a win, 50 for a tie and 0 for a loss across the three comparisons. A score of 50 can therefore reflect three ties or one win, one tie and one loss.

D. Zhu, R. Meng, Y. Song, et al. “[PaperBanana: Automating Academic Illustration for AI Scientists](https://arxiv.org/abs/2601.23265).” *arXiv:2601.23265*, 2026. [Dataset](https://huggingface.co/datasets/dwzhu/PaperBananaBench)

### [3] FigureBench

**How well does the figure explain the source text?** F1–F3 come from the research-paper subset. Our local rubric uses the text and original figure as references. The judge scored visual quality, expressiveness, professional finish, clarity, logical flow, accuracy, completeness and appropriateness from 0 to 10. The table averages all eight criteria across three figures.

M. Zhu, Z. Lin, Y. Weng, et al. “[AutoFigure: Generating and Refining Publication-Ready Scientific Illustrations](https://openreview.net/forum?id=5N3z9JQJKq).” *ICLR*, 2026. [Dataset](https://huggingface.co/datasets/WestlakeNLP/FigureBench)

## Comparison methods

Each method ran with GPT-6.3 Astra and Claude Opus 5.5. The image model column lists support in the workflow. Scores measure the final images. Editability, runtime and first-attempt success were outside the evaluation. Tool and inference budgets varied, and Astra also generated some of the figures it judged.

### [4] AutoIllustrate

AutoIllustrate builds an editable draw.io diagram, then uses an image model to restyle the rendering. We used medium mode and submitted the enhanced PNG for scoring. The project recommends the following paper for citation.

R. T. Lange, L. Grillotti, Y. Yamada, et al. “[The Agentic Scientist: Orchestrating Coding Agents for Automated Scientific (Co-)Discovery](https://arxiv.org/abs/2610.18933).” *arXiv:2610.18933*, 2026. [Code at af1c9a4](https://github.com/SakanaAI/AutoIllustrate/tree/af1c9a43b8cbcf430089882b8f2b0f05ba25b217)

### [5] FigTree

FigTree splits the layout into a tree of subfigures. It generates and checks small SVG fragments, then assembles them from the leaves up. Our runs allowed a maximum depth of three and up to three repair rounds per level. See the [run notes](README.md#evaluation) for the interrupted A3 repair and P3 assembly.

Y. Liu, D. Dai, C. Liu, et al. “[Figures as Programs: Recursive Generation of Editable Scientific Figures](https://arxiv.org/abs/2609.01006).” *arXiv:2609.01006*, 2026. [Code at 2026f80](https://github.com/yepengliu/FigTree/tree/2026f801072a53cf0418fa8d75b1c72470035a9c)

### [6] FigArchitect

FigArchitect plans the figure hierarchy, builds editable SVG elements with specialized tools and revises the layout after inspecting the render. We ran the full workflow. Its internal review labels did not enter the benchmark scores.

S. Yan, Y. Chang, J. Zhang, et al. “[FigArchitect: Multimodal Agent Policies for Native Editable Scientific Figure Generation](https://arxiv.org/abs/2612.16979).” *arXiv:2612.16979*, 2026. [Code at 9e377f7](https://github.com/SGYSY/FigArchitect/tree/9e377f7617396c3a3ac818d19072ebe65424a148)
