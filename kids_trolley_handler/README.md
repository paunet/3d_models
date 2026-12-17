# Kid Trolley / Doll Stroller Replacement Handle

Parametric 3D-printable replacement handle modeled for a Bluey-style toy doll umbrella stroller, available in both **FreeCAD 1.1+** and **OpenSCAD**.

The design reproduces the ergonomic curved hook, smooth collar-to-neck transition, recessed side pocket with transverse strengthening rib, blunt finger-stop tip with front grip grooves, raised flat side bosses for a bolt/rivet, and chamfered blind tube bore.

---

## Project Files

| File | Description |
| :--- | :--- |
| [`trolley_handle.FCStd`](./trolley_handle.FCStd) | Native FreeCAD 1.1 document containing the watertight solid (`KidTrolleyHandle`), `Parameters` spreadsheet, and 2D reference profiles. |
| [`trolley_handle.py`](./trolley_handle.py) | Parametric FreeCAD Python script/macro that generates `.FCStd`, `.step`, and `.stl` from the `PARAMS` dictionary. |
| [`trolley_handle.scad`](./trolley_handle.scad) | Customizer-ready OpenSCAD parametric model with matching geometry and parameters. |
| [`trolley_handle.step`](./trolley_handle.step) | Watertight B-Rep STEP export for editing in any CAD software. |
| [`trolley_handle.stl`](./trolley_handle.stl) | Watertight manifold STL mesh oriented flat on `Z = 0` (recessed pocket facing up) ready for slicing. |

### Default Dimensions & Coordinate System
- **Default overall size** (for a `12.0 mm` metal tube): `74.6 × 75.6 × 20.4 mm`, volume `~28.2 cm³`.
- **Origin `(0, 0, 0)`**: center of the bottom collar rim.
- **`+Y`**: upward along the metal stroller tube axis.
- **`-X`**: forward (direction the ergonomic hook curves).
- **`+Z`**: side-to-side thickness axis (recessed pocket faces `+Z`).

---

## Parameters Reference

All dimensions are in **millimeters (mm)** unless noted. Edit `PARAMS` at the top of [`trolley_handle.py`](./trolley_handle.py) or adjust the Customizer sliders in [`trolley_handle.scad`](./trolley_handle.scad).

### Tube Fit
| FreeCAD (`trolley_handle.py`) | OpenSCAD (`trolley_handle.scad`) | Default | Description |
| :--- | :--- | :---: | :--- |
| `TubeOD` | `tube_od` | `12.0` | Outer diameter of the metal stroller tube (measure with calipers; typically `10–13 mm`). |
| `TubeClearance` | `tube_clearance` | `0.4` | Clearance added to `TubeOD` for a smooth slip fit (`0.3–0.5 mm` depending on printer calibration). |
| `CollarWall` | `collar_wall` | `3.0` | Radial wall thickness around the metal tube (beefier than OEM injection-molded wall for 3D-print strength). |
| `CollarLength` | `collar_length` | `32.0` | Straight cylindrical collar sleeve length along the tube axis. |
| `TubeDepth` | `tube_depth` | `28.0` | Blind bore depth inside the collar (keep `< 33 mm` so it stops safely below the curved pocket). |

### Pin / Rivet / Bolt Hole
| FreeCAD (`trolley_handle.py`) | OpenSCAD (`trolley_handle.scad`) | Default | Description |
| :--- | :--- | :---: | :--- |
| `PinHoleDia` | `pin_hole_dia` | `4.2` | Through-hole diameter (`4.2 mm` for M4 bolt/pin, `3.4 mm` for M3). |
| `PinFromBottom` | `pin_from_bottom` | `14.0` | Distance from the bottom edge of the collar to the pin hole center. |
| `PinBossDia` | `pin_boss_dia` | `9.4` | Outer diameter of the raised circular boss around the pin hole. |
| `PinBossProtrude` | `pin_boss_protrude` | `1.0` | Flat boss protrusion beyond the collar OD on each side (provides a flat seat for screw head & nut). |

### Ergonomic Handle Shape
| FreeCAD (`trolley_handle.py`) | OpenSCAD (`trolley_handle.scad`) | Default | Description |
| :--- | :--- | :---: | :--- |
| `HandleScale` | `handle_scale` | `1.0` | Overall scale multiplier for the curved hook profile. |
| `HandleThickness` | `handle_thickness` | `18.0` | Side-to-side grip thickness (matched to collar OD). |
| `EdgeFillet` | `edge_fillet` | `4.8` / `4.4` | Smooth ergonomic rounding radius on non-pocketed grip edges. |
| `PocketRimFillet` | `pocket_rim_fillet` | `2.8` / `2.6` | Crisper rounding radius on the pocketed face rim to preserve clean pocket walls. |

### Side Recessed Pocket & Strengthening Rib
| FreeCAD (`trolley_handle.py`) | OpenSCAD (`trolley_handle.scad`) | Default | Description |
| :--- | :--- | :---: | :--- |
| `PocketDepth` | `pocket_depth` | `7.0` | Depth of the side recess. Set to **`0.0`** for a completely solid, extra-strong handle. |
| `DoubleSidedPocket` | `double_sided_pocket` | `0` | `0` = pocket on `+Z` face only (prints flat without pocket supports); `1` = symmetric pockets on both sides. |
| `RibThickness` | `rib_thickness` | `2.8` | Thickness of the transverse reinforcing rib inside the pocket. |
| `RibInset` | `rib_inset` | `1.0` | How far the rib sits recessed below the outer rim face. |

---

## How to Customize & Regenerate

### 1. Measure Your Stroller First
Use digital calipers on the exposed metal frame tube (or the intact handle on the other side) to measure:
1. **Tube OD** (`TubeOD`)
2. **Pin / rivet hole diameter** (`PinHoleDia`)
3. **Distance from tube end to hole center** (to confirm `TubeDepth` and `PinFromBottom` align with your existing hole in the metal tube!)

> **Tip:** If your metal tube's pin hole is closer to or farther from the top end of the tube than `TubeDepth - PinFromBottom = 14 mm`, adjust `PinFromBottom` or `TubeDepth` so the printed collar hole lines up with the drilled hole in the steel tube when fully seated.

### 2. Regenerate in FreeCAD (CLI)
Edit `PARAMS` at the top of [`trolley_handle.py`](./trolley_handle.py), then run with FreeCAD 1.1.1's bundled Python:

```powershell
& "C:\apps\FreeCAD_1.1.1-Windows-x86_64-py311\FreeCAD_1.1.1-Windows-x86_64-py311\bin\python.exe" "c:\dev\3d\hook_kid\trolley_handle.py"
```

This overwrites `trolley_handle.FCStd`, `trolley_handle.step`, and `trolley_handle.stl` and prints validation checks (`Valid solid: True`, `Solids count: 1`, bounding box, and STL triangle count).

You can also run [`trolley_handle.py`](./trolley_handle.py) directly inside the FreeCAD GUI via **Macro → Macros → Execute**.

### 3. Customize in OpenSCAD
Open [`trolley_handle.scad`](./trolley_handle.scad) in OpenSCAD, open the **Customizer** panel (**Window → Customizer**), adjust the sliders, press **F6** to render, and export STL (**File → Export → Export as STL**).

### Common Presets
- **Maximum strength (solid grip)**: Set `PocketDepth = 0.0` (eliminates side pocket; solid ~`32.5 cm³` handle).
- **Symmetric left/right handles**: Set `DoubleSidedPocket = 1` and `PocketDepth = 5.5` (or mirror the STL along the Z axis in your slicer if printing a mirrored pair with single-sided pockets).
- **Different tube sizes**: Tested watertight for `TubeOD = 10.0`, `12.0`, and `13.0 mm`.

---

## 3D Printing & Assembly Recommendations

- **Build plate orientation**: Lay **flat on its side** as exported in [`trolley_handle.stl`](./trolley_handle.stl), with the **recessed pocket facing UP**.
  - Aligning layers along the curved hook plane maximizes bending strength when a child pushes or pulls on the handle.
  - Keeps the recessed pocket and strengthening rib completely support-free.
  - Only minimal bed-touching support (or none, depending on cooling) is needed under the lower curved edge of the cylindrical collar.
- **Material**: **PETG** (recommended for impact toughness and outdoor durability) or **PLA+**.
- **Slicer settings**:
  - Layer height: `0.2 mm` (or `0.16 mm` for smoother grip fillets)
  - Walls / Perimeters: **4–5 perimeters** (`≥ 1.6–2.0 mm` shell)
  - Infill: **25–40% Gyroid** or Cubic
- **Fastener**: Replace the factory pop-rivet with an **M4 × 25 mm** (or **M3 × 25 mm** if using `PinHoleDia = 3.4`) pan-head / button-head machine screw and a **nyloc locknut** (or cap/acorn nut for child safety so there are no exposed sharp threads).
