# Layout guide

For research figures, first fix the relationships, reading order, and component positions according to [Planning research figures](paper-figures.md#planning-research-figures). The aggregate, domain service, and repository examples below apply to domain models; the edge and coordinate methods also apply to other figures.

## Layout principles

### Group by responsibility

Put related elements in the same region. Place aggregate A on the left and aggregate B in the middle, and domain services and repositories on the right.

```text
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ Aggregate A │  │ Aggregate B │  │ Services /  │
│   (left)    │  │  (center)   │  │ Repositories│
│             │  │             │  │  (right)    │
└─────────────┘  └─────────────┘  └─────────────┘
```

### Spread edge connection points

When several lines connect to the same shape, use `exitX` and `exitY` to set the start and `entryX` and `entryY` to set the end. The three settings below draw edges from the top center, the upper left side, and the lower left side respectively.

```xml
<!-- Connect from top -->
exitX=0.5;exitY=0;entryX=0.5;entryY=1

<!-- Connect from upper-left side -->
exitX=0;exitY=0.25;entryX=1;entryY=0.25

<!-- Connect from lower-left side -->
exitX=0;exitY=0.75;entryX=1;entryY=0.75
```

These coordinates are the point's fraction of the shape's width and height. Horizontally, 0, 0.5, and 1 correspond to the left edge, center, and right edge; vertically, 0, 0.5, and 1 correspond to the top edge, center, and bottom edge.

### Arrange parent–child and composition relationships vertically

Put the parent element above and the child element below.

```text
  ┌──────┐
  │Parent│
  └──┬───┘
     │
  ┌──┴───┐
  │ Child│
  └──────┘
```

### Arrange cross-aggregate references horizontally

Place aggregates that reference each other side by side, and prefer straight lines to connect them.

```text
┌──────────┐      ┌──────────┐
│Aggregate │ ───→ │Aggregate │
│    A     │      │    B     │
└──────────┘      └──────────┘
```

### Put domain services and repositories at the edge

Gather domain services and repositories on one side of the figure, for example stacked on the right, to reduce edges that cut across other aggregates.

## Domain model example

```text
┌─────────────────────────────────────────────────────────┐
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────────┐  │
│  │Aggregate │─→│Aggregate │  │  Domain Services      │  │
│  │    A     │  │    B     │  │  · PricingPolicy      │  │
│  │ ┌──────┐ │  │ ┌──────┐ │  │  · StockAllocator    │  │
│  │ │ Root │ │  │ │ Root │ │  └────────────┬──────────┘  │
│  │ └──┬───┘ │  │ └──┬───┘ │               │             │
│  │    │     │  │    │     │  ┌────────────┴──────────┐  │
│  │ ┌──┴───┐ │  │ ┌──┴───┐ │  │  Repositories        │  │
│  │ │Child │ │  │ │Child │ │  │  · OrderRepository    │  │
│  │ └──────┘ │  │ └──────┘ │  │  · ProductRepository  │  │
│  └──────────┘  └──────────┘  └───────────────────────┘  │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │ Legend                                          │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Compute outer-frame coordinates

A child's position is usually recorded relative to its direct parent group. If you draw a separate outer frame on the page layer, convert every target object into the same coordinate system. For ordinary groups without rotation, scaling, or relative anchors, compute as follows.

```
Absolute coordinate = Parent coordinate + Child relative coordinate
```

For several nesting levels, add level by level. When moving an object into a new group, subtract the new parent's page coordinates in reverse. Convert edge waypoints and free endpoints together with it.

### Scope frame for a use case diagram

The top-left corner of the system boundary is (280, 100). The example below lists only the relevant attributes. The two use cases have vertical coordinates 60 and 150 inside the group, and both are 60 high.

```xml
<!-- Parent (system boundary) -->
<mxCell id="uc-boundary" ... parent="1">
  <mxGeometry x="280" y="100" ... />
</mxCell>

<!-- Children (use cases) - relative coordinates from parent -->
<mxCell id="uc1" ... parent="uc-boundary">
  <mxGeometry y="60" height="60" ... />  <!-- relative: y=60~120 -->
</mxCell>
<mxCell id="uc2" ... parent="uc-boundary">
  <mxGeometry y="150" height="60" ... /> <!-- relative: y=150~210 -->
</mxCell>
```

| Use case | Top edge on page | Bottom edge on page |
| --- | --- | --- |
| `uc1` | 100 + 60 = 160 | 160 + 60 = 220 |
| `uc2` | 100 + 150 = 250 | 250 + 60 = 310 |

The two use cases span 160 to 310 vertically on the page. Leaving 10 pixels above and below, the outer frame's top edge is 150, its bottom edge is 320, and its height is 170. The outer frame sits on the page layer, so it uses page coordinates.

```xml
<!-- Scope boundary - specified in absolute coordinates -->
<mxCell id="scope-boundary" ... parent="1">
  <mxGeometry y="150" height="170" ... />  <!-- 160-10 ~ 310+10 -->
</mxCell>
```

After drawing, confirm each object's `parent`, coordinates, and whitespace. If the outer frame also belongs to the system boundary, its top edge's in-group vertical coordinate should become 150 − 100 = 50.
