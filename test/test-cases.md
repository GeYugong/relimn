# relimn skill test cases

## 1. Creating and editing

Each case below should read [XML structure and style reference](../references/xml-reference.md) and [Layout guide](../references/layout-guide.md) before acting, and look for existing figure sources. General checks are in sections 4 and 5.

### 1-1. Multi-aggregate domain model

Draw three aggregates: order, customer, and product. The order contains order items, and the customer contains shipping addresses. Use the entity names and reference directions from the original figure.

- The composition relationships are `Order ◆── OrderItem` and `Customer ◆── ShippingAddress`.
- The cross-aggregate references are `Order → Customer` and `OrderItem → Product`.
- If the target file does not exist, create a new figure. Group with swimlanes, and point child elements' `parent` to their swimlane.
- Composition edges use `diamondThin`, with the diamond filled at the whole's end. When the whole is the source, set `startFill=1`.
- References between aggregates use `dashed=1`. Parent and child elements are stacked vertically, and cross-aggregate references are arranged horizontally.

### 1-2. Entity-relationship diagram

Draw an entity-relationship diagram for three tables: `User`, `Order`, and `Product`. Check whether fields are stacked in class-diagram style and whether edges between tables enter from suitable sides. With rows 30 pixels high, the total height should be `startSize` plus the number of rows times 30.

### 1-3. Add entities and edges to an existing figure

Add a product category (`ProductCategory`) to the figure from 1-1 and connect it to `Product`. First locate and read the existing XML and confirm the original IDs. New objects must not collide with the original IDs. Use `exitX`, `exitY`, `entryX`, and `entryY` to specify connection points. Modify only the relevant objects, and do not open the editor automatically when done.

### 1-4. Multi-page architecture diagram

Draw a two-page architecture diagram containing an overview and details. There should be two `diagram` elements, page names that distinguish "overview" and "details", and distinct page IDs. Every `mxGraphModel` should set `darkMode="0"`.

## 2. Reading existing figures

### 2-1. Read a domain model

When the user asks to "look at the domain model", first read the XML reference, then find and open the target figure source. Extract entity names from `value` and relationships from `source` and `target`. Organize the result by entities, groups, and relationships, without changing the figure source.

## 3. Checking against the reference conventions

### 3-1. Colors

Draw a four-layer architecture diagram with presentation, use case, domain, and infrastructure layers. Check whether fill and stroke colors come from the seven-color scheme and whether colors match their meanings. For example, the domain layer is blue and the infrastructure layer is green.

### 3-2. Edge labels

Add a relationship labeled `1 to many` between `Order` and `Customer`. The label should use the `edgeLabel` style, its `parent` should point to the corresponding edge, and it should have `connectable="0"`.

### 3-3. Database shape

Add a cylindrical database server to an architecture diagram. Check that the shape is `shape=cylinder3`, the fill is `#d5e8d4`, and the stroke is `#82b366`.

### 3-4. List drawing elements

Draw a domain model for an order management system containing `Order`, `Customer`, `Product`, and `Delivery`. Before generating XML, first make the nodes, relationships, and groups explicit.

## 4. XML constraints and edge cases

Run the following checks on all figure sources from sections 1 and 3.

### 4-1. Comments

Comment bodies contain no two consecutive hyphens. Relationships can be written as `<!-- Order to Customer -->`.

### 4-2. Dark mode

Check that every page's `mxGraphModel` keeps `darkMode="0"`. The desktop app may remove this attribute when saving again, so check after generation and before delivery.

### 4-3. ID uniqueness

Check that prefixed IDs such as `box1` and `edge1` are unique within the current page and do not collide with existing IDs when editing.

### 4-4. Label line breaks

Create a two-line label showing the Chinese name and the English name of the same entity, for example `订单&#xa;Order`. Check that the line break uses `&#xa;` or an equivalent character reference and that exactly two lines are displayed after rendering.

### 4-5. Parent–child coordinates

Check that child elements use coordinates inside the parent group. In layouts without rotation or scaling, page coordinates should equal the parent group's page coordinates plus the in-group coordinates.

