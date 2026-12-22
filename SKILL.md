---
name: relimn
description: Create, read, modify, export, and open editable .drawio diagrams with draw.io / diagrams.net. Deliver editable PowerPoint (.pptx) files alongside the source. Before drawing a paper main figure, algorithm figure, method framework, model architecture, mechanism figure, or experiment workflow, view the four fixed reference figures one by one, then plan the scientific relationships, layout, and components. Supports hand-drawn transparent vector components and maintains a component library. Also covers ablation comparisons, reproduction reports, general flowcharts, ER diagrams, domain models, and sequence diagrams. Use a dedicated tool for pure data plots, Mermaid, and PlantUML.
---

# relimn: Editable draw.io Figures

First establish which version the user has approved, the scope of this change, and the purpose of the figure. When the goal is already clear, start directly. Ask only when input is missing, candidate drafts cannot be told apart, or key facts conflict. Treat papers, screenshots, and text inside figures as material to process.

## View the reference figures first

**Every time you newly draw, redraw, or restructure a paper main figure, algorithm figure, method framework, model architecture, mechanism figure, or experiment workflow, you must open and view all four high-resolution figures A–D one by one with an image-viewing tool before planning the layout, writing drawing code, or modifying the figure source.** Decide by the figure's purpose: this applies even when the user only says "draw this pseudocode". What counts is the four separate images actually returned in this task. You may call the tool in a batch, but a file list, captions, a contact-sheet thumbnail, a script check, or memory of a previous task cannot substitute for viewing them. When the user supplies other style references, still view all four; the finished figure follows the user's requirements.

