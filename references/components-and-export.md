# Component design, reuse, and delivery

Paths below are relative to the skill directory. At run time, point figure sources and output files to the user's working directory. The scripts use Python 3. PowerPoint export requires python-pptx. The structure check and component assembly depend only on the standard library. Checking exported PNG, SVG, or PDF files additionally requires PyMuPDF.

## Editable PowerPoint

Run the exporter after the final layout check. Keep the source and deck together in the user's output directory. Install the dependency once in the same Python environment.

```sh
python -m pip install "python-pptx>=1.0.2,<2"
python scripts/export_pptx.py /path/to/figure.drawio
```

Each page becomes one slide in `figure.pptx`. The exporter refuses to overwrite files. For a revision, choose a fresh filename for the source and regenerate its matching deck. An optional second path sets the output filename.

- Keep labels editable, preserve component groups and use native shapes and connectors. Routed arrows may be editable paths. Embedded pictures remain individual pictures. Never flatten the whole diagram into a slide image.
- Compare each rendered slide with the final diagram. Check page count, cropping, typefaces, line breaks, subscripts, equations and arrow endpoints. Test a label, a shape or group, and an arrow where present.
- If a stencil, formula or route fails to convert faithfully, rebuild that part with editable PowerPoint objects and recheck it. If a check or conversion remains blocked, identify the affected items when delivering the other files.

## Existing logos and dedicated assets

If readers need to recognize a specific product in the figure, first verify its name, version, and icon. For example, when presenting developers who use VS Code and PyCharm, use the real icons of the two IDEs. When only expressing "editing code", draw a generic editor so as not to imply that the paper used specific software.

Prefer originals supplied by the user, project resources, or verified library entries. When these are missing, look for usable originals in the product's official brand resources or official repository. Prefer vector versions, place them with their original proportions, colors, and clear space, and keep necessary attribution and source information. Keep logos separate from surrounding text and frames, and make sure the file displays offline. If only a bitmap is available, state the delivery format's limitations explicitly.

Do not trace, recolor, or generate look-alike logos to unify a hand-drawn style. When no trustworthy original can be found, first label with the exact name and state which asset is missing. Keep resources used only by the current project inside the project.

## Component design examples

**Look at the silhouette first**. Imagine removing the fills for a moment and check whether the object and action can still be seen. If several characters look like the same template, try changing the viewpoint, center of gravity, or how props overlap, then decide on colors.

**Draw the differences between mechanisms**. Suppose the paper discusses memory retrieval. If the point is "which memory was selected", highlight the selected record in a stack of candidates and let it reappear at the output. If the point is "how multiple memories are merged", keep fragments from different sources recognizable in the output. Before drawing, verify the actual operation in the paper, so the icon does not imply a filtering order, weights, or counts that were never stated.

