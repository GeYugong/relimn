# Research figure design and local edits

When newly drawing, redrawing, or restructuring a research figure, first view the four original figures one by one according to [View the reference figures first](../SKILL.md#view-the-reference-figures-first), then plan the whole figure.

## Choose the working mode first

| User intent | Delivery judgment |
| --- | --- |
| Replicate, convert to an editable figure | Compare canvas, positions, line breaks, fonts, and line styles. Split out text, arrows, and objects that can move independently. |
| Draw a main figure from a paper, redraw, make it more vivid | First read the caption, methods, results, and relevant appendices. Find the mechanism, key comparisons, and evidence the reader needs to understand, then organize the picture. When only a screenshot is available, stay within the visible facts. |
| Draw an algorithm figure from pseudocode, equations, or steps | Trace one execution and find the initialization, state updates, branch conditions, where loops return, when the loop exits, and what is returned. Draw only relationships the algorithm actually contains. |
| Draw a framework, architecture, or mechanism figure | Find module responsibilities, shared state, interfaces, and dependencies; distinguish parallel branches, stage switches, and feedback. Compare inputs and outputs, and highlight where the key change happens. |
| Make it like a reference figure, keep the previous version's style | Extract the hierarchy, strokes, division of color roles, legend, and information density. Use the current paper's terminology and data; do not transplant the reference figure's experiments, arrow meanings, or conclusions. |
| Extract or newly draw a reusable component from a whole figure | First see how large it is in the final layout and what sits next to it. Group the object with the parts needed to express the action; leave the whole figure's background and region frames in place. When exporting it separately, run the [Transparent background check](components-and-export.md#transparent-background-check). |
| Keep the structure, change only one spot, a few components | Start from the last approved version. Make clear which objects will change and which must not, and keep text, values, tables, and positions. Example: when the user asks to change a paired small figure, replace only that group. |
| Get ideas from several papers | Look at the actual figure pages of the original papers and confirm figure numbers and versions. State which design techniques were adopted and give sources; do not guess layouts from abstracts. |

## Extract information from the material

- Summarize in one sentence the question the figure must answer, then ask whether each piece of content helps answer it. A main figure highlights the method's key contribution, an algorithm figure lets readers trace state changes, and a framework figure lets readers understand how the parts cooperate. Model figures distinguish training from inference, and schematics are labeled separately from measured results.
- Check that the PDF the user specified agrees with nearby source code, tables, and data files. Do not mix different drafts. For values, keep the chart location, dataset, conditions, denominator, direction, error-bar definition, and, where needed, seed information. Recompute derived quantities from unrounded values. Use percentages for relative change and percentage points for the difference between two ratios.
- Characters, components, and edges all carry meaning. A robot can represent an agent, a terminal represents command execution, and a fork represents variants or alternative paths. Dialogue and terminal output come from the material; clearly label fictional operation examples so they do not suggest that an experiment succeeded.
- Quantitative curves, bar lengths, ticks, and confidence intervals in the figure come from verified data or a faithful original figure. When statistical replotting is involved, first make and check the data panel with a suitable scientific plotting workflow, then combine it with the draw.io mechanism schematic. Do not estimate points by hand. Label unmeasured shapes as schematic.

## No dashboard-style metric layouts

**Research figures must not arrange values as a dashboard or promotional-page metric panel.** The typical look is several (commonly three or more) enlarged bold numbers set in a row or a grid, each with a small, light metric name below or beside it, for example `1.914 / MAE`, `4.007 / RMSE`, `0.956 / Spearman`. The following variants are equally forbidden:

- each metric on its own small card, or paired with an icon;
- badges or colored arrows such as `↑12%` or `+3.2 pts` that highlight the numbers;
- a row or column holding only a few large numbers whose font size exceeds the subheadings or module names of the region they sit in.

This layout strips numbers from the conditions that produced them, so readers cannot see the dataset, split, sample size, or comparison baseline; the large type also pulls attention away from the method's main line, and the figure reads like a product promotion page, a typical trace of generative tools.

When the figure needs to give values, write them as follows:

1. **Write them as a sentence or label with their conditions.** Values use body font size and share a line with their conditions. For example `file 03, 3,969 rows: MAE 1.914, RMSE 4.007, Spearman ρ 0.956`.
2. **Keep only the one or two key values needed to answer this figure's question.** Put the other metrics in the caption, the text, or a table.
3. **Place values right next to the object they describe.** For example, write the risk value beside the selected material and the threshold on the tick.
4. **When several metrics or methods must be compared, use a proper table or data plot.** Following [Extract information from the material](#extract-information-from-the-material), first make the data panel with a scientific plotting workflow, then combine it with the mechanism schematic.

Axis ticks, legend values, table cells, and a single value right next to its object are exempt. Check once after rendering: whenever "large number + small metric name" appears in grouped rows, rewrite it in the way above.

## Planning research figures

Conceive the figure from the text, pseudocode, equations, or the user's description. The decisions below can adjust one another; a simple task can be settled in a few lines.

1. **Extract the scientific relationships.** Trace from input to output, and mark each key relationship's start, end, transferred content, and the condition under which it applies. Distinguish data flow, control flow, training updates, feedback, and side-by-side comparisons. When a relationship is ambiguous, go back to the original text. One-way retrieval gets no feedback loop; multi-turn interaction can label "command" and "command output" separately. Objects used only for comparison or statistical pairing get no causal arrows between them.
2. **Organize content in layers.** Divide regions by the stages or mechanisms the reader needs to understand, then place the related operations, states, and evidence in the corresponding regions. Make clear what is primary, what is secondary, and what is shared. A region can be expressed by position and whitespace alone. The number and shape of regions follow the content.
3. **Allocate area by content first, then draw.** See [Allocate area by content](#allocate-area-by-content). Before drawing, write down each region's approximate width-to-height proportions and its row/column position in the grid; the main path takes the largest block first.
4. **Arrange the reading order separately.** Decide where readers enter first, where they understand the key change, and how they finally check the output. Even when an algorithm iterates, readers can first follow one round of computation, then look at the back edges and exit conditions. The order of explanation does not by itself create new data dependencies.
5. **Lay out names and edges first.** Write the actual module names, intermediate products, actions, and equations in each region, and do a trial layout at the final font size. Fix cross-region endpoints, and leave channels for branches, merges, loops, and edge annotations. In parallel, apply [Decide where components fit](#decide-where-components-fit): reserve positions first, then complete the drawing. Control text and equations according to [Text and equation budget](#text-and-equation-budget).
6. **Decide how to trim.** First protect the core mechanism, conditions, directions, and necessary evidence. When crowded, merge repeated explanations, pick representative instances, or move secondary details to the caption. If it is still crowded, reallocate space instead of squeezing things in by shrinking fonts.

Before drawing, walk through the plan once to confirm that inputs reach the corresponding outputs, branches have a basis, and feedback returns to the correct object. Use stable names or IDs to map the plan to the figure source for later adjustment.

### Allocate area by content

**A region's size is decided by the content it carries; the canvas is not split equally by default.** First estimate each region's information content and weight in the method, then decide widths and heights.

- **The main path is largest.** The region carrying the method's main flow or key contribution takes the largest block, usually one half to two thirds of the figure's width. Secondary regions such as auxiliary mechanisms, data sources, and comparison examples shrink and sit beside or below the main path.
- **Assemble the figure on a grid.** Treat the figure as rows and columns; regions may span rows or columns, for example the main path spans two rows on the right while two secondary regions stack on the left. Do not default to several equal-width vertical columns, and do not make all regions the same height.
- **One connected diagram is one region.** Content that shares nodes and edges goes in the same region; splitting it only makes each block smaller and the edges longer. Only genuinely independent content (its own nodes, its own flow) gets its own region.
- **Two blocks do not redraw the same skeleton.** If two regions only highlight different changes on the same structure, merge them into one, draw the shared part once, and annotate the differences in place.
- **Assemble the figure into a compact rectangular composition.** After laying out the regions by content, check whether the four corners and the spaces between regions leave large blank areas. Either adjust region sizes and positions to fill an empty corner, or confirm it is deliberate visual hierarchy. `check_drawio.py --layout` flags large empty corners.

### Text and equation budget

**Labels in the figure carry names, not explanations.** A label is a noun phrase, a symbol, or a short action, for example `Class-balanced residual`, `Key–value retrieval`. Text containing clauses such as `so`, `because`, `to avoid`, or `such that`, or using a whole sentence to explain "why", is caption content and moves to the caption or the text. A label longer than one line (about 6 English words) or reading like a sentence must be shortened. Do not copy sentences from the methods section verbatim into boxes.

- **The whole figure has at most one or two multi-term equations**, reserved for the paper's most central contribution, such as the central loss or the key update rule. Other operations are represented by name, followed by at most one symbol.
- **Common operations are always written by name**, never expanded: softmax and attention, cross-entropy, KL divergence, cosine similarity, normalization, gradient or parameter updates, optimal transport, policy gradient, contrastive loss, and so on.
- **Draw an operation as a primitive when it can be one.** A weighted combination is drawn as a `⊕` node with the weights written on its two input lines; residual addition, gating, averaging, and masking (`⊗` plus the mask it receives) work the same way. All of these need labeled input lines reserved during planning.
- **Keep the values and instances needed to answer questions.** The limit is on explanatory sentences and piles of equations, not on information. Facts such as dataset scale, key thresholds, and concrete input–output examples stay as usual, written as short labels with their conditions; see [No dashboard-style metric layouts](#no-dashboard-style-metric-layouts) for the format.

## Decide where components fit

First find concrete objects that can run through the main line, and draw how they change in the key stages. Then check each region's inputs, actors, operations, branches, products, and comparison conditions. Draw relationships directly whenever they can be drawn clearly. When the library has nothing for a scene, actively decompose, combine, or hand-draw.

For example, to show a planner changing its route choice, let the two decisions share the same map and the same set of exits. Use path thickness for predicted probabilities, endpoint markers for success conditions, and direction for the final choice. One small scene can then convey the choice condition, the prediction, and the consequence. Quantitative encodings need a data basis; label qualitative schematics with their meaning.

- **Help readers recognize names**. With icons hidden, the method should still be readable from names and edges. As with the LM Agent in [SWE-agent Fig. 1](main-figures/d-swe-agent.png) and GenMem's Memory Bank, place the name first, then put a small icon close to the text, usually starting at about one line of text in height. Align by visual center, group the icon with the text so they move together, and share the connection position. When space is tight, shrink, simplify, or remove the icon first instead of giving it a column of its own.
- **Carry scientific information**. When hiding a graphic would lose branches, values, or states, leave space for the smallest detail readers need to identify. For example, an SID tree needs its forks visible, and a spin register needs to be read bit by bit. The same lattice can be expanded on its own when introducing coordination, and shrink with the text when it serves only as an identifying mark next to a material name.

After rendering, check whether any key mechanism is explained entirely by stacked text boxes, arrows, or numbers. If so, go back to the material, find a concrete input, an operation, or a pair of before/after states, and draw it in the corresponding place. If an icon merely repeats the title, draw how things change instead. Simple equations and exact data can stand on their own. Check at the finished size whether text is squeezed or arrows detour, adjust as needed, and do not judge by the number of icons.

**Take the experience distillation on the left of [GenMem Fig. 2](main-figures/c-genmem.png) as an example.** Step 1 distills experience from two kinds of traces, successful and failed. During planning, leave room for `LLM Distillation` between the two downward arrows, and reserve about one line of text height to the left of the `Distilled Experience` label below for a small distillation apparatus drawn later. The entry to step 2 reuses the same shape, so readers recognize the product of the previous step. The icon and the label express the product together, without adding an extra algorithm step.

During planning, consider a component's purpose, position, relative size, matching label, and edge endpoints together. When a suitable graphic already exists, you can note the candidate name; when no shape has been found yet, you can first mark the action or object to be expressed. After the framework is fixed, reuse, adapt, or hand-draw, replacing the temporary placeholder. When rendering, check that each spot expresses the intended meaning, and remove temporary marks. If trial drawing shows that text or edges are already enough, remove the extra component and reclaim the space.

For example, two methods both score candidates: one keeps only the top-scoring item, the other merges several. Let both routes start from the same set of cards; one side moves out the single selected card, while the other joins fragments from several cards. If the two methods differ only in the scoring formula, aligning the corresponding terms makes comparison easier.

If the user specifies using the paper's original graphics first, verify the roles and purposes in the original figure first. Before choosing a technique, see [Component style references](../SKILL.md#component-style-references); for concrete decomposition, see [Component design examples](components-and-export.md#component-design-examples).

## Fix by problem scope

- **Framework errors**. When a key branch is missing, parallel steps are drawn as serial, feedback goes to the wrong object, or a training step is placed in the inference path, go back to the material to correct the relationships and ownership, then rearrange the affected regions and check cross-region connections.
- **Local errors**. When relationships are correct but labels are occluded, arrows run over text, or component proportions are off, adjust only the relevant primitives or routing. Keep the confirmed groups, endpoints, and surrounding layout.
- **Recheck**. After changes, look again at final size, and walk through once along the reading order and once along the actual data flow. Confirm that the key relationships still hold and that local adjustments introduced no new misreadings.

## Frames and whitespace

Organize reading with adjacency, shared baselines, whitespace between groups, and title positions. Never add horizontal, vertical, or cross-shaped lines that serve only to cut blocks apart between subfigures, under each title, or between adjacent modules, even when they are very thin, very light, or dashed. Do not replace dividing lines with full-page cards of equal size.

**Mark regions with whitespace and lowercase panel letters by default.** Leave clear gaps between regions (about 1.5%–2% of the canvas width), and put a black bold lowercase letter `a`, `b`, `c` in the top-left corner of each region, followed by a short stage name when needed. Do not give every region all three layers at once: a dashed frame, a background fill, and a large centered title. Reserve frames and background fills for groups that genuinely need to be enclosed, such as a set of pluggable modules, a sub-process that runs repeatedly, or the two interacting parties. When ownership must be made explicit, the following methods can be mixed.

- **Dashed frames** suit enclosing a stage that spans several operations or a locally expanded scope. GenMem uses dashed lines to separate processes such as training and online use, with the stage name along the outer edge. If dashed lines already carry a specific scientific meaning, avoid ambiguity. **Dashed lines are always neutral dark gray or black**, for example `#36383C` or `#000000`; lighter sub-scopes may use `#7A7A7A`. Dashed lines must never share the color or color family of the fill inside the frame.
- **Solid frames** suit making interacting entities, interfaces, records, or connection endpoints explicit. In SWE-agent, the blue command box connects to the blue path, and the orange feedback box connects to the return path. Use color and direction to show who sends and who receives. A solid line may share the fill's color family, one shade darker than the fill, for example `#FFE6CC` with `#D69A00`, or `#E1D5E7` with `#9573A6`. A black frame on a white fill also works.
- **No frame** suits physical objects with clear outlines, products that change along arrows, and short labels right next to operations. Show belonging through whitespace, alignment, proximity, or a local light fill. SWE-agent's file list and GenMem's trees and traces can all be read directly.
- **Stacked cards** suit a batch of objects of the same kind, such as several traces, several files, or several failure cases. Trace and Failure Case in [MemSkill Fig. 2](main-figures/a-memskill.png) offset 2–4 cards with solid outlines a few pixels toward the bottom right. Use this only when "multiple copies" itself carries meaning; a single object is not stacked.

Try removing one layer of framing. If ownership, order, and flow are still visible, leave it out. If the method cannot be recognized once the long explanations are covered, prefer drawing a concrete scene. For example, a materials screening can run the chemical formula, local coordination, band structure, and selected materials through the whole figure. Check the stoichiometry, and avoid drawing a crystal as an isolated molecule or a prediction as a measured result.

### Layered backgrounds

**Lay background fills only when needed.** By default, regions are separated by whitespace and lowercase panel letters. Give a region a background fill only when it holds many objects whose ownership whitespace alone cannot make clear, or when a stage needs emphasis. When filling, still keep the whole figure's transparent background between stages, and layer as in MemSkill:

1. **Stage**: fill the area the stage occupies with one low-saturation light color. Leave a clear transparent gap between stages so the figure background shows through the seams; do not let stage fills touch one another. By MemSkill's proportions, the gap is about 1%–1.5% of the canvas width, judged by whether it is visible at a glance at the final size. Adjacent stages change hue, with neutral dashed lines.
2. **Sub-scope**: a local area that needs enclosing within a stage uses a light fill one shade deeper or of a different hue, with a thinner neutral dashed line.
3. **Modules and cards**: a fill more saturated than the surrounding background with a solid line of the same color family, or a white fill with a black frame, so modules stand out from the background.

Keep the same lightness and saturation within a level and widen the gap between levels. A figure may fill only one or two regions and leave the rest unfilled.

## Layout vocabulary used in this project

The following is for paper figures and report figures with similar needs. Give priority to the current instructions, the existing template, and the actual column width.

1. **Separate primary from secondary first**. An operation sequence can be a vertical flow; branching experiments can be a fan spreading from a common baseline. Allocate space by each part's information content and importance.
2. **Recheck line by line**. After rendering, check every long line. Delete lines used purely for dividing regions; when grouping is still unclear, adjust spacing and alignment. Keep axes, ticks, data reference lines, necessary horizontal rules in tables, connecting lines, and outlines that represent an entity or a stage's scope, since they carry information.
3. **Give branches a starting point**. Draw short, smooth curves from the common model to the several factors, each with its own exit point. End them at a box edge or icon edge, leaving room for the arrowhead. Outer arcs open wide, inner arcs stay shorter. General flows connect along one main axis, with loops on the periphery. Beyond color, distinguish semantics by direction, line style, or text.
4. **Density comes from relationships**. Put operation names beside their arrows and legends near the related nodes. When increasing density, first compress idle long arrows, repeated titles, and meaningless spacing. Key intermediate steps stated explicitly in the original text can be added.
5. **Components follow meaning**. When the same object appears in different stages, keep the features that identify it and change only the parts that show state or action. Markers such as snowflakes and flames are used only when a frozen or training state has a basis, and come with a legend.

### Color and type

| Role | Starting style |
| --- | --- |
| Stage fills (measured from MemSkill) | Gray `#EDEDED`, blue `#E7F0F6`, green `#E4F1E7`, purple `#F0E7F2`, orange `#FEE3CB`, with neutral dashed lines `#36383C` |
| Sub-scope fills | One shade deeper than the stage or a different hue, for example green `#E7F1E3` inside a blue stage, with a thin black dashed line |
| Module cards | Orange `#FFE6CC` with `#D69A00`, purple `#E1D5E7` with `#9573A6`, green `#D5E7D4` with `#82B366`, or a white fill with a black frame |
| Two research routes (solid frames) | Light blue `#F3F8FE` with border `#6186AE`, light purple `#F9F6FE` with border `#9176B0`. Solid frames only; dashed frames use neutral colors instead |
| Inner frames, common baseline | White fill with `#B5CDE3` or `#C6B7DC`; the common starting point uses `#FFF8E9` with `#D8BE93` |
| Two independent variants of the same factor | A uses `#DEF4F0` with `#096F67`, B uses `#FFEBDD` with `#A2491E`, also labeled A/B |
| Text | Dark blue `#00395F` or dark ink `#162C3A`. Keep three levels on a page: numbering, titles, body |

**Region markers and stage names use a clean, upright print typeface in black**, following the stage titles in [MemSkill Fig. 2](main-figures/a-memskill.png): sans-serif bold (for example Arial or Helvetica, `fontStyle=1`), in black or dark ink `#162C3A`, never italic and never in the stage color. By default they sit in the region's top-left corner, as `a` or `a  Data unification`; a stage with a background fill may also place it centered or along the outer edge.

**Keep a single visual focus in the whole figure.** Choose one accent color and use it only on the object readers should see first, such as the output, core loss, or final result; it can be a highly saturated or dark box, or an arrow leading to the result. Other module fills stay low-saturation and similar in weight. If several blocks use striking colors, tone down the ones that are not the focus to a light color or a white fill.

**Set a minimum font size from the final width.** Text in a paper's body figure is no smaller than 5 pt at the final printed size. With canvas width `W` and the figure's actual width on the page `w` pt, the minimum font size in the source is about `5 × W / w`. For example, a 1600-wide canvas placed in a 504 pt full-width column needs a minimum font size of about 16. The whole figure uses only three font sizes: region markers, labels, and fine notes. When crowded, first cut words or reallocate area instead of squeezing things in with smaller fonts. Check against the source with `check_drawio.py --layout --width-pt`, and recheck the exported PDF with `--pdf --width-pt --min-pt`.

Apart from region markers, in-region subheadings, module names, actions, arrow annotations, and short notes prefer a rounded, legible handwritten typeface. For English, follow step 3 of [GenMem Fig. 2](main-figures/c-genmem.png) by default and use Comic Sans MS to build hierarchy. In-region subheadings use upright bold (`fontStyle=1`), and ordinary notes use regular weight (`fontStyle=0`). Subheadings may use their stage's color. Chinese text can pair a clear handwritten face or YouYuan. Give priority to the typefaces and templates the current task specifies.

Equations, sub- and superscripts, chemical formulas, exact values, ticks, model numbers, and code use an easily legible standard typeface, such as Cambria Math, Calibri, or Consolas. Formal tables keep the original. When handwritten text runs together, drops characters, or becomes confusable at final size, switch that spot to a print typeface. Look at the actually exported figure and the typeset page to check font substitution, line breaks, and spacing.

## Three comparisons that are easy to draw wrong

**Ablation experiments**. Mark the common baseline and the factor each variant changes. Variants that are each compared independently with the baseline get no causal arrows between them. Use plus and minus signs only for genuine additions, removals, or directional metric changes, and avoid implying better or worse with red and green.

**Repeated-experiment pairing**. Following the pairing conditions the paper actually uses, make clear which observations belong to the same pair. State the number of samples, configurations, repetitions, and the total. If a pilot experiment counts toward the first round, avoid double counting. Do not draw success or failure without result data.

**Evaluation replay**. First state what each comparison holds fixed and what alone it changes. The difference between values derived from the main table and recomputed values, and the difference produced by switching the test list, are two kinds of comparison. Mark the start and end for each direction, and keep the original headers, sample definitions, and traceable links.

## Working with papers and slides

- When inserting into a paper, look at the final page. Confirm that the figure number, subfigure letters, caption, in-text references, and links still correspond, and check the column width, boundaries, and minimum font size. When replacing a main figure whose content changed, update the caption within your authorization. When delivering only a standalone figure, you may attach a suggested caption.
- Export a matching [editable PowerPoint file](components-and-export.md#editable-powerpoint) for each finished figure. When inserting it into an existing deck, keep its objects editable.
- Before changing a PPT, locate the slide by its title, current slide order, and a screenshot. Slide numbers may have changed during the presentation. Keep the master, school logo, slide numbers, original figure links, and speaker notes. When the user asks for a single-slide backup, first save the original slide separately, then make the new single slide. When only making an illustration, do not change the whole presentation.
- When continuing an existing presentation style, tables preferably keep their native objects, row and column order, colors, and number formats. Put illustrations in flows, cases, and explanations. Avoid flattening a whole slide into an image. For small changes, compare renders to confirm that the change stays within the designated area.
- Before delivery, check at normal reading size and in a zoomed view. Scaled down, first see whether readers can follow the main line; zoomed in, look for clipping, missing characters, hollow faux-bold glyphs, overlaps, and broken lines. For printing or projection, also confirm that groups can be told apart without relying on color.
