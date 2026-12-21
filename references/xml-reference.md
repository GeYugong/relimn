# XML structure and style reference

This document lists common draw.io shapes, styles, and colors. Some snippets omit irrelevant attributes with ellipses; complete them before use, and make sure IDs are unique within the page and referenced nodes exist.

## XML comment restrictions

**Wrong**
```xml
<!-- Order ---> Customer -->  ❌ Error
<!-- Order ---- Customer --> ❌ Error
```

**Right**
```xml
<!-- Order to Customer -->   ✅ Separate with English word
<!-- Order → Customer -->    ✅ Use arrow symbol
<!-- Order - Customer -->    ✅ Single hyphen is fine
```

Comments may use non-ASCII text such as Chinese, arrow symbols, or a single hyphen. When describing an edge, `to` can join the start and end. The comment body must not contain two consecutive hyphens.

## Basic shapes

### Rectangle

```xml
<mxCell id="box1" value="Label" style="rounded=1;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="120" height="60" as="geometry" />
</mxCell>
```

### Text

```xml
<mxCell id="text1" value="Text content" style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;whiteSpace=wrap;rounded=0;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="100" height="30" as="geometry" />
</mxCell>
```

### Arrow edge

```xml
<mxCell id="edge1" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;" edge="1" parent="1" source="box1" target="box2">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## Extended shapes

### Custom outlines

To merge a wide eave smoothly into a narrow column, you can trace around the outer edge and draw the turns as a single path. The `path_style` below comes from the [component script](../scripts/components.py) and returns a `style` prefix that can be used directly on an `mxCell`. It is available after adding the skill's `scripts` directory to Python's import path.

```python
from components import path_style

style = path_style(80, 32, """
  <move x="0" y="0"/><line x="80" y="0"/><line x="80" y="10"/>
  <quad x1="80" y1="19" x2="70" y2="19"/>
  <curve x1="64" y1="19" x2="66" y2="32" x3="58" y3="32"/>
  <line x="22" y="32"/>
  <curve x1="14" y1="32" x2="16" y2="19" x3="10" y3="19"/>
  <quad x1="0" y1="19" x2="0" y2="10"/><close/>
""") + "fillColor=#B5D9EC;strokeColor=#16354D;strokeWidth=3;"
```

`quad` rounds a turn with one control point, `curve` adjusts the start and end directions with two control points, and the last pair of coordinates is the end point. Use local coordinates inside the viewport; the position and display size in the figure are controlled by `mxGeometry`. Highlights or shadows that need independent adjustment can be drawn as separate primitives in the same group. For simple shapes, just use built-in primitives.

### Dashed arrow

```xml
<mxCell id="edge2" style="edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;dashed=1;" edge="1" parent="1" source="box1" target="box2">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

### Edge label

```xml
<mxCell id="edge-label" value="Label" style="edgeLabel;html=1;align=center;verticalAlign=middle;resizable=0;points=[];" vertex="1" connectable="0" parent="edge1">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

### Swimlane group

```xml
<mxCell id="group1" value="Group Name" style="swimlane;fontStyle=1;startSize=26;fillColor=#fff2cc;strokeColor=#d6b656;" vertex="1" parent="1">
  <mxGeometry x="40" y="80" width="200" height="150" as="geometry" />
</mxCell>
<!-- Child elements use parent="group1" -->
<mxCell id="child1" value="Child Element" style="rounded=1;whiteSpace=wrap;html=1;" vertex="1" parent="group1">
  <mxGeometry x="20" y="40" width="80" height="40" as="geometry" />
</mxCell>
```

### Cylinder database

```xml
<mxCell id="db1" value="DB Name" style="shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=15;fillColor=#d5e8d4;strokeColor=#82b366;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="60" height="80" as="geometry" />
</mxCell>
```

### Stack layout and class diagrams

Use a rectangle with a field list to represent a table in an entity-relationship diagram or a class in a class diagram.

```xml
<mxCell id="class1" value="ClassName" style="swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;collapsible=1;marginBottom=0;fillColor=#dae8fc;strokeColor=#6c8ebf;" vertex="1" parent="1">
  <mxGeometry x="100" y="100" width="160" height="90" as="geometry" />
</mxCell>
<mxCell id="class1-row1" value="+ field1: String" style="text;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;spacingLeft=4;spacingRight=4;overflow=hidden;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;rotatable=0;" vertex="1" parent="class1">
  <mxGeometry y="30" width="160" height="30" as="geometry" />
</mxCell>
<mxCell id="class1-row2" value="+ method(): void" style="text;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;spacingLeft=4;spacingRight=4;overflow=hidden;points=[[0,0.5],[1,0.5]];portConstraint=eastwest;rotatable=0;" vertex="1" parent="class1">
  <mxGeometry y="60" width="160" height="30" as="geometry" />
</mxCell>
```

The header height is set by `startSize`. In this example the header and each row are 30 pixels high, so the total height is 30 + 2 × 30 = 90 pixels. When adding fields, add up the actual row heights.

## Custom properties and metadata

Wrap an `mxCell` in `<object>` to add custom properties to a shape.

```xml
<object label="DB Server" zone="3" type="database" id="db1">
  <mxCell style="shape=cylinder3;whiteSpace=wrap;html=1;fillColor=#d5e8d4;strokeColor=#82b366;" vertex="1" parent="1">
    <mxGeometry x="100" y="100" width="60" height="80" as="geometry" />
  </mxCell>
</object>
```

These properties can add entity names, descriptions, and zone numbers for filtering, searching, or integration with other tools. When reading a figure, take the ID and the display label `label` from the outer `object`, and keep the other custom properties as metadata.

## Custom connection points

Use `points` to specify where edges may attach to a shape.

```xml
style="...;points=[[0,0.5],[1,0.5],[0.5,0],[0.5,1]];"
```

Coordinates are normalized by the shape's width and height. The top-left, top-right, bottom-left, and bottom-right corners are `[0,0]`, `[1,0]`, `[0,1]`, and `[1,1]`, and the center is `[0.5,0.5]`. To allow only the midpoints of the left and right sides, use `points=[[0,0.5],[1,0.5]]`; to allow only the midpoints of the top and bottom sides, use `points=[[0.5,0],[0.5,1]]`.

## Common colors

| Color | Fill `fillColor` | Stroke `strokeColor` | Use |
| --- | --- | --- | --- |
| Blue (default) | #dae8fc | #6c8ebf | Domain layer, main elements |
| Green | #d5e8d4 | #82b366 | Infrastructure layer, completed state |
| Yellow | #fff2cc | #d6b656 | Use case layer, reminders |
| Orange | #ffe6cc | #d79b00 | Emphasis |
| Purple | #e1d5e7 | #9673a6 | Presentation layer |
| Red | #f8cecc | #b85450 | Errors, danger |
| Gray | #f5f5f5 | #666666 | Backgrounds, containers |

## Style properties

| Property | Values and meaning |
| --- | --- |
| `rounded` | 0 for square corners, 1 for rounded corners |
| `whiteSpace` | `wrap` allows automatic line wrapping |
| `html` | 1 enables HTML tags |
| `fillColor` | Fill color, formatted `#RRGGBB` |
| `strokeColor` | Stroke color, formatted `#RRGGBB` |
| `fontStyle` | 0 regular, 1 bold, 2 italic, 3 bold italic |
| `fontSize` | Font size, a number |
| `fontColor` | Text color, formatted `#RRGGBB` |
| `align` | `left`, `center`, or `right` alignment |
| `verticalAlign` | `top`, `middle`, or `bottom` |
| `dashed` | 1 means a dashed line |
| `opacity` | Opacity, from 0 to 100 |

## Edge styles

| Property | Values and meaning |
| --- | --- |
| `edgeStyle` | `orthogonalEdgeStyle` uses orthogonal polylines. Entity-relationship diagrams can use `entityRelationEdgeStyle` so that edges extend horizontally before turning |
| `curved` | 1 means a curve. When specifying control points by hand, combine it with `edgeStyle=none` |
| `rounded` | 1 means smooth transitions at bends |
| `elbow` | `vertical` prefers vertical, `horizontal` prefers horizontal |
| `startArrow`, `endArrow` | Control the start and end respectively. Can be `none`, `classic`, `block`, `oval`, or `diamond` |

### Choose routing by connection side

When both the start and end are on left or right sides, prefer leading the edge out horizontally. As soon as one end attaches to a top or bottom edge, use `edgeStyle=orthogonalEdgeStyle;curved=1` to avoid horizontal detours in vertical layouts.

```xml
<!-- Both left/right faces (e.g. Order → Customer, horizontal) -->
<mxCell id="edge1" style="edgeStyle=entityRelationEdgeStyle;rounded=1;html=1;dashed=1;endArrow=open;endFill=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;" edge="1" parent="1" source="box1" target="box2">
  <mxGeometry relative="1" as="geometry" />
</mxCell>

<!-- Other face combinations (e.g. top/bottom involved) -->
<mxCell id="edge2" style="edgeStyle=orthogonalEdgeStyle;curved=1;html=1;dashed=1;endArrow=open;endFill=0;exitX=0.5;exitY=1;entryX=0.5;entryY=0;" edge="1" parent="1" source="box1" target="box2">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

### Direction of composition

The filled diamond goes on the whole's side. For example, an order consists of order items, so the diamond sits next to the order.

```text
Parent (whole) ◆────── Child (part)

Example: Order ◆────── OrderItem
         (Order contains OrderItem)
```

When the whole is the source, set `startArrow`; when it is the target, set `endArrow`.

```text
When source is the parent: specify ◆ on startArrow
startArrow=diamondThin;startFill=1;endArrow=none;

When target is the parent: specify ◆ on endArrow
endArrow=diamondThin;endFill=1;startArrow=none;
```

A hollow diamond represents aggregation. Setting `startFill` or `endFill` to 1 on the diamond's end gives the filled diamond that represents composition.

## Reading examples

### Extract architecture layers

```xml
<mxCell id="domain-group" value="domain/" style="swimlane;..." />
<mxCell id="usecase-group" value="usecase/" style="swimlane;..." />
<mxCell id="arrow1" source="usecase-group" target="domain-group" edge="1" />
```

Following the color scheme above, an example parse result is as follows.

```text
Layer structure:
- domain/ (blue: #dae8fc) - core layer
- usecase/ (yellow: #fff2cc) - use case layer

Dependencies:
- usecase → domain (depends on)
```

### Extract domain entities and their relationships

```xml
<mxCell id="entity1" value="Order&#xa;Order" style="rounded=1;fillColor=#dae8fc;..." />
<mxCell id="entity2" value="Customer&#xa;Customer" style="rounded=1;fillColor=#dae8fc;..." />
<mxCell id="edge1" source="entity1" target="entity2" style="..." edge="1" />
```

When parsing, list the results separately by entities and relationships.

```text
Entities:
- Order
- Customer

Relationships:
- Order → Customer
```

### Parsing order

1. Read the displayed text from `value`, parsing `&#xa;` as a line break. If there is an outer `object`, read its `label` and custom properties.
2. Restore groups and hierarchy through `parent`.
3. Determine edge direction from `source` and `target`.
4. Combine the legend and `fillColor` to determine each element's layer or category.