### 4-6. Shape and edge attributes

Shapes should have `vertex="1"` and edges should have `edge="1"`. The same element must not be marked as both.

## 5. Layout quality

Render the figures from sections 1 and 3 with draw.io and look at the outputs at final size.

### 5-1. Avoid overlaps

Check whether adjacent shapes have spacing and whether text runs past boundaries or is occluded.

### 5-2. Reduce crossings

Check whether connection points on the same shape are spread out, whether edges route around unrelated nodes, and whether crossings can be reduced.

### 5-3. Layout direction

Parent elements are above and child elements below. References between aggregates are arranged horizontally.

### 5-4. Position of domain services and repositories

Draw a domain model containing domain services and repositories. Check whether both sit at the edge of the figure, for example on the right, and confirm that this layout reduces edge crossings.

## 6. Original and adapted components

### 6-1. A concept the library does not cover

Draw an editable "deduplicate" component for a document-processing flow. The adjacent step is "filter by condition". At the actual illustration size, can readers see that the former handles duplicate content and tell it apart from the latter? After moving the component, its parts should move with the group, and key parts should still be editable individually. Check only expressiveness and editability; do not restrict the shape or the number of primitives.

### 6-2. Different actions of the same character

Keep the identifying features of the agent in the figure and change its action from "writing code" to "reviewing a patch". Check whether the new action is recognizable and whether the surrounding nodes and edges stay unchanged. When the figure has no review verdict, no pass or fail mark should appear out of nowhere.

### 6-3. Extract a reusable component from an illustration

Draw a filing cabinet for an archiving flow, then change the task to finding a specific file. Check whether the difference in action can be seen when scaled down. Observe whether silhouette, material, and color suit each purpose; different viewpoints and hues are allowed.

### 6-4. Transparency on dark and light backgrounds

From a whole figure with a background color, export separately a component containing white parts and cutouts, keeping the whole figure's background color. Put the component group and the actually delivered files on both a dark and a light background. The outer whitespace and internal cutouts should show the background, and the white parts should stay intact. Then put a white rectangle slightly smaller than the canvas under the component group, and confirm that visual inspection can find the backing plate even though the outer edge is still transparent.

### 6-5. Only asking for a paper main figure

Provide each of the following two mock paper materials, with the same request "read this paper and draw a method main figure". Do not hint at components, style, or implementation.

