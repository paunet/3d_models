// =============================================================================
// Parametric Kid Trolley / Doll Stroller Handle (OpenSCAD)
// Matches the Bluey toy doll stroller curved ergonomic handle.
// All dimensions are in millimeters (mm).
// =============================================================================

/* [Tube Fit] */
// Outer diameter of the metal stroller tube (measure with calipers, typically 10-13 mm)
tube_od = 12.0; // [8:0.2:18]
// Print clearance added to tube_od for a smooth slip fit
tube_clearance = 0.4; // [0:0.05:1.0]
// Radial wall thickness of the mounting collar
collar_wall = 3.0; // [2.0:0.2:5.0]
// Straight collar sleeve length along tube axis
collar_length = 32.0; // [22:1:42]
// Blind bore depth inside collar (keep < 33 mm so it stays below the curved pocket)
tube_depth = 28.0; // [18:1:33]

/* [Pin / Bolt Hole] */
// Through-hole diameter (4.2 mm for M4 bolt/pin, 3.4 mm for M3)
pin_hole_dia = 4.2; // [2.5:0.1:6.5]
// Distance from bottom rim of collar to pin hole center
pin_from_bottom = 14.0; // [8:0.5:24]
// Raised circular boss outer diameter around pin hole
pin_boss_dia = 9.4; // [6:0.2:14]
// Flat boss protrusion per side beyond collar OD
pin_boss_protrude = 1.0; // [0:0.2:3.0]

/* [Handle Shape] */
// Overall scale of the curved hook profile (1.0 = ~75 mm tall x 75 mm reach)
handle_scale = 1.0; // [0.75:0.05:1.35]
// Side-to-side grip thickness
handle_thickness = 18.0; // [14:0.5:26]
// Smooth ergonomic edge rounding on back (-Z) face
edge_fillet = 4.4; // [1.0:0.2:6.0]
// Crisper ergonomic edge rounding on pocket (+Z) face
pocket_rim_fillet = 2.6; // [0.5:0.2:4.0]

/* [Recessed Pocket & Rib] */
// Side pocket depth (set to 0 for a completely solid handle)
pocket_depth = 7.0; // [0:0.5:10]
// 0 = pocket on +Z face only (prints flat with no supports), 1 = both sides
double_sided_pocket = 0; // [0:One Side (Support-Free Print), 1:Both Sides (Symmetric)]
// Transverse reinforcing rib thickness inside pocket
rib_thickness = 2.8; // [1.5:0.2:5.0]
// How far the rib sits below the outer rim face
rib_inset = 1.0; // [0:0.2:3.0]

/* [Print & Quality] */
// Orient flat on Z=0 for 3D printing (pocket facing UP)
lay_flat_for_print = true;
$fn = 64;

// =============================================================================
// Derived dimensions
// =============================================================================
bore_r   = (tube_od + tube_clearance) / 2;
collar_r = bore_r + collar_wall;
half_t   = handle_thickness / 2;
boss_half_len = collar_r + pin_boss_protrude;

// Smooth C2-sampled outer silhouette (unit scale = 1.0, origin = collar bottom center)
outer_pts = [
    [0.0, 20.5], [3.02, 20.88], [5.66, 22.36], [7.35, 24.87], [8.18, 27.8],
    [8.58, 30.83], [8.84, 33.87], [8.95, 36.92], [8.78, 39.97], [8.28, 42.98],
    [7.49, 45.93], [6.49, 48.81], [5.33, 51.63], [4.04, 54.4], [2.59, 57.09],
    [0.96, 59.67], [-0.88, 62.1], [-2.95, 64.35], [-5.25, 66.35], [-7.73, 68.12],
    [-10.36, 69.68], [-13.09, 71.04], [-15.91, 72.22], [-18.79, 73.24], [-21.72, 74.1],
    [-24.69, 74.78], [-27.71, 75.26], [-30.75, 75.51], [-33.8, 75.51], [-36.84, 75.25],
    [-39.85, 74.72], [-42.8, 73.96], [-45.68, 72.95], [-48.48, 71.72], [-51.16, 70.27],
    [-53.73, 68.62], [-56.17, 66.78], [-58.47, 64.78], [-60.64, 62.63], [-62.62, 60.3],
    [-64.3, 57.76], [-65.36, 54.92], [-64.86, 51.96], [-62.9, 49.66], [-60.05, 48.65],
    [-57.02, 48.88], [-54.12, 49.82], [-51.46, 51.3], [-49.07, 53.2], [-46.77, 55.2],
    [-44.18, 56.81], [-41.25, 57.65], [-38.21, 57.85], [-35.18, 57.53], [-32.22, 56.79],
    [-29.38, 55.67], [-26.68, 54.24], [-24.12, 52.58], [-21.68, 50.75], [-19.37, 48.75],
    [-17.19, 46.62], [-15.15, 44.35], [-13.24, 41.96], [-11.53, 39.44], [-10.09, 36.75],
    [-9.05, 33.88], [-8.46, 30.89], [-8.03, 27.86], [-7.31, 24.9], [-5.67, 22.36],
    [-3.02, 20.91]
];

