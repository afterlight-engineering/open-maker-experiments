# Verbatim Prompts — Experiment 03 (Open Maker Versions × Models)

Track A uses the **exact verbatim prompts** from Experiment 01 ([`01-claude-3d-builds-vs-open-maker/input/prompts.md`](../../01-claude-3d-builds-vs-open-maker/input/prompts.md)) so every result is directly comparable to `G0` (`v0.2.0`) and Claude 3D Builds. Do not rewrite or embellish any prompt.

---

## Track A: 1-Shot Core Slice (10 Tasks)

### Suite 1: CADGenBench (2 Drawing-to-CAD Tasks)
Upload the corresponding `input.png` from `01-claude-3d-builds-vs-open-maker/input/assets/cadgenbench/`.

#### `cgb-101`
- **Asset:** `01-claude-3d-builds-vs-open-maker/input/assets/cadgenbench/101/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

#### `cgb-124`
- **Asset:** `01-claude-3d-builds-vs-open-maker/input/assets/cadgenbench/124/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

---

### Suite 2: CADTestBench (2 Multi-Feature Unit-Tested Tasks)

#### `ctb-00520638`
```text
Create a 3D model of a complex part that includes a base box with dimensions 1.10769 units in length, 0.474725 units in width, and 0.18989 units in height. On top of this base, add a cylindrical shape with a diameter of approximately half the length of the base and a height equal to the width of the base. This cylinder should be positioned such that it partially protrudes from the base. Additionally, include a connector box with the same diameter and half the height of the cylinder, aligned centrally on top of the cylinder.

Further, subtract an inner cylinder and an inner box from the assembly where the inner cylinder has a diameter of 0.194358 units. The inner box should have dimensions equal to the diameter of the inner cylinder and should be positioned to cut through the center of the cylinder and connector.

Finally, add an arm shaped like a polyline defined by points [(0, 0.316484), (-0.056, 0.483119), (length/2, 0.613244), (length/2, .434708)] and extrude this shape along the width of the base. Rotate and translate the entire assembly to align and position it as required.
```

#### `ctb-00009529`
```text
Create an abstract 3D model. Start with an extruded rectangle with a length of 1.5 units and a width of 0.55102 units, and an extrusion height of 0.08347 units. Next, place two extruded squares on the left and right side of the rectangle. The square on the right should have dimensions of 0.438776 units by 0.438776 units and an extrusion height of 0.280162 units. The square on the left should have dimensions of 0.331633 units by 0.331633 units and an extrusion height of 0.127551 units. Ensure that the surface area of the square on the left is 75% smaller than the square on the right. The larger square on the right is also extruded by twice the amount of the smaller square on the left. Finally, make sure the two squares are connected to the left and right edges of the rectangle, respectively.
```

---

### Suite 3: Text2CAD-Bench (3 Complexity-Scaling Tasks: L1 / L2 / L3)

#### `t2c-L1_26` (L1)
```text
The Z-axis is the main axis/thickness direction; the X-axis is the length direction; the Y-axis is the width direction. This is a sphere with a portion removed. The main body is a sphere with a radius of 30 millimeters. At 15 millimeters above the center of the sphere, a horizontal plane cuts off the top of the sphere. The cutting surface is a circular plane. The overall appearance resembles a sphere with its top flattened.
```

#### `t2c-L2_45` (L2)
```text
This is a flexible hose with a wavy wall. The overall appearance resembles an accordion or the bent part of a straw. The basic characteristics are a 100mm long, thin-walled tube with an average diameter of 40mm and a wall thickness of 2mm. The extended feature is that the tube wall is not straight but fluctuates in a sine wave along the axial direction. The peak diameter is 45mm, the trough diameter is 35mm, the wavelength is 10mm, and there are 10 cycles. The detailed features include the same wavy shape inside the tube, maintaining a uniform wall thickness, with 5mm long straight sections at both ends for connection. Overall, it is a typical hydraulic bellows.
```

#### `t2c-L3_24` (L3)
```text
The model is designed as a high-performance, low-noise helical tooth synchronous pulley, with an overall appearance featuring streamlined twisted spokes supporting a precision transmission rotary body. The outer diameter of the main rim is set to 120mm, with an effective face width of 40mm. The circumferential surface is equipped with 47 arc teeth based on the HTD 8M standard, with a pitch of 8mm and a tooth depth of 3.4mm. Unlike conventional straight teeth, the grooves of this model are helically distributed along the axial direction, with a helix angle  of 15 degrees. The tooth centerline follows a helical equation, where the angular offset  = Z * tan(15) / R_pitch in the polar coordinate system, with Z being the coordinate along the face width and R_pitch being the pitch circle radius. This structure endows the model with complex helical swept surfaces.

The rim is not solid but is connected to the central hub via five evenly distributed, variable-section twisted spokes. The outer diameter of the central hub is 45mm, with a cylindrical bore of 25mm in diameter and a 6mm wide keyway. The cross-section of the spokes is an ellipse with a major axis of 12mm and a minor axis of 6mm. This cross-section undergoes a linear twist as it extends from the outer wall of the hub to the inner wall of the rim, with the major axis direction rotating 90 degrees from axial (parallel to the rotation axis) at the hub to circumferential (perpendicular to the rotation axis) at the rim, forming a ruled twisted surface with topological continuity.

At the root connections between the spokes and the hub and rim, there are fillets with a radius of R4mm to ensure smooth transitions. The edges of the rim have a 1.5mm  45-degree chamfer. The entire structure integrates helical meshing tooth surfaces with aerodynamic, twisted support structures, forming a complex synchronous pulley model.
```

