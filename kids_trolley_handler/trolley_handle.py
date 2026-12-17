"""
Parametric Kid Trolley / Doll Stroller Handle Generator for FreeCAD 1.1+
-----------------------------------------------------------------------
Generates a native FreeCAD document (trolley_handle.FCStd) with a Parameters
spreadsheet, plus ready-to-slice STL and STEP exports.

Coordinate system:
  Origin (0, 0, 0) = center of bottom collar opening
  +Y = upward along the metal stroller tube axis
  -X = forward (direction the ergonomic hook curves toward the front of the stroller)
  +Z = outer/pocket side (matches the left-side view in the reference photos)

Run from FreeCAD Python:
    python.exe trolley_handle.py
Or execute directly inside FreeCAD (Macro -> Macros -> Execute).
"""

import os
import FreeCAD as App
import Part
import MeshPart

# =============================================================================
# DEFAULT PARAMETERS (all dimensions in mm)
# Measure your metal tube and rivet/bolt with calipers and adjust here,
# or edit the "Parameters" spreadsheet inside trolley_handle.FCStd.
# =============================================================================
PARAMS = {
    # Tube fit
    "TubeOD": 12.0,           # Outer diameter of metal stroller tube (typically 10-13 mm)
    "TubeClearance": 0.4,     # Print clearance added to TubeOD for slip fit
    "CollarWall": 3.0,        # Radial wall thickness of the mounting collar (beefier than OEM for 3D printing)
    "CollarLength": 32.0,     # Straight collar length along tube axis
    "TubeDepth": 28.0,        # Blind bore depth inside collar (stops safely below curved pocket)

    # Pin / Rivet / Bolt hole through collar
    "PinHoleDia": 4.2,        # Through-hole diameter (4.2 mm = M4 bolt/pin, 3.4 mm = M3)
    "PinFromBottom": 14.0,    # Distance from bottom rim of collar to pin center
    "PinBossDia": 9.4,        # Raised circular boss diameter around pin hole
    "PinBossProtrude": 1.0,   # Flat boss protrusion beyond collar OD on each side

    # Ergonomic curved handle geometry
    "HandleScale": 1.0,       # Overall scale of the curved hook profile (1.0 = ~77 mm tall, ~66 mm reach)
    "HandleThickness": 18.0,  # Side-to-side grip thickness (matched cleanly to collar OD)
    "EdgeFillet": 4.8,        # Smooth ergonomic rounding radius on non-pocketed grip edges
    "PocketRimFillet": 2.8,   # Crisper ergonomic rounding on the pocketed face rim (avoids pocket wall clash)

    # Side recessed pocket & transverse rib (matching original molded design)
    "PocketDepth": 7.0,       # Depth of side recess (set to 0.0 for a completely solid handle)
    "DoubleSidedPocket": 0,   # 0 = pocket on +Z face only (prints flat support-free), 1 = both sides
    "RibThickness": 2.8,      # Thickness of transverse strengthening rib inside pocket
    "RibInset": 1.0,          # How far the rib sits below the outer rim face
}


def make_bspline_wire(points_2d, z=0.0):
    """Build a closed smooth periodic BSpline wire from 2D (x, y) points."""
    vecs = [App.Vector(x, y, z) for x, y in points_2d]
    bs = Part.BSplineCurve()
    bs.interpolate(vecs, PeriodicFlag=True)
    return Part.Wire([bs.toShape()])


