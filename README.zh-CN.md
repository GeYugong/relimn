<p align="center">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</p>

<p align="center">
  <img src="docs/relimn.png" width="148" alt="relimn 羽毛笔与墨水">
</p>

<h1 align="center">relimn</h1>

<p align="center">
  <strong>将论文文本转化为可在 draw.io 和 PowerPoint 中编辑的图示。</strong>
</p>

<p align="center">
  <a href="https://github.com/GeYugong/relimn/releases/latest"><img alt="下载技能包" src="https://img.shields.io/badge/download-relimn.zip-6E5596?style=flat-square"></a>
  <a href="#安装"><img alt="Python 3" src="https://img.shields.io/badge/Python-3-3572A5?style=flat-square"></a>
  <a href="https://www.drawio.com/"><img alt="可编辑的 draw.io 源文件" src="https://img.shields.io/badge/draw.io-editable-E58436?style=flat-square"></a>
  <a href="docs/pipeline.pptx"><img alt="可编辑的 PowerPoint 示例" src="https://img.shields.io/badge/PowerPoint-editable-B7472A?style=flat-square"></a>
  <a href="https://github.com/GeYugong/relimn/tree/benchmark-gallery"><img alt="81 张基准评测图示" src="https://img.shields.io/badge/gallery-81_figures-187A70?style=flat-square"></a>
</p>

<p align="center">
  <a href="#工作流程">工作流程</a> ·
  <a href="#评测结果">评测结果</a> ·
  <a href="#示例">示例</a> ·
  <a href="#安装">安装</a>
</p>

将论文的方法章节、整篇论文或伪代码交给你的智能体。relimn 技能会帮助智能体规划布局，使用原生形状、连接线、文本和可复用的矢量组件绘制方法示意图。每张图都附带一个 `.drawio` 文件和一个可编辑的 `.pptx` 文件。在 PowerPoint 中，你可以修改标签、移动组合对象和调整箭头。

## 工作流程

![智能体阅读源材料、研究示例、规划图示、绘图并检查结果。修正后，交付可编辑的 draw.io 和 PowerPoint 文件，以及 PDF 或 PNG 文件。](docs/pipeline.png)

在 [draw.io](docs/pipeline.drawio) 或 [PowerPoint](docs/pipeline.pptx) 中编辑这张工作流程图。

智能体会研究四张论文配图和四个组件示例，然后梳理依赖关系，并为标签和箭头预留空间。它会对照源材料检查渲染后的图示，并使用 `check_drawio.py --layout` 定位可能存在的元素重叠、连线交叉和字号过小等问题。

## 评测结果

[![九个系统在三项基准测试中的表现。点击查看基准测试与方法的参考文献。](docs/results.png)](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md)

**粉色**标出每列的最高分。**浅黄色**标出每列中仅次于最高分的不同分值，包括所有并列得分。

GPT-6.3 Astra 在每项基准测试中评判了三个任务。AIBench [\[1\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#1-aibench) 衡量四个层级的视觉问题的回答准确率。PaperBananaBench [\[2\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#2-paperbananabench) 将每张图与论文作者的原图进行比较（胜得 100 分，平得 50 分，负得 0 分）。FigureBench [\[3\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#3-figurebench) 采用本地制定的八项评分标准，满分为 10 分。

我们将 relimn 最新的重绘结果与 AutoIllustrate [\[4\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#4-autoillustrate)、FigTree [\[5\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#5-figtree) 和 FigArchitect [\[6\]](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md#6-figarchitect) 此前在相同任务上的运行结果进行了比较。每种基线方法都分别使用 GPT-6.3 Astra 和 Claude Opus 5.5 运行。

[基准测试与方法](https://github.com/GeYugong/relimn/blob/benchmark-gallery/references.md) · [评分数据（CSV）](https://github.com/GeYugong/relimn/blob/benchmark-gallery/scores.csv) · [评测详情](https://github.com/GeYugong/relimn/tree/benchmark-gallery#evaluation) · [带引用链接的 PDF](https://github.com/GeYugong/relimn/raw/main/docs/results.pdf) · [LaTeX](docs/results.tex)

## 示例

以下是从 Codex、Claude Code 和 Antigravity 的重绘结果中精选的五张图。点击拼图可放大查看，或[按任务和系统浏览全部 81 张参与评测的图示](https://github.com/GeYugong/relimn/tree/benchmark-gallery)。

[![relimn 生成的五张图示，涵盖视觉程序合成、AtSpeed、人工监督、因果发现和神经理解](docs/example.png)](docs/example.png)

## 安装

下载 [`relimn.zip`](https://github.com/GeYugong/relimn/releases/latest/download/relimn.zip)，并将其解压到智能体的技能目录中，例如 `~/.codex/skills/` 或 `~/.claude/skills/`。基准评测图库位于独立分支中，不包含在技能包内。

如需获取当前开发版本，请在智能体的技能目录下运行以下命令。

```sh
git clone --depth 1 --single-branch --branch main https://github.com/GeYugong/relimn.git
```

安装 draw.io Desktop，用于预览和导出供发表使用的图示。在智能体的 Python 环境中，安装 PowerPoint 导出工具所需的依赖，以及用于文件检查的 PyMuPDF。

```sh
python -m pip install "python-pptx>=1.0.2,<2" PyMuPDF
```

如需转换已有图示，请在该技能的目录下运行 `python scripts/export_pptx.py figure.drawio`。每个页面都会转换为 `figure.pptx` 中的一张幻灯片。如果该文件已存在，请将其他输出路径作为第二个参数传入。转换后，请检查字体、公式和箭头的走线路径。嵌入的图片仍以图片形式保留。

试着让智能体“阅读这篇论文，并绘制一张可编辑的方法示意图”。完整工作流程请参阅 [SKILL.md](SKILL.md)。

## 测试

```sh
python -B -m unittest discover -s test
```