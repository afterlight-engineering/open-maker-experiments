# Verbatim Prompts — Experiment 01 (30 Standardized Public Tasks)

See [sources.md](sources.md) for dataset provenance, licenses, and why each task was selected.

---

## Suite 1: CADGenBench (5 Drawing-to-CAD Tasks)

Upload the corresponding `input/assets/cadgenbench/<id>/input.png` with the exact prompt below:

### `cgb-101` — CADGenBench Fixture `101`
- **Asset:** `input/assets/cadgenbench/101/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

### `cgb-112` — CADGenBench Fixture `112`
- **Asset:** `input/assets/cadgenbench/112/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

### `cgb-124` — CADGenBench Fixture `124`
- **Asset:** `input/assets/cadgenbench/124/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

### `cgb-135` — CADGenBench Fixture `135`
- **Asset:** `input/assets/cadgenbench/135/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

### `cgb-148` — CADGenBench Fixture `148`
- **Asset:** `input/assets/cadgenbench/148/input.png`
```text
Reproduce the geometry as accurately as possible from the drawing.
```

---

## Suite 2: CADTestBench (3 Multi-Feature Unit-Tested Tasks)

*(Library-specific prefix `Write Python code using CADQuery to create` normalized to `Create` for tool-agnostic fairness; untouched originals are in `input/cadtestbench_3.json`.)*

### `ctb-00520638` — CADTestBench Sample `00520638`
```text
Create a 3D model of a complex part that includes a base box with dimensions 1.10769 units in length, 0.474725 units in width, and 0.18989 units in height. On top of this base, add a cylindrical shape with a diameter of approximately half the length of the base and a height equal to the width of the base. This cylinder should be positioned such that it partially protrudes from the base. Additionally, include a connector box with the same diameter and half the height of the cylinder, aligned centrally on top of the cylinder.

Further, subtract an inner cylinder and an inner box from the assembly where the inner cylinder has a diameter of 0.194358 units. The inner box should have dimensions equal to the diameter of the inner cylinder and should be positioned to cut through the center of the cylinder and connector.

Finally, add an arm shaped like a polyline defined by points [(0, 0.316484), (-0.056, 0.483119), (length/2, 0.613244), (length/2, .434708)] and extrude this shape along the width of the base. Rotate and translate the entire assembly to align and position it as required.
```

### `ctb-00009529` — CADTestBench Sample `00009529`
```text
Create an abstract 3D model. Start with an extruded rectangle with a length of 1.5 units and a width of 0.55102 units, and an extrusion height of 0.08347 units. Next, place two extruded squares on the left and right side of the rectangle. The square on the right should have dimensions of 0.438776 units by 0.438776 units and an extrusion height of 0.280162 units. The square on the left should have dimensions of 0.331633 units by 0.331633 units and an extrusion height of 0.127551 units. Ensure that the surface area of the square on the left is 75% smaller than the square on the right. The larger square on the right is also extruded by twice the amount of the smaller square on the left. Finally, make sure the two squares are connected to the left and right edges of the rectangle, respectively.
```

### `ctb-00037135` — CADTestBench Sample `00037135`
```text
Create a bench by sketching a shape resembling the letter 'h' on the X-Y axis using specific points. The points for the polyline are [(-0.05430806, 0.05735744), (-0.05430806, -0.05851911), (-0.04704762, -0.05851911), (-0.0383351, -0.00217813), (0.00232334, -0.00217813), (0.0116167, -0.06200412), (0.01742505, -0.06200412), (0.01452087, 0.01030982), (-0.02875133, 0.01030982), (-0.0450147, 0.05735744), (-0.05430806, 0.05735744)]. After creating the polyline, close it to form a loop and extrude this sketch along the Z-axis by 0.1016 meters to form the basic shape of the bench. Finally, scale the entire object by a factor of 7.38186180173805, and rotate it first by -90 degrees around the X-axis, and then by -90 degrees around the Z-axis to position it correctly.
```

---

## Suite 3: Text2CAD-Bench (15 Tasks — 5 L1, 5 L2, 5 L3)

Using `geo_prompt_en` (natural geometric description; `pro_prompt_en` is also preserved in `input/text2cad_bench_15.json`).

### `t2c-L1_26` (L1)
```text
The Z-axis is the main axis/thickness direction; the X-axis is the length direction; the Y-axis is the width direction. This is a sphere with a portion removed. The main body is a sphere with a radius of 30 millimeters. At 15 millimeters above the center of the sphere, a horizontal plane cuts off the top of the sphere. The cutting surface is a circular plane. The overall appearance resembles a sphere with its top flattened.
```

### `t2c-L1_27` (L1)
```text
The Z-axis is the main axis/thickness direction; the X-axis is the length direction; the Y-axis is the width direction. This is a thickened rectangular prism at one end. The main body is a strip that is 100 millimeters long, 20 millimeters wide, and 10 millimeters thick. A block 20 millimeters long, 20 millimeters wide, and 30 millimeters high is added to the lower left end as a base. Both are combined into a single unit. The overall structure is an inverted L-shaped cantilever.
```

### `t2c-L1_43` (L1)
```text
The Z-axis is the main axis/thickness direction; the X-axis is the length direction; the Y-axis is the width direction, with units in millimeters (mm). This is a long strip with a C-shaped cross-section, similar to a channel steel. It is formed by removing a rectangular groove 30 mm wide, 20 mm high, and 100 mm long from the top center of a rectangular prism that is 50 mm wide, 30 mm high, and 100 mm long, leaving three sides with wall thickness. The overall structure forms a continuous U-shaped channel.
```

### `t2c-L1_19` (L1)
```text
The Z-axis is the main axis/thickness direction; the X-axis is the length direction; the Y-axis is the width direction. This is a stretched body of a planar figure consisting of two concentric rings with different diameters. The outer ring is a cylindrical tube with an outer diameter of 80mm, an inner diameter of 60mm, and a height of 20mm. The inner ring is a cylindrical tube with an outer diameter of 40mm, an inner diameter of 20mm, and a height of 20mm. The two tubes are placed concentrically with a gap between them, forming two independent concentric cylindrical tube structures.
```

### `t2c-L1_52` (L1)
```text
The part has an overall appearance of a thin rectangular plate with rounded corners, and there is a long oval slot in the middle of the plate. The main base feature is a rectangular plate: with the center of the bottom surface as the origin, the length in the X direction is 120 millimeters, the width in the Y direction is 50 millimeters, and it is extruded to a thickness of 6 millimeters in the positive Z-axis direction. The extended feature is a central long oval through-slot: the center of the slot is at the origin, and the centerline is along the X-axis; the total length of the slot is 80 millimeters, the slot width is 18 millimeters, so the radius of the semicircles at both ends is 9 millimeters, and the slot runs through the thickness of the plate. The detailed feature is that the four corners of the plate are rounded with a fillet radius of 4 millimeters.
```

### `t2c-L2_5` (L2)
```text
A single tube splits into two tubes, with an overall appearance resembling a slingshot-shaped pipe fitting. The main vertical tube has a diameter of 20mm. The extension feature smoothly bifurcates at the top into two branches, each with a diameter of 20mm, forming an angle of 60 degrees. The internal topology at the bifurcation point is a T-structure, requiring smooth transitions between three cylindrical surfaces and ensuring the connectivity of the internal cavity to avoid self-intersections. The entire structure is a Y-shaped T-fitting.
```

### `t2c-L2_32` (L2)
```text
The array units overlap with each other. The overall appearance is petal-like. The main base feature consists of an array of six cylinders, each with a diameter of 20mm, arranged around the origin, with their axes on a circle with a diameter of 20mm. Due to the small diameter of the array circle and the larger diameter of the cylinders, there is significant overlap and interference between adjacent cylinders, and the center may be completely filled or have only very small gaps. After the six cylinders merge, they form a single entity with an outer edge resembling a plum blossom. The overall structure is a plum blossom column.
```

### `t2c-L2_45` (L2)
```text
This is a flexible hose with a wavy wall. The overall appearance resembles an accordion or the bent part of a straw. The basic characteristics are a 100mm long, thin-walled tube with an average diameter of 40mm and a wall thickness of 2mm. The extended feature is that the tube wall is not straight but fluctuates in a sine wave along the axial direction. The peak diameter is 45mm, the trough diameter is 35mm, the wavelength is 10mm, and there are 10 cycles. The detailed features include the same wavy shape inside the tube, maintaining a uniform wall thickness, with 5mm long straight sections at both ends for connection. Overall, it is a typical hydraulic bellows.
```

### `t2c-L2_37` (L2)
```text
The model is a connected structure with a central sphere extending cylinders in six directions. The overall appearance resembles a three-dimensional coordinate axis molecular structure. The main feature is a central sphere with a radius of 20mm. The extended features are six cylindrical cantilevers, each with a diameter of 15mm and a length of 30mm, growing along the positive and negative directions of the X, Y, and Z axes. The detailed features include a blind hole with a diameter of 8mm and a depth of 10mm at the center of the end of each of the six cylinders, and the sphere is solid inside. The entire structure forms a spatial node connector with six external interfaces.
```

### `t2c-L2_35` (L2)
```text
The model studies the "near miss" or partial connection of two cylindrical holes inside. The overall appearance is a cube with holes on its surface. The main feature is a cube with an edge length of 60mm. The detailed features include a through-hole with a diameter of 20mm along the X-axis, with its axis located on the Z=5mm plane; and a through-hole with a diameter of 20mm along the Y-axis, with its axis located on the Z=-5mm plane. Due to the fact that the axes of the two holes are only 10mm apart in the Z-axis direction, and the sum of their radii is 20mm, the two through-holes partially overlap and interconnect inside the cube, forming a complex internal window rather than a simple cross. Overall, it is a cube with eccentrically intersecting internal channels.
```

### `t2c-L3_9` (L3)
```text
The model is a bionic design of a wavy vase/decorative column. The base is a circle with a diameter of 60mm, and the top is a circle with a diameter of 80mm, with a height of 150mm. The transition between the bottom and top is not linear but varies in cross-section with height, changing from a circular shape to a sinusoidal ring with six peaks, and then back to a circular shape. Specifically, at a height of 75mm, the cross-section is a sinusoidal ring with an average diameter of 70mm and a wave amplitude of 5mm (resembling a six-petaled flower shape), with the centerline of one of the peaks strictly aligned with the positive X-axis. The overall surface is generated through lofting, resulting in a smooth and continuous surface that presents an organic flow.
```

### `t2c-L3_15` (L3)
```text
The model is a high-pressure elliptical head tank cover, commonly used in chemical containers. The main body consists of a hemi-ellipsoid and a cylindrical straight section. The key geometric feature is that the inner surface profile of the head is a standard semi-ellipse, with the major axis (diameter direction of the tank) measuring 200mm and the minor axis (depth direction of the head) measuring 100mm (major to minor axis ratio of 2:1). At the bottom of the semi-ellipse, there is a straight cylindrical section with a height of 25mm. The overall wall thickness is uniformly 8mm (offset outward). At the vertex of the ellipsoid, a flange�ӹܷ��������ڰ�װѹ���������������Ҿ��ȡ�

At the vertex of the ellipsoid, a flange with an outer diameter of 40mm, an inner diameter of 30mm, and a height of 30mm is vertically welded for installing a pressure gauge. The material is continuous and uniform.
```

### `t2c-L3_2` (L3)
```text
The model is a high-efficiency corrugated fin heat sink unit. The overall base is a rectangular prism, 100mm long, 50mm wide, and 3mm thick, with the top surface of the base located in the Y=0 plane. Continuous sinusoidal fins are distributed along the length (100mm direction) above the base. The cross-sectional profile of the fins (defined as the centerline of the fin thickness) strictly follows the sine function Y = 5 sin(2��X / 20) + 5 (the original vertical offset adjusted to 5mm to ensure the troughs are tangent to the top surface of the base), with an amplitude of 5mm and a wavelength of 20mm. The fins are stretched 50mm along the Z-axis (width direction), perfectly aligned with the width of the base, and the fin wall thickness is 1mm. The sinusoidal structure consists of 5 complete waveform cycles. The overall structure is a flat base with a thin-walled metal sheet standing on it, shaped with sinusoidal bends to increase the heat exchange area.
```

### `t2c-L3_1` (L3)
```text
The model is an optical surface for a car headlight reflector, with its geometric essence being a paraboloid of revolution. The vertex of the reflective surface is precisely located at the point (100, 75, 0) in the global coordinate system. This paraboloid has a rotation axis that passes through the vertex and is parallel to the X-axis, with the opening facing the positive direction of the X-axis. Its optical properties are uniquely determined by the focal length, with the focus located 50 millimeters in front of the vertex, at the coordinates (150, 75, 0). This means the focal length f of the paraboloid is 50 millimeters (corresponding to the parabolic equation parameter p=100, i.e., the standard equation $Y^2+Z^2 = 200(X-100)$). The entire reflective surface extends along the positive direction of the X-axis, with a total depth of 100 millimeters, extending from the vertex at X=100 to a plane at X=200, forming a circular opening boundary. This surface is used to reflect the light emitted from a point source placed at the focus into a parallel beam.
```

### `t2c-L3_24` (L3)
```text
The model is designed as a high-performance, low-noise helical tooth synchronous pulley, with an overall appearance featuring streamlined twisted spokes supporting a precision transmission rotary body. The outer diameter of the main rim is set to 120mm, with an effective face width of 40mm. The circumferential surface is equipped with 47 arc teeth based on the HTD 8M standard, with a pitch of 8mm and a tooth depth of 3.4mm. Unlike conventional straight teeth, the grooves of this model are helically distributed along the axial direction, with a helix angle �� of 15 degrees. The tooth centerline follows a helical equation, where the angular offset ���� = Z * tan(15��) / R_pitch in the polar coordinate system, with Z being the coordinate along the face width and R_pitch being the pitch circle radius. This structure endows the model with complex helical swept surfaces.

The rim is not solid but is connected to the central hub via five evenly distributed, variable-section twisted spokes. The outer diameter of the central hub is 45mm, with a cylindrical bore of 25mm in diameter and a 6mm wide keyway. The cross-section of the spokes is an ellipse with a major axis of 12mm and a minor axis of 6mm. This cross-section undergoes a linear twist as it extends from the outer wall of the hub to the inner wall of the rim, with the major axis direction rotating 90 degrees from axial (parallel to the rotation axis) at the hub to circumferential (perpendicular to the rotation axis) at the rim, forming a ruled twisted surface with topological continuity.

At the root connections between the spokes and the hub and rim, there are fillets with a radius of R4mm to ensure smooth transitions. The edges of the rim have a 1.5mm �� 45-degree chamfer. The entire structure integrates helical meshing tooth surfaces with aerodynamic, twisted support structures, forming a complex synchronous pulley model.
```

---

## Suite 4: BenchCAD 2.0 Public (7 Drawing-to-CAD Tasks)

*(Download locally into `input/assets/benchcad2/` after accepting terms at https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public — do not commit BenchCAD input files.)*

### `bc2-t1-001` — BenchCAD 2.0 `task1/cases/case001`
- **Local asset (gitignored):** `input/assets/benchcad2/task1/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t1-002` — BenchCAD 2.0 `task1/cases/case002`
- **Local asset (gitignored):** `input/assets/benchcad2/task1/cases/case002/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t2-001` — BenchCAD 2.0 `task2/cases/case001`
- **Local asset (gitignored):** `input/assets/benchcad2/task2/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t2-002` — BenchCAD 2.0 `task2/cases/case002`
- **Local asset (gitignored):** `input/assets/benchcad2/task2/cases/case002/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t3-001` — BenchCAD 2.0 `task3/cases/case001`
- **Local asset (gitignored):** `input/assets/benchcad2/task3/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t3-002` — BenchCAD 2.0 `task3/cases/case002`
- **Local asset (gitignored):** `input/assets/benchcad2/task3/cases/case002/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```

### `bc2-t4-001` — BenchCAD 2.0 `task4/cases/case001`
- **Local asset (gitignored):** `input/assets/benchcad2/task4/cases/case001/input/`
```text
Reproduce the exact 3D CAD part/assembly from the attached engineering drawing, matching all labeled dimensions and features.
```