// Smooth C2-sampled recessed pocket contour
pocket_pts = [
    [3.8, 38.0], [3.74, 41.03], [3.39, 44.04], [2.76, 47.0], [1.86, 49.9],
    [0.71, 52.7], [-0.69, 55.38], [-2.35, 57.92], [-4.28, 60.26], [-6.45, 62.37],
    [-8.85, 64.22], [-11.41, 65.84], [-14.1, 67.24], [-16.88, 68.44], [-19.73, 69.48],
    [-22.63, 70.35], [-25.59, 71.02], [-28.59, 71.45], [-31.61, 71.61], [-34.64, 71.43],
    [-37.61, 70.88], [-40.53, 70.05], [-43.39, 69.06], [-46.24, 68.03], [-49.1, 67.01],
    [-51.91, 65.89], [-54.36, 64.14], [-55.19, 61.32], [-54.12, 58.51], [-51.54, 57.29],
    [-48.8, 58.54], [-46.3, 60.26], [-43.68, 61.77], [-40.79, 62.68], [-37.78, 62.96],
    [-34.76, 62.77], [-31.76, 62.33], [-28.79, 61.72], [-25.87, 60.92], [-23.03, 59.86],
    [-20.31, 58.53], [-17.73, 56.94], [-15.28, 55.15], [-12.95, 53.21], [-10.74, 51.14],
    [-8.64, 48.95], [-6.63, 46.68], [-4.64, 44.39], [-2.64, 42.12], [-0.59, 39.89],
    [1.63, 37.83]
];

// Fast smooth rounded extrusion using stacked offset slices (much faster than minkowski)
module rounded_extrude_2d(h, r_bot, r_top, steps = 10) {
    rb = min(r_bot, h / 2 - 0.5);
    rt = min(r_top, h / 2 - 0.5);

    // Flat central core
    translate([0, 0, rb - 0.01])
        linear_extrude(height = h - rb - rt + 0.02)
            children();

    // Bottom (-Z) rounded fillet cap
    for (i = [0 : steps - 1]) {
        a0 = 90 * i / steps;
        a1 = 90 * (i + 1) / steps;
        z0 = rb * (1 - cos(a0));
        z1 = rb * (1 - cos(a1));
        off0 = -rb * (1 - sin(a0));
        off1 = -rb * (1 - sin(a1));
        hull() {
            translate([0, 0, z0])
                linear_extrude(height = 0.01) offset(delta = off0) children();
            translate([0, 0, z1])
                linear_extrude(height = 0.01) offset(delta = off1) children();
        }
    }

    // Top (+Z) rounded fillet cap
    for (i = [0 : steps - 1]) {
        a0 = 90 * i / steps;
        a1 = 90 * (i + 1) / steps;
        z0 = h - rt + rt * sin(a0);
        z1 = h - rt + rt * sin(a1);
        off0 = -rt * (1 - cos(a0));
        off1 = -rt * (1 - cos(a1));
        hull() {
            translate([0, 0, z0])
                linear_extrude(height = 0.01) offset(delta = off0) children();
            translate([0, 0, z1])
                linear_extrude(height = 0.01) offset(delta = off1) children();
        }
    }
}

module handle_2d_profile() {
    scale([handle_scale, handle_scale])
        polygon(points = outer_pts);
}