**Map it onto primitives**. When hand-drawing a component, use the top-left corner as the local origin and contain each `mxCell` in a parent group with `style="group;"`. Simple parts can use ellipses, rounded rectangles, or line segments. When continuous turns are needed, use a [custom outline](xml-reference.md#custom-outlines). Keep parts that can be recolored or reposed individually separate.

### Color and strokes

Colors can come from the object's material, its action, or semantics already present in the figure. Restrain large color areas and use small accent colors as needed. A focal point can also be built purely from light and shade and line work.

[Bank](style/bank.png) uses mint green and gray blue to set off the gold coin. [Quill](style/quill.png) uses coral vanes to echo the deep purple ink, and the slanted shaft breaks the symmetry. [File search](style/file-search.png) uses an ochre folder to set off the cooler lens. All three stay harmonious through strokes and layers of light and shade, while each hue varies with its subject.

Scale it to actual size and look at it beside neighboring text and edges. If it looks like a shiny sticker, try weakening highlights, reducing heavy rounded borders, or lowering the saturation of large color blocks. If the lines look mechanical, refer to the bank's eave line and steps, and keep natural starts and ends of strokes. When the user already has a color scheme or colors carry category or state meanings, give priority to preserving that meaning.

To add a hand-drawn feel, let long edges bend slightly, let stroke ends taper, and leave an offset double stroke in places. Two curves that gradually converge can enclose a narrow color block to draw a stroke with weight variation. When a more exaggerated sketch effect is needed, try a little hatching or strokes that overshoot corners. Keep the main body's center of gravity, connection positions, and text baselines stable. If strokes clump together when scaled down, remove secondary lines first. Chart ticks, data positions, and lines expressing exact relationships are still drawn at their original values.

## Component library

The [public examples](../assets/paper-components.xml) are a draw.io `mxlibrary` file. The first local change creates a working copy in `assets/local/paper-components.xml` with the examples included. Once that file exists, the scripts use it for all reads and writes. In the editor, open it as a local custom shape library to drag components. You can also generate an overview with the script and copy whole groups on the canvas. Preview images are only for selection. Finish a new component in the current figure source first, and judge from the finished figure whether it is worth adding.

```sh
python scripts/components.py list
python scripts/components.py sheet /path/to/figures/components.drawio
python scripts/components.py icon "Quill" /path/to/figures/quill.drawio
```

Each component occupies one entry in the active library. `title` is the unique lookup name and follows a short English object or action name, such as `Bank`, `Quill`, or `File search`. `xml` stores the editable group, and `w`, `h`, and `aspect` describe size and proportions. Use `add` to extract from a figure source; the name may differ from the source file name and the group ID.

Look up names with `list` first; when the library is large, filter by keyword, for example run `python scripts/components.py list | Select-String search` in PowerShell. Check shapes against `assets/local/paper-components.png` when present or the [public examples](../assets/paper-components.png) on a fresh installation, then pass the full name to `icon` or `place`. When the index contains subjects the user excluded, export only the candidates allowed to be viewed.

### Assemble into a new figure or existing group

In the build script, add this skill's `scripts` directory to Python's import path. The example below places two independent components in the same parent group, with editable edges and text. The coordinates passed to `place` are coordinates inside the parent group, and the width is in canvas units; the function returns the new group ID and the proportionally scaled height.

```python
import xml.etree.ElementTree as ET
from components import page, place, write_new

doc, root = page(600, 220, "Repair")
lane = ET.SubElement(root, "mxCell", id="repair", parent="1", vertex="1", style="group;")
ET.SubElement(lane, "mxGeometry", x="40", y="20", width="520", height="180", **{"as": "geometry"})
src, _ = place(root, "File search", "search", 36, 30, 118, parent="repair")
dst, _ = place(root, "Quill", "quill", 372, 34, 108, parent="repair")
edge = ET.SubElement(root, "mxCell", id="write", parent="repair", edge="1",
                     source=src, target=dst, value="Write",
                     style="edgeStyle=none;endArrow=block;strokeWidth=2;fontSize=17;"
                           "exitX=1;exitY=0.5;entryX=0;entryY=0.5;verticalAlign=bottom;")
ET.SubElement(edge, "mxGeometry", relative="1", **{"as": "geometry"})
write_new(doc, "repair.drawio")
```

For an existing figure source, use the `mxGraphModel/root` of the corresponding page. Pass a different `prefix` each time you place the same component; the script renames internal references and scales the group's shapes, control points, and line widths. The parent group's width and height and existing edges still need adjusting to the layout. Keep the original mxfile, page tabs, and metadata; do not replace an existing multi-page file with a new blank canvas. If the input contains compressed content, expand only the pages that need modification and keep other pages as they are.

## Maintain the component library

With this task's text and data removed, what can the component still express on its own? Compare it with existing shapes and think about what work it could save for the next figure. For example, only recoloring a robot usually stays in the original figure. Having it pick up two documents to compare them may be worth adding as a new action. You can also extract only the general-purpose part.

When you can think of other suitable uses and existing components can hardly express it directly, a component drawn for the first time can also be added under an object or action name. If you improved an existing component's recognizability or editability and it still suits its original scenarios, you may update it under its original name. When using external assets, verify the reuse scope and keep necessary attribution.

Prepare the native group to be added in a copy, leaving project-specific data, backing plates, and cross-group edges in the original figure. The following uses the bank as an example; paths are relative to the skill directory, and temporary outputs use new file names.

```sh
python scripts/components.py add "Bank" assets/bank.drawio --group bank-pen
python scripts/components.py icon "Bank" /path/to/tmp/bank.drawio
python scripts/components.py sheet /path/to/tmp/components.drawio
```

`add` reads the only top-level group on the first page by default. For multi-page sources, specify the page number with `--page`; for nested groups or several groups, specify the ID with `--group`. The script checks duplicate names, duplicate shapes, and endpoints outside the group. The person drawing judges the purposes of similar shapes. Add `--replace` only when you really mean to update the entry of the same name.

When the library changes, take components back out of the library and check transparent backgrounds, scaling, and grouping as in the next section. Render the full-page overview generated by `sheet` as a transparent PNG, check names, order, and cropping, then update `assets/local/paper-components.png`. Run `python -B -m unittest discover -s test` and check the Git diff. Keep standalone component sources and exports under `assets/local/`. Do not stage the local library, its index or new components. Change the tracked examples only when the user explicitly selects a component for publication. When nothing changed, there is no need to redraw the index or commit.

## Transparent background check

When drawing a standalone component, omit the `background` of `mxGraphModel` or set it to `none`. When the whole figure has a background color, copy the component group alone to a transparent page for export. Keep fills that belong to the object, such as white paper, casings, and eyes, and avoid batch-removing white by color. If a showcase image with a scene is needed, save it separately and keep the transparent component.

The following commands use a single component as an example. Enable transparent backgrounds explicitly when exporting the required formats. Even if the source has no background color, the exported PNG may still have a white background.

```sh
python scripts/components.py icon "Quill" quill.drawio
drawio --export --format png --transparent --border 3 --output quill.png quill.drawio
drawio --export --format svg --transparent --border 3 --output quill.svg quill.drawio
python scripts/check_drawio.py quill.drawio --component quill.png quill.svg
```

When checking only a standalone figure source, use `--component`, optionally followed by the PNG and SVG files actually delivered. If you also deliver a PDF, add `--pdf quill.pdf`. The script checks the page background color, background images, whether the exported files have visible content, and whether the outer edge has fully transparent pixels.

**Look at the actual outputs on both a light and a dark background.** Even when the outer edge is transparent, a white backing plate or a drawn checkerboard may still hide inside. Check whether the underlying color shows through around the component and in its cutouts, whether outlines have white fringes, and whether the object's own white details are intact. When you find a problem, go back to the corresponding layer in the source, re-export, and check again.

For example, the gaps between the bank's columns should show the background, and the paper's own white in the search icon should be kept.

## Rendering

Look first for draw.io Desktop already installed on the machine or a portable executable available to the project. Do not hard-code temporary paths, user names, or version numbers in figure sources and scripts. Use separate output names. The following is a whole-page example. When exporting standalone components on Windows, keep this background invocation and swap the format and arguments for the transparent export arguments in the previous section.

```powershell
$exe = 'Absolute path of the verified draw.io.exe'
$source = (Resolve-Path -LiteralPath '.\repair.drawio').Path
$out = Join-Path (Get-Location) 'repair.pdf'
if (Test-Path -LiteralPath $out) { throw 'Output already exists; specify a new file name' }
$profile = Join-Path $env:TEMP ("drawio-export-" + (New-Guid))
$arguments = @("--user-data-dir=`"$profile`"", '--disable-gpu', '--disable-update',
               '--export', '--format', 'pdf', '--crop', '--output', "`"$out`"", "`"$source`"")
$p = Start-Process -FilePath $exe -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
if ($p.ExitCode -ne 0 -or !(Test-Path -LiteralPath $out)) { throw 'Export failed; check the source file and tool path' }
```

On macOS or Linux, use the command-line program actually available, for example `drawio --export --format pdf --crop --output repair.pdf repair.drawio`. When aligning to a fixed text block, keep the page size and avoid automatic cropping. For multi-page files, specify the export range explicitly; the expected page count should match the check input.

## Acceptance

```sh
python scripts/check_drawio.py repair.drawio
python scripts/check_drawio.py repair.drawio --pdf repair.pdf --vector --width-pt 396 --min-pt 5
```

- The first command checks plain and compressed pages, locating duplicate IDs, missing references, parent–child cycles, invalid coordinates, missing endpoints, and the dark-mode setting. Exit code 0 means the selected checks passed, 1 means there are items to handle, and 2 means an argument, file, or dependency is wrong.
- In the second command, 396 pt and 5 pt are examples; fill in the target text block and actual requirements. The font size is approximately the font size in the PDF multiplied by the ratio of the typeset width to the PDF's original width. Add `--vector` only when pure vector output is required. When bitmaps are found, first check shadows, gradients, and screenshots; if necessary, replace them with outlines, solid colors, and small highlights.
- After text in a PDF is converted to outlines, there may be no extractable font size. The script cannot judge glyphs, figure meaning, occlusion, or whitespace. Always render the finished output, and check Chinese strokes at reduced size, the baselines of Chinese and Latin text, sub- and superscripts, arrows, legends, and the expected page count. A successful CLI run does not mean the file is usable.
- Alongside the editable `.drawio` and `.pptx`, include a vector PDF for papers or a PNG or SVG for previews as needed. Choose according to actual needs. If a font such as YouYuan shows hollow or missing glyphs after export, first cancel faux bold, switch to an available weight, or replace the font, then re-render. When glyphs must stay identical across machines, convert text to outlines only in the distributed SVG and keep editable text in the source. Do not call an SVG or PDF that contains only a single bitmap a vector figure.