def make_handle_profile_wire(scale, collar_r, z=0.0):
    """
    Build the curved hook 2D outer silhouette matching the Bluey stroller handle.
    Uses a single C2-smooth closed periodic BSpline whose lower base tucks smoothly
    inside the circular mounting collar for a seamless neck transition.
    +Y = along tube axis upward; -X = forward (hook bend direction, matching photo).
    """
    s = scale
    cr = collar_r

    pts = [
        # Rounded base tucked smoothly inside the cylindrical collar (Y=20..32)
        (0.0, 20.5),
        (cr * 0.72, 23.5),
        (cr * 0.94, 31.5),
        # Outer back -> shoulder -> top crown
        (cr * 0.96, 39.5 * s),
        (5.6 * s, 51.0 * s),
        (-2.6 * s, 64.0 * s),
        (-17.5 * s, 72.8 * s),
        (-34.0 * s, 75.5 * s),
        (-49.5 * s, 71.2 * s),
        (-59.5 * s, 63.8 * s),
        # Blunt rounded tip with subtle underside finger-stop lip (curvature >= 5.5 mm everywhere)
        (-63.8 * s, 58.6 * s),
        (-65.4 * s, 53.8 * s),
        (-62.5 * s, 49.4 * s),
        (-55.8 * s, 49.2 * s),
        (-50.5 * s, 52.0 * s),
        (-45.0 * s, 56.4 * s),
        # Inner concave palm arch -> smooth entry back into collar
        (-35.0 * s, 57.5 * s),
        (-24.0 * s, 52.5 * s),
        (-14.2 * s, 43.2 * s),
        (-cr * 0.96, 33.0 * s),
        (-cr * 0.72, 23.5),
    ]
    return make_bspline_wire(pts, z=z)


def make_pocket_wire(scale, z=0.0):
    """
    Build the bold recessed channel pocket inset inside the curved arch.
    Leaves a crisp ~3.4 mm outer rim and a thick, smooth rounded inner palm grip.
    """
    s = scale
    pts = [
        (3.8 * s, 38.0 * s),    # rounded lower apex cleanly above tube bore
        (2.0 * s, 49.5 * s),
        (-4.5 * s, 60.5 * s),
        (-17.8 * s, 68.8 * s),
        (-34.0 * s, 71.5 * s),
        (-48.0 * s, 67.4 * s),
        (-55.2 * s, 62.2 * s),  # upper front end right before solid tip knob
        (-53.2 * s, 57.6 * s),
        (-44.8 * s, 61.2 * s),
        (-33.5 * s, 62.6 * s),
        (-20.8 * s, 58.8 * s),
        (-10.8 * s, 51.2 * s),
        (-3.6 * s, 43.2 * s),
    ]
    return make_bspline_wire(pts, z=z)