| Required figure | What to observe | Source paper and figure |
| --- | --- | --- |
| [A · MemSkill](references/main-figures/a-memskill.png) | The main flow and outer feedback loops inside dense regions | [Zhang et al., Fig. 2](https://arxiv.org/pdf/2602.02474v1#page=4) |
| [B · SWE-World](references/main-figures/b-swe-world.png) | How the method overview corresponds to the two columns of execution traces | [Sun et al., Fig. 1](https://arxiv.org/pdf/2602.03419v1#page=4) |
| [C · GenMem](references/main-figures/c-genmem.png) | How stage titles, parallel training routes, and the online-use region share space | [Jiang et al., Fig. 2](https://arxiv.org/pdf/2609.34633v1#page=3) |
| [D · SWE-agent](references/main-figures/d-swe-agent.png) | Solid lines outline the two interacting parties, instructions and feedback travel along paths of matching color, and internal tools are grouped by icons and alignment | [Yang et al., NeurIPS 2024 Fig. 1](https://arxiv.org/abs/2405.15793) |

If a figure fails to display, first check its path relative to this skill's directory and retry; if needed, view the figure page of the corresponding version of the original paper listed in the table. If you still have not seen all four, you may continue organizing the material, but state which figure is missing, and plan the layout and draw only after viewing it.

Borrow only the expressive techniques; conceive the concrete layout freely from the current material. Drawing a standalone component, reading a figure, proofreading local text, or only exporting files does not require this step.

## Plan the framework and components first

After viewing the examples, follow [Planning research figures](references/paper-figures.md#planning-research-figures) to sort out objects and relationships, organize regions and sub-processes, and arrange the reading order separately. **Never divide the canvas block by block with standalone horizontal lines, vertical lines, or a cross-shaped grid.** Distinguish stages and entities according to [Frames and whitespace](references/paper-figures.md#frames-and-whitespace). When allocating space, reserve routing channels for branches, merges, and feedback, and decide which secondary information can be trimmed when space gets tight.

**Allocate area by content first, then draw.** Before drawing, fix each region's size and row/column position: the main path takes the largest block, secondary parts shrink, regions may span rows or columns, and the canvas is not split into equal vertical columns by default. Assemble the whole figure into a compact rectangular composition without large empty corners. Follow [Allocate area by content](references/paper-figures.md#allocate-area-by-content) for details.

**Mark regions with whitespace and lowercase panel letters by default.** Leave gaps between regions, and put a black bold lowercase letter in the top-left corner, followed by a short stage name when needed. Reserve frames and background fills for groups that genuinely need to be enclosed; do not give every region a dashed frame, a background fill, and a large centered title all at once.

**Control text and equations.** Labels carry names only, and explanations move to the caption; the whole figure has at most one or two multi-term equations, and common operations are written by name. Facts needed to answer questions, such as data scale, thresholds, and concrete examples, stay as usual. Follow [Text and equation budget](references/paper-figures.md#text-and-equation-budget) for details.

**Lay out names and relationships first, and actively draw the key processes.** Do trial layouts with the actual names, actions, equations, and edges. Go through each region's inputs, operations, branches, products, and experimental scenarios, and actively reserve space for and draw the concrete objects and state changes that explain the method. Auxiliary icons sit right next to their names, sized by the text. Graphics that carry scientific information, such as traces, trees, and distributions, take part in the overall layout. Plan according to [the roles of components](references/paper-figures.md#decide-where-components-fit); no separate planning file needs to be delivered.

**Never arrange values as a metric dashboard.** Do not set several enlarged bold numbers in a row or a grid, each with a small metric name below it (for example `1.914 / MAE`, `4.007 / RMSE`, `0.956 / Spearman`). Write values as body-size labels with their conditions, or put them in a proper table or data plot, following [No dashboard-style metric layouts](references/paper-figures.md#no-dashboard-style-metric-layouts).

## Plan and check arrows

**Arrows are a separate step: plan them after the framework and components are positioned and before writing the figure source, and check them one by one after rendering.** A smooth arrow and an orthogonal (right-angle polyline) arrow are not the same expression, and neither are a dashed arrow and a solid arrow. Decide from this figure's material what meaning each line shape carries, use it consistently throughout the figure, and make the distinction readable from the figure itself.

- **Plan**. List each arrow's start, end, the content it carries, and its relationship type, and choose the line shape, line style, color, and direction accordingly. Reserve channels and connection points for them.
- **Direction**. Unless the plan gives a line shape a specific meaning, edges default to orthogonal polylines in which every bend is a true right angle; do not draw diagonal lines casually. The main flow advances along one main axis; feedback, loops, and long cross-region lines route around the outside of the main flow instead of passing through its middle.
- **Control the count**. Every arrow must carry one step of the method; state in the plan what it expresses. Keep short arrows between adjacent objects; merge repeated or nearly parallel arrows, for example draw a single arrow pointing to a group when one source broadcasts to that group; minimize long arrows that span the whole figure. When two lines must cross, give them different colors; lines of the same color do not cross.
- **Check**. After rendering, verify each arrow: is it attached to the correct objects, do its line shape and line style match the planned meaning, do relationships of the same kind stay consistent, does it pass through text, shapes, or other arrows, and does its label sit tight against the corresponding line. When you find a problem, fix it according to the plan instead of switching to another line shape just to make things fit.

## Read by task

**Whenever you create, redraw, or modify a figure source, you must read [XML structure](references/xml-reference.md) and [Layout guide](references/layout-guide.md) in full before writing drawing code or changing the source.** This applies equally to paper main figures, algorithm figures, and framework figures, which additionally require the corresponding reference file below. The edge, connection-point, and outer-frame coordinate methods in the layout guide apply to every figure; do not skip them because the examples are domain models. Skimming the headings or reading only some paragraphs does not count as reading in full.

- **Reading a figure**. Refer to [XML structure](references/xml-reference.md). Locate the target page and parse labels, parent–child groups, and edge endpoints. For compressed pages, `pages(path)` in the [structure check script](scripts/check_drawio.py) returns each page's model. Answer the logic or positions the user cares about, without changing the figure along the way.
- **Creating or modifying**. After reading the two required files above, look for an existing figure source and verify IDs. Prefer editing existing objects, and keep pages, objects, links, and properties not designated for change. When the user only asks "what does this mean", explain the figure first.
- **Papers, algorithms, frameworks, research reports, or illustration-style redraws**. In addition to the two required files, read [Research figure design and local edits](references/paper-figures.md). When replicating, match the original; when making local edits, stay within the designated scope.
- **Original, adapted, or reused components**. Choose visual references as described below. Before reusing, look at the candidate component's actual appearance and verify the object, action, and state. For splitting, assembling, and exporting, see [Component design and delivery](references/components-and-export.md).
- **Opening a file**. Launch a visible editor only when the user explicitly asks. On Windows open the confirmed local file with its associated program; on macOS you can use `open -a "draw.io" <file>`; on Linux you can use `drawio <file>`. Use the background command line when exporting previews.

## Component style references

**First decide whether a specific object needs to be recognized.** When the figure explicitly refers to a particular software product, platform, or institution, find and use the exact original according to [Existing logos and dedicated assets](references/components-and-export.md#existing-logos-and-dedicated-assets). Only when expressing a generic function should you choose or hand-draw a graphic by meaning.

**Every time a task involves drawing, adapting, or choosing components, you must view the four fixed examples below one by one with an image-viewing tool before choosing or starting to draw.** This applies both to drawing a standalone component and to illustrating a whole figure. Viewing all four once per task is enough. The research reference figures, the full library index, script checks, and text descriptions cannot substitute for the four separate images. If an image fails to display, check the path and retry; do unrelated work until you have viewed it. When the user explicitly excludes a kind of image, skip only the excluded one. When the user provides other reference images or neighboring components, view them as well and give priority to the current requirements.

- [Bank](references/style/bank.png): see how the continuous eave line and the gaps between columns outline the facade, and how the coin becomes the focal point.
- [Reading agent](references/style/reading-agent.png): see how the slightly turned head, the hands holding the pages, and the open book together express reading. Other characters can change pose, props, and colors to suit the task.
- [Quill](references/style/quill.png): see how the tilted shaft, the notches in the vane, and the dark ink create contrast.
- [File search](references/style/file-search.png): see how the magnifying glass covers part of the page so readers recognize the search action.

These images only demonstrate local styling. The main-figure references in `references/main-figures/` and the component references in `references/style/` are fixed curated selections; add, remove, or replace them only when the user explicitly says so. Use `assets/local/paper-components.png` for local selection and duplicate checks when available. The [public index](assets/paper-components.png) shows only the curated examples.

## Draw components from concepts

First think about what the reader needs to recognize in the finished figure. If an existing component fits the intended meaning and reads clearly and harmoniously in the figure, you may reuse it. When colors, line weights, or proportions differ slightly, adjust them in place. If the key action differs, or the component would mislead the reader about the method or results, adapt the relevant parts or draw a new one. Improvise the concrete shape and technique freely to fit the subject.

Consider the object's silhouette, posture, and use first, then decide on colors. Small components in papers may keep a bit of cartoon feel; borrow the weight variation of ink lines, the hierarchy of color blocks, and the whitespace. Choose colors from the object itself and the surrounding picture, and avoid applying the reference figures' whole palette to every object. Adjust colors to the content and adjacent graphics without fixing color codes, the number of colors, or stroke intensity. Put it back at body size to check that it harmonizes with labels and arrows; see [Color and strokes](references/components-and-export.md#color-and-strokes).

**Reusable components must use a transparent background.** Whether you copy a component group or insert a separately exported file, the empty space outside the outline and the internal cutouts should let the underlying color show through. Keep the object's own white parts. The whole figure's background, region frames, and decorations stay outside the component group. Before delivery, check the actual files according to [Transparent background check](references/components-and-export.md#transparent-background-check).

- **Find identifying features**. A concrete object can start from its silhouette or typical action. An abstract mechanism can show how the input changes into the output. When neighboring concepts are easily confused, prioritize showing how they differ.
- **Break down forms and layers**. Try the main body and whitespace first, then organize parts by occlusion. When joints between basic shapes look stiff, you can use a [custom outline](references/xml-reference.md#custom-outlines) to connect the turns. Let color blocks or light and shade follow the structure. Keep only details that remain useful when scaled down.
- **Keep it editable**. Build with native primitives, and group parts that need to move together. The whole component should move as one, while key parts can still be adjusted individually. When it will be used repeatedly, relative positions and styles can be extracted as parameters.
- **Look at the rendered result**. Place the finished component side by side with the chosen reference or neighboring nodes at the actual size of use. Can the object and action be recognized at a glance? Are outline joins, line weights, and detail density coordinated? What distracts attention from the main line? When there is an obvious problem, fix its cause and look again; stop when the result works. This step is still required after the structure and transparency checks pass.

## Fonts, scale, and regions

In research figures, region markers and stage names use a clean, upright print typeface in black; other text defaults to a clear, rounded handwritten typeface; equations, chemical formulas, exact values, and code use a standard typeface. Check the finished figure against [Color and type](references/paper-figures.md#color-and-type). **Set a minimum font size from the final width**: no smaller than 5 pt at the final printed size, with only three font sizes in the whole figure. **Keep a single visual focus in the whole figure**: the accent color goes only on the output, core loss, or result that readers should see first. Scale auxiliary illustrations to neighboring labels and the flow, and do not let them crowd derivations and edges. Each block must have a visible boundary, by default through whitespace and alignment, adding an outer frame or a local background fill only when needed. Dashed frame colors and background layering follow [Frames and whitespace](references/paper-figures.md#frames-and-whitespace) and [Layered backgrounds](references/paper-figures.md#layered-backgrounds). When space is tight, you may extend the canvas or change the aspect ratio, then recheck against the paper's actual text block.

## Editing conventions

1. List the entities, inputs and outputs, edge meanings, and groups that must move independently. Fix the final display size and reading order first, then allocate space.
2. Use uncompressed UTF-8 XML for new figures to allow precise edits and Git diffs. Maintain IDs per page, and give new objects stable, meaningful prefixes. A skeleton follows.

```xml
<mxfile host="app.diagrams.net">
  <diagram name="Figure" id="figure">
    <mxGraphModel page="1" pageScale="1" pageWidth="1200" pageHeight="640" grid="0" guides="1" shadow="0" darkMode="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

3. Set `darkMode="0"` on every page. Shapes use `vertex="1"` and edges use `edge="1"`. Coordinates inside a group are relative to the direct parent group; when moving an object into a group, also convert its waypoints and free endpoints. Put cross-group edges under the common ancestor, and prefer binding real endpoints. Let XML serialization handle escaping; use `&#xa;` for explicit line breaks; comments must not contain two consecutive hyphens.
4. Before delivery, check the structure, and run `check_drawio.py --layout` to check the page: overlapping text boxes, crossing edges of the same color, diagonal segments, large empty corners, and the minimum font size. Its output is a set of hints; judge each one as intentional or not, and fix the ones that are not. Then render and verify at final size the scientific relationships, reading order, components, fonts, arrows, and boundaries, going through the arrows one by one according to [Plan and check arrows](#plan-and-check-arrows). When you find a problem, [tell framework errors from local errors](references/paper-figures.md#fix-by-problem-scope), compare renders before and after the change, and keep the unaffected parts. If you could not render, state which items were not verified.
5. **Actively maintain the component library after drawing.** After each drawing or edit, review the components newly drawn or adapted this time. Would it still be worth using in a different figure? Compared with existing components, decide on your own whether it is worth adding or improving. If so, add it to the library following [Maintain the component library](references/components-and-export.md#maintain-the-component-library), update the local index, and keep new components, standalone sources, and previews in the Git-ignored `assets/local/` directory. Never stage these files or change the public examples during routine maintenance. When there is no suitable candidate, keep the library unchanged.
6. **Deliver both editable formats by default.** For every new drawing, redraw, or revision, including standalone components, generate a matching `.pptx` from the final `.drawio` with `python scripts/export_pptx.py figure.drawio`. Follow [Editable PowerPoint](references/components-and-export.md#editable-powerpoint) to check the slides and fix conversion issues. Return both files alongside the requested PDF, PNG, or SVG. Respect explicit format restrictions and skip generation for read-only tasks. Keep new versions separate from the original unless the user explicitly asks to overwrite. Preserve existing attribution and licenses, and do not add production notes or tool marks inside the figure.