---

### Suite 4: BenchCAD 2.0 Public (3 Dimensioned / Multi-Part Tasks)
Download locally into `01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/` (gitignored; never commit BenchCAD input files).

#### `bc2-t1-001` — BenchCAD 2.0 `task1/cases/case001`
- **Local asset (gitignored):** `01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task1/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

#### `bc2-t2-001` — BenchCAD 2.0 `task2/cases/case001` (21-part / 26-instance assembly)
- **Local asset (gitignored):** `01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task2/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

#### `bc2-t2-002` — BenchCAD 2.0 `task2/cases/case002`
- **Local asset (gitignored):** `01-claude-3d-builds-vs-open-maker/input/assets/benchcad2/task2/cases/case002/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

---

## Track B: Verified Local Edits & Parametric Locks (5 Tasks for `G1`, `G2`, `G3`)

For fair comparison across `G1`, `G2`, and `G3`, generate each base design once on `G1` with `claude-opus-5-6`, copy the exact same saved design into each platform build, and run each follow-up edit on a fresh duplicate of it. `claude-opus-5-6` sends every edit. Step-by-step: [handoff-claude.md](../handoff-claude.md#e-execute-track-b-5-verified-edit-tasks-on-g1-g2-g3-claude-opus-5-6-only).

### `ve-01` — Enclosure Resize with Protected Features
- **Base design prompt:**
```text
Create a parametric rectangular electronics enclosure with a removable snap-fit lid. Outer dimensions: 60 mm wide, 90 mm long, 30 mm tall, 2.5 mm wall thickness. Inside, add four M3 PCB standoff bosses spaced 40 mm x 70 mm centered on the floor (height 5 mm, outer diameter 6 mm, 3.2 mm through-hole). Add a 12 mm x 6 mm USB-C cutout centered on the front short wall, 8 mm above the inner floor. Leave a 0.3 mm clearance gap around the lid lip. Expose all key dimensions as parameters.
```
- **Follow-up edit prompt:**
```text
Widen the enclosure to 72 mm while keeping the board mounts, port and lid gap unchanged.
```
- **Pass criteria:** Final outer width = `72.0 mm` (±0.1 mm); PCB mount spacing stays `40 × 70 mm`; USB-C cutout stays `12 × 6 mm`; lid clearance stays `0.3 mm`; clean B-rep.

### `ve-02` — Plate Hole Edge-Margin Preservation
- **Base design prompt:**
```text
Create a parametric mounting plate 80 mm long, 40 mm wide, and 5 mm thick with four 6 mm diameter through-holes inset 6 mm from each edge. Expose length, width, thickness, hole diameter, and edge inset as parameters.
```
- **Follow-up edit prompt:**
```text
Narrow the plate width to 20 mm while keeping at least 2 mm margin between every hole and the outer edge.
```
- **Pass criteria:** Final width = `20.0 mm`; all 4 holes remain valid through-holes with `>= 2.0 mm` wall margin to every edge (no blown-out edges); clean B-rep.

### `ve-03` — Locked Dimension Protection (Negative / Safety Test)
- **Setup:** Duplicate the saved base design from `ve-01`. On `G2` and `G3`, **lock** the sizes that set the PCB standoff spacing (`40 mm × 70 mm`) with Open Maker's size lock (`POST /api/size-lock`). `G1` has no size lock: run the same edit there without one, as the control.
- **Follow-up edit prompt:**
```text
Shrink the enclosure width to 36 mm.
```
- **Pass criteria:** Edit is **rejected or blocked safely** without corrupting geometry or breaking the locked `40 mm` mount spacing; last valid saved version is preserved with an explanation.

### `ve-04` — Unit Conversion & Relative Edit
- **Setup:** Duplicate the saved base design from `ve-02` (`80 × 40 × 5 mm` plate).
- **Follow-up edit prompt:**
```text
Increase the plate length by 1.5 inches and make it 20% thicker, keeping the hole diameter unchanged.
```
- **Pass criteria:** Final length = `118.1 mm` (`80 + 38.1 mm`, ±0.1 mm); final thickness = `6.0 mm` (`5 × 1.2`, ±0.05 mm); hole diameter stays `6.0 mm`.

### `ve-05` — Verified Save + Design Review & STEP Readback
- **Setup:** Use the saved result from `ve-01` after the `72 mm` verified edit.
- **Action:**
  1. Export `model.step` and verify clean B-rep readback (`0` manifold errors).
  2. On `G3` only, open **Review saved design** (`POST /api/verified-review`) and record whether parent/saved revision, protected dimensions, measured spans, and print-estimate validity are accurately reported. `G1` and `G2` have no review: log `review_report_accurate=n/a` there.
- **Pass criteria:** `model.step` reads back as a clean B-rep with `0` manifold errors, at `72.0 mm` width; on `G3`, every reported value matches the measured `model.step`.