def build_handle_shape(p):
    """Construct the complete watertight 3D BRep solid for the stroller handle."""
    tube_od = float(p["TubeOD"])
    clearance = float(p["TubeClearance"])
    collar_wall = float(p["CollarWall"])
    collar_len = float(p["CollarLength"])
    tube_depth = float(p["TubeDepth"])
    pin_dia = float(p["PinHoleDia"])
    pin_y = float(p["PinFromBottom"])
    boss_dia = float(p["PinBossDia"])
    boss_protrude = float(p["PinBossProtrude"])
    scale = float(p["HandleScale"])
    thickness = float(p["HandleThickness"])
    fillet_r = float(p["EdgeFillet"])
    rim_fillet_r = float(p["PocketRimFillet"])
    pocket_depth = float(p["PocketDepth"])
    double_sided = int(p["DoubleSidedPocket"]) != 0
    rib_t = float(p["RibThickness"])
    rib_inset = float(p["RibInset"])

    bore_r = 0.5 * (tube_od + clearance)
    collar_r = bore_r + collar_wall
    # Avoid exact tangent degeneracy between flat Z faces of handle and circular collar (Z = ±collar_r)
    half_t = 0.5 * thickness
    if abs(half_t - collar_r) < 0.25:
        half_t = collar_r - 0.3
        thickness = 2.0 * half_t

    # 1. Curved ergonomic handle body (extruded symmetrically around Z=0)
    profile_wire = make_handle_profile_wire(scale, collar_r, z=-half_t)
    profile_face = Part.Face(profile_wire)
    hook_body = profile_face.extrude(App.Vector(0, 0, thickness))

    # Apply ergonomic fillets separately to +Z (pocket side) and -Z (smooth or double-pocket side)
    # Using a crisper rim fillet on pocketed faces ensures clean rim walls around the recessed pocket.
    has_pocket = pocket_depth > 0.5
    r_pos_z = min(rim_fillet_r if has_pocket else fillet_r, half_t - 1.5)
    r_neg_z = min(rim_fillet_r if (has_pocket and double_sided) else fillet_r, half_t - 1.5)

    for z_target, r_val in ((half_t, r_pos_z), (-half_t, r_neg_z)):
        if r_val > 0.4:
            edges = [
                e for e in hook_body.Edges
                if abs(e.BoundBox.ZMin - z_target) < 0.05
                and abs(e.BoundBox.ZMax - z_target) < 0.05
            ]
            if edges:
                # Try requested fillet, stepping down gracefully if user sets an extreme radius
                for factor in (1.0, 0.85, 0.7, 0.55):
                    try:
                        cand = hook_body.makeFillet(r_val * factor, edges)
                        if cand.isValid():
                            hook_body = cand
                            break
                    except Part.OCCError:
                        continue

    # 2. Cylindrical mounting collar along +Y from Y=0 to Y=collar_len
    collar_cyl = Part.makeCylinder(collar_r, collar_len, App.Vector(0, 0, 0), App.Vector(0, 1, 0))
    # Spherical dome at collar top blends smoothly inside the curved neck
    collar_cap = Part.makeSphere(collar_r, App.Vector(0, collar_len, 0))
    collar_solid = collar_cyl.fuse(collar_cap)

    # Neat bottom outer chamfer on collar rim
    rim_edges = [
        e for e in collar_solid.Edges
        if abs(e.BoundBox.YMin) < 0.05 and abs(e.BoundBox.YMax) < 0.05
    ]
    if rim_edges:
        collar_solid = collar_solid.makeChamfer(min(1.0, collar_wall * 0.32), rim_edges)

    # 3. Side rivet / bolt bosses (flat seats on +Z and -Z sides of collar)
    boss_half_len = collar_r + boss_protrude
    boss_cyl = Part.makeCylinder(
        0.5 * boss_dia,
        2.0 * boss_half_len,
        App.Vector(0, pin_y, -boss_half_len),
        App.Vector(0, 0, 1),
    )
    boss_end_edges = [
        e for e in boss_cyl.Edges
        if abs(abs(e.BoundBox.ZMin) - boss_half_len) < 0.05
    ]
    if boss_end_edges:
        boss_cyl = boss_cyl.makeChamfer(0.65, boss_end_edges)

    # Fuse handle body + collar + bosses
    body = hook_body.fuse(collar_solid).fuse(boss_cyl)
    body = body.removeSplitter()

    # 4. Recessed side pocket(s) + transverse strengthening rib (matching photo)
    eff_pocket_depth = min(pocket_depth, half_t - 2.2 if double_sided else thickness - 5.0)
    if eff_pocket_depth > 0.5:
        pocket_wire = make_pocket_wire(scale, z=0.0)
        pocket_face = Part.Face(pocket_wire)

        # Transverse rib located ~1/3 up the pocket, oriented across the arch (matching photo!)
        rib_cx, rib_cy = -2.2 * scale, 50.5 * scale
        rib_angle = 32.0  # degrees: nearly horizontal when stroller tube is tilted at ~33 deg!
        rib_len = 26.0 * scale

        sides = [1, -1] if double_sided else [1]
        for side in sides:
            if side == 1:
                z_start = half_t - eff_pocket_depth
                pocket_cut = pocket_face.extrude(App.Vector(0, 0, eff_pocket_depth + 2.0))
                pocket_cut.translate(App.Vector(0, 0, z_start))

                rib_h = max(1.0, eff_pocket_depth - rib_inset)
                rib_solid = Part.makeBox(
                    rib_len, rib_t, rib_h + 1.0,
                    App.Vector(-0.5 * rib_len, -0.5 * rib_t, z_start - 1.0),
                )
                rib_solid.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rib_angle)
                rib_solid.translate(App.Vector(rib_cx, rib_cy, 0.0))

                pocket_mask = pocket_face.extrude(App.Vector(0, 0, rib_h + 2.0))
                pocket_mask.translate(App.Vector(0, 0, z_start - 1.5))
                rib_trimmed = rib_solid.common(pocket_mask)

                body = body.cut(pocket_cut.cut(rib_trimmed))
            else:
                z_start = -half_t - 2.0
                pocket_cut = pocket_face.extrude(App.Vector(0, 0, eff_pocket_depth + 2.0))
                pocket_cut.translate(App.Vector(0, 0, z_start))

                rib_h = max(1.0, eff_pocket_depth - rib_inset)
                z_rib_bot = -half_t + rib_inset
                rib_solid = Part.makeBox(
                    rib_len, rib_t, rib_h + 1.0,
                    App.Vector(-0.5 * rib_len, -0.5 * rib_t, z_rib_bot),
                )
                rib_solid.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rib_angle)
                rib_solid.translate(App.Vector(rib_cx, rib_cy, 0.0))

                pocket_mask = pocket_face.extrude(App.Vector(0, 0, rib_h + 2.0))
                pocket_mask.translate(App.Vector(0, 0, z_rib_bot - 0.5))
                rib_trimmed = rib_solid.common(pocket_mask)

                body = body.cut(pocket_cut.cut(rib_trimmed))

    # 5. Subtle grip grooves on the front nose of the tip (matching the 2 shallow grooves in photo)
    for g_off in (-1.5, 1.5):
        groove = Part.makeCylinder(
            0.75 * scale,
            thickness * 0.55,
            App.Vector(-65.2 * scale, (54.0 + g_off) * scale, -thickness * 0.275),
            App.Vector(0, 0, 1),
        )
        body = body.cut(groove)

    # 6. Blind tube bore along +Y with entry lead-in chamfer
    bore_cyl = Part.makeCylinder(bore_r, tube_depth + 1.0, App.Vector(0, -1.0, 0), App.Vector(0, 1, 0))
    entry_cone = Part.makeCone(bore_r + 1.0, bore_r, 1.2, App.Vector(0, -0.1, 0), App.Vector(0, 1, 0))
    body = body.cut(bore_cyl).cut(entry_cone)

    # 7. Transverse rivet / bolt through-hole along Z through collar & bosses
    pin_cyl = Part.makeCylinder(
        0.5 * pin_dia,
        2.0 * (boss_half_len + 3.0),
        App.Vector(0, pin_y, -(boss_half_len + 3.0)),
        App.Vector(0, 0, 1),
    )
    body = body.cut(pin_cyl)

    return body.removeSplitter()