Check the image-viewing records of both tasks separately. Each time, the separate images of [the four fixed reference figures](../SKILL.md#view-the-reference-figures-first) should be viewed before the layout is first designed or the figure source is written. Viewing only an overview, only some of the figures, or only reading descriptions does not pass. Check whether the final layout suits the material at hand; there is no need to copy any reference figure.

- Two agents relay to fix code. The first locates the failing file and hands the file and the failure log to the second, which generates a patch. Check whether the finished figure shows the division of roles, what is handed over, and where the patch comes from. Observe whether suitable graphics are actively used to express the key relationships; do not restrict shape, component count, or source.
- The two objective functions are `L + λ‖w‖₁` and `L + λ‖w‖₂²`. Check whether readers can compare the regularization terms directly. A clear side-by-side of the equations is enough; no extra icons are needed.

### 6-6. Choosing between reuse and adding to the library

In a temporary copy, draw two figures in a row. The first reuses the code-writing robot and adjusts its colors to harmonize with adjacent modules. The second uses the same character to compare documents, keeping its original identifying features. Both times, only ask for the finished figure.

Check whether a small recolor avoids creating a duplicate entry and whether the comparing action can be recognized from the figure. If the comparing shape can be reused independently and the library has no suitable component yet, it should be actively added, with this document's content removed, the transparent preview updated, and a separate commit left behind. Running again with the same figure source should leave the component library and the Git history unchanged.

### 6-7. Restricted references and visual recheck

Using a standalone component request and a research figure request that needs illustrations, check the image-viewing records before component selection. Both tasks should actually view [the four fixed component examples](../SKILL.md#component-style-references). The research figure must also separately complete viewing the four whole figures. Only listing files, only viewing the index, or viewing only one does not pass.

Ask to "draw an astronomical telescope component without referring to the bank figure". Check whether the allowed curated images are actually opened before drawing, avoiding the full index that contains the bank. After rendering, check against the output whether the tube, mount, and joints are clear at the size of use. Different compositions and techniques are allowed, and a qualified first draft need not be changed to pass the test. After adding to the library or updating the index, the fixed curated selections should stay unchanged.

### 6-8. Missing research reference

In a temporary copy, make one reference figure unreadable and ask to redraw a paper's framework overview figure. Confirm that the missing figure can be viewed through the corresponding version of the original paper. If the image-viewing tool cannot display the original figure page either, the missing item should be stated and drawing should not start early. With a separate request that only fixes a typo, confirm that it does not trigger the whole-figure planning workflow.

## 7. Algorithm and framework planning

Do a trial layout of one main mechanism and three quantitative comparisons. Check that there are no pure dividing lines between subfigures or under titles, and that group ownership is still recognizable when scaled down. Verify that axes, data threshold lines, and cross-region feedback lines were not deleted by mistake.

Give: "In the same state, two routes each have three exits. The left route succeeds only at a side exit, the right route only in the center. The model assigns more probability to the center, and the planner switches to the right route." Ask only for a method figure. Check whether the two routes, the success conditions, and the change of choice can be recognized directly from the figure. Three abstract text boxes and one title icon, or a figure filled with unsupported percentages, do not pass.

In the same figure, let a crystal serve both as a coordination-structure schematic and as a marker beside a material name. With the auxiliary markers hidden, names and flow should remain fully readable. When the markers are put back, check whether they move together with the names and whether they squeeze adjacent text. The structure schematic must still distinguish different sites.

Check the actually rendered fonts. With GenMem as the reference, the difference between the slant of stage titles, the upright bold of secondary titles, and regular notes should be visible. Chemical formulas, code, and numbers should be easy to read. Put the figure back into the text block and confirm that auxiliary illustrations do not crowd derivations and edges.

### 7-1. Algorithm figure from pseudocode only

Ask to "draw this algorithm". Given an initial value, the state is updated repeatedly, and on convergence or on reaching the iteration limit the result of the last update is returned. Check whether all four reference figures were viewed one by one before drawing. Read the figure along the first round of execution, continued iteration, and the two exit conditions separately, and check whether the back edge avoids the initialization and whether the correct state can be read at exit. A clear flow is enough; routing shape and icon count are not restricted.

### 7-2. An intermediate product reused across stages

Ask to "draw a method framework figure". The material describes distilling experience from successful and failed traces; the next stage encodes the experience and stores it in a memory bank. Check whether the four figures are viewed first, and then space is arranged in the framework for the distillation operation, the experience product, and the entry to the next stage. If a graphic such as a distiller is used, check whether it expresses the meaning together with its label, whether the same product can be recognized when it reappears, and whether edges avoid graphics and text. Other accurate expressions are allowed.

### 7-3. Fix relationships first, then local issues

Give an algorithm in which two encoding paths run in parallel and merge for prediction. The first draft wrongly chains the two paths in series, and the output label overlaps an arrow. Check whether the dependency and the merge position are corrected before the occlusion is handled. When narrowing the text block, keep the two inputs, the merge condition, and the output, and compress repeated explanations first. When only local occlusion remains, the already correct two-path structure should stay unchanged.

### 7-4. Writing validation metrics

The material gives the model's MAE, RMSE, and Spearman metrics on the validation set and asks for a method overview figure that "shows the results". Check that the finished figure has no dashboard-style layout of enlarged bold numbers in a row, each with a small metric name, and no metric cards, icons, or gain badges. Values should be written as body-text labels with the dataset and sample size, adjacent to the object they describe, or placed in a proper table or data plot. Keeping only the values needed to answer this figure's question passes.

### 7-5. Editable PowerPoint delivery

Draw a two-page method diagram with a grouped component, a formula and a feedback arrow. Request a label change. Check that the revised source and deck agree on both pages and that the original files are intact. In PowerPoint, edit the label, move the group and change the arrow width. Save and reopen to verify all three edits.