module pocket_2d_profile() {
    scale([handle_scale, handle_scale])
        polygon(points = pocket_pts);
}

module pocket_cut_solid(depth, side = 1) {
    rib_h = max(1.0, depth - rib_inset);
    difference() {
        // Pocket cutout cavity
        if (side > 0) {
            translate([0, 0, half_t - depth])
                linear_extrude(height = depth + 2)
                    pocket_2d_profile();
        } else {
            translate([0, 0, -half_t - 2])
                linear_extrude(height = depth + 2)
                    pocket_2d_profile();
        }

        // Subtract transverse strengthening rib from the cutout (so it remains solid)
        intersection() {
            translate([-2.2 * handle_scale, 50.5 * handle_scale,
                       side > 0 ? (half_t - depth - 0.5) : (-half_t + rib_inset)])
                rotate([0, 0, 32])
                    translate([-13 * handle_scale, -rib_thickness / 2, 0])
                        cube([26 * handle_scale, rib_thickness, rib_h + 0.5]);

            translate([0, 0, -half_t - 3])
                linear_extrude(height = handle_thickness + 6)
                    pocket_2d_profile();
        }
    }
}

module trolley_handle() {
    has_pocket = pocket_depth > 0.5;
    r_top = has_pocket ? pocket_rim_fillet : edge_fillet;
    r_bot = (has_pocket && double_sided_pocket == 1) ? pocket_rim_fillet : edge_fillet;
    eff_depth = min(pocket_depth, double_sided_pocket == 1 ? (half_t - 2.2) : (handle_thickness - 5.0));

    difference() {
        union() {
            // 1. Curved ergonomic handle body (centered around Z = 0)
            translate([0, 0, -half_t])
                rounded_extrude_2d(handle_thickness, r_bot, r_top, steps = 10)
                    handle_2d_profile();

            // 2. Cylindrical mounting collar with smooth dome blend & bottom outer chamfer
            rotate([-90, 0, 0]) {
                cylinder(h = 1.0, r1 = collar_r - 0.9, r2 = collar_r);
                translate([0, 0, 1.0])
                    cylinder(h = collar_length - 1.0, r = collar_r);
                translate([0, 0, collar_length])
                    sphere(r = collar_r);
            }

            // 3. Raised flat circular bosses around the rivet / bolt hole
            translate([0, pin_from_bottom, 0]) {
                // Main boss cylinder with subtle outer chamfers
                translate([0, 0, -boss_half_len])
                    cylinder(h = 0.6, r1 = pin_boss_dia / 2 - 0.6, r2 = pin_boss_dia / 2);
                translate([0, 0, -boss_half_len + 0.6])
                    cylinder(h = 2 * boss_half_len - 1.2, r = pin_boss_dia / 2);
                translate([0, 0, boss_half_len - 0.6])
                    cylinder(h = 0.6, r1 = pin_boss_dia / 2, r2 = pin_boss_dia / 2 - 0.6);
            }
        }

        // 4. Recessed side pocket(s) with transverse rib
        if (eff_depth > 0.5) {
            pocket_cut_solid(eff_depth, side = 1);
            if (double_sided_pocket == 1) {
                pocket_cut_solid(eff_depth, side = -1);
            }
        }

        // 5. Two subtle front nose grip grooves
        for (g_off = [-1.5, 1.5]) {
            translate([-65.2 * handle_scale, (54.0 + g_off) * handle_scale, -handle_thickness * 0.275])
                cylinder(h = handle_thickness * 0.55, r = 0.75 * handle_scale);
        }

        // 6. Blind metal-tube bore with entry lead-in chamfer
        rotate([-90, 0, 0]) {
            translate([0, 0, -1])
                cylinder(h = tube_depth + 1, r = bore_r);
            translate([0, 0, -0.1])
                cylinder(h = 1.2, r1 = bore_r + 1.0, r2 = bore_r);
        }

        // 7. Transverse rivet / bolt through-hole
        translate([0, pin_from_bottom, -(boss_half_len + 3)])
            cylinder(h = 2 * (boss_half_len + 3), r = pin_hole_dia / 2);
    }
}

// Render handle
translate([0, 0, lay_flat_for_print ? max(half_t, boss_half_len) : 0])
    trolley_handle();