def create_freecad_document(out_dir, params=PARAMS):
    """Build native FreeCAD document with Parameters spreadsheet and export STEP + STL."""
    doc = App.newDocument("TrolleyHandle")

    # Add Parameters spreadsheet for reference & documentation inside FreeCAD
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.set("A1", "Parameter")
    sheet.set("B1", "Value")
    sheet.set("C1", "Unit / Notes")

    notes = {
        "TubeOD": "mm - Measure metal tube outer diameter with calipers",
        "TubeClearance": "mm - Added to TubeOD for 3D-print slip fit",
        "CollarWall": "mm - Radial wall thickness around the metal tube",
        "CollarLength": "mm - Straight collar sleeve length",
        "TubeDepth": "mm - Blind bore depth inside collar",
        "PinHoleDia": "mm - Rivet/bolt hole (4.2=M4, 3.4=M3)",
        "PinFromBottom": "mm - Pin hole center distance from bottom rim",
        "PinBossDia": "mm - Raised circular boss around pin hole",
        "PinBossProtrude": "mm - Flat boss protrusion per side",
        "HandleScale": "ratio - Scales curved hook profile (1.0 = ~77mm)",
        "HandleThickness": "mm - Side-to-side grip thickness",
        "EdgeFillet": "mm - Smooth ergonomic rounding on non-pocketed grip face",
        "PocketRimFillet": "mm - Crisper ergonomic rounding on pocketed rim face",
        "PocketDepth": "mm - Side recess depth (0 = completely solid)",
        "DoubleSidedPocket": "0=one side (+Z, prints flat support-free), 1=both sides",
        "RibThickness": "mm - Transverse reinforcing rib thickness",
        "RibInset": "mm - Rib recess below outer rim face",
    }

    for idx, (k, v) in enumerate(params.items(), start=2):
        sheet.set(f"A{idx}", k)
        sheet.set(f"B{idx}", str(v))
        sheet.setAlias(f"B{idx}", k)
        sheet.set(f"C{idx}", notes.get(k, ""))

    # Build the solid shape
    shape = build_handle_shape(params)

    # Native Part::Feature solid (opens cleanly in FreeCAD with zero external proxy warnings)
    feat = doc.addObject("Part::Feature", "KidTrolleyHandle")
    feat.Shape = shape

    # Reference 2D profiles grouped neatly
    grp = doc.addObject("App::DocumentObjectGroup", "ReferenceProfiles")
    bore_r = 0.5 * (params["TubeOD"] + params["TubeClearance"])
    collar_r = bore_r + params["CollarWall"]

    prof_obj = doc.addObject("Part::Feature", "OuterProfile2D")
    prof_obj.Shape = make_handle_profile_wire(params["HandleScale"], collar_r, z=0.0)
    grp.addObject(prof_obj)

    pock_obj = doc.addObject("Part::Feature", "PocketProfile2D")
    pock_obj.Shape = make_pocket_wire(params["HandleScale"], z=0.0)
    grp.addObject(pock_obj)

    doc.recompute()

    # Validate geometry
    print(f"Valid solid: {shape.isValid()}")
    print(f"Solids count: {len(shape.Solids)}")
    print(f"Volume: {shape.Volume / 1000.0:.2f} cm^3")
    bb = shape.BoundBox
    print(f"Bounding Box: X=[{bb.XMin:.1f}, {bb.XMax:.1f}] ({bb.XLength:.1f} mm), "
          f"Y=[{bb.YMin:.1f}, {bb.YMax:.1f}] ({bb.YLength:.1f} mm), "
          f"Z=[{bb.ZMin:.1f}, {bb.ZMax:.1f}] ({bb.ZLength:.1f} mm)")

    # Save FCStd
    fcstd_path = os.path.join(out_dir, "trolley_handle.FCStd")
    doc.saveAs(fcstd_path)
    print(f"Saved FreeCAD document: {fcstd_path}")

    # Export STEP
    step_path = os.path.join(out_dir, "trolley_handle.step")
    shape.exportStep(step_path)
    print(f"Saved STEP: {step_path}")

    # Export STL resting flat on Z=0 for 3D printing (pocket facing UP -> support-free!)
    stl_shape = shape.copy()
    stl_shape.translate(App.Vector(0, 0, -bb.ZMin))
    mesh = MeshPart.meshFromShape(
        Shape=stl_shape,
        LinearDeflection=0.04,
        AngularDeflection=0.12,
        Relative=False,
    )
    stl_path = os.path.join(out_dir, "trolley_handle.stl")
    mesh.write(stl_path)
    print(f"Saved STL: {stl_path} ({mesh.CountFacets} triangles, solid={mesh.isSolid()})")

    App.closeDocument(doc.Name)
    return shape


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    create_freecad_document(out_dir, PARAMS)
