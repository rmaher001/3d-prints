"""Ceiling mounting plate for a UniFi USL-Smoke, replacing a wired Nest Protect 2nd Gen.

The Nest sat on a single-gang PVC box. The USL-Smoke runs on batteries, so the
box's 120 V wires are capped and stay in the box, and this plate closes it. The
plate screws to the ceiling through its four corners, into solid drywall well
clear of the box cut-out (the box's own screw ears are not used); printed caps
press into the front recesses over the screw heads so no screw shows. The
USL-Smoke's mount plate screws to the plate's M3 heat-set inserts.

Model coordinates are the print orientation: the room-facing front lies on the bed
(z = 0) so it takes the textured-PEI finish, and the ceiling-facing back is on top.

    ../tools/venv/bin/python create_plate.py       # writes the STLs + preview
"""
import os
import sys

import manifold3d as m3
import numpy as np
from shapely.geometry import box as sbox

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from trimesh_helpers import from_manifold  # noqa: E402

# --- outline -------------------------------------------------------------------
SIZE = 134.0            # Nest Protect 2nd Gen footprint, 13.4 x 13.4 cm (Google)
CORNER_R = 25.0         # Google gives no corner radius; close to the Nest's look
THICK = 7.0             # 1.5 pocket + 4.7 insert hole + 0.8 skin
CHAMFER = 1.5           # 45 degrees, on the front edge (the bed side)

# --- back pocket (ceiling side) ------------------------------------------------
POCKET = (64.0, 100.0)  # clears a single-gang box rim (~57 x 95) that sits proud
POCKET_DEPTH = 1.5

# --- USL-Smoke mount plate -----------------------------------------------------
USL_HOLE_SQ = 50.0      # hole centres along one side of the template square (Richard)
INSERT_D = 4.4          # M3 x 5 x 4 Bambu insert; kitchen-hub practice-block winner
INSERT_DEPTH = 4.7      # 4 mm insert + 0.7 for displaced plastic

# --- ceiling screws ------------------------------------------------------------
SCREW_XY = 52.0         # one per corner; hole edge ~22 mm from the box either way round
SCREW_D = 3.4           # clearance for the USL kit's M3 wood screw (into its anchor)
CSK_D = 6.5             # 90 degree countersink for its ~6 mm flat head

# --- caps over the screw heads -------------------------------------------------
CAP_D = 8.5             # recess on the front, above the countersink
CAP_DEPTH = 2.0         # = cap thickness, so the cap sits flush with the face
CAP_CLEAR = 0.15        # cap body radius under the recess: slides in
CAP_RIBS = 6            # crush ribs round the cap edge
CAP_RIB_INTERFERENCE = 0.0   # ribs reach the nominal recess wall; the printed recess runs undersize, so they grip (+0.2 printed too big)
CAP_RIB_R = 0.5
CAP_RIB_LEAD = 0.6         # ribs taper to nothing over the back end: starts by hand
CAP_RELIEF = 0.6        # recess runs on past the cap, so a proud screw head misses it

# --- test ring -----------------------------------------------------------------
RING_SIZE = 64.0
RING_HOLE = 30.0

SEG = 64


def insert_points():
    h = USL_HOLE_SQ / 2
    return [(sx * h, sy * h) for sx in (-1, 1) for sy in (-1, 1)]


def screw_points():
    return [(sx * SCREW_XY, sy * SCREW_XY) for sx in (-1, 1) for sy in (-1, 1)]


def _rounded_square(size, r):
    p = sbox(-size / 2 + r, -size / 2 + r, size / 2 - r, size / 2 - r).buffer(r, quad_segs=24)
    return m3.CrossSection([np.array(p.exterior.coords)[:-1]], m3.FillRule.NonZero)


def _chamfered_slab(size, r, thick, chamfer):
    """Slab with a 45 degree chamfer round its bottom (bed) edge."""
    bottom = m3.Manifold.extrude(_rounded_square(size - 2 * chamfer, r - chamfer), 0.01)
    upper = m3.Manifold.extrude(_rounded_square(size, r), thick - chamfer).translate([0, 0, chamfer])
    skirt = m3.Manifold.batch_hull([bottom, upper.trim_by_plane([0, 0, -1], -(chamfer + 0.01))])
    return skirt + upper


def _insert_holes(body):
    for x, y in insert_points():
        body -= m3.Manifold.cylinder(INSERT_DEPTH + 0.01, INSERT_D / 2, INSERT_D / 2, SEG).translate([x, y, -0.01])
    return body


def build_plate_manifold():
    body = _chamfered_slab(SIZE, CORNER_R, THICK, CHAMFER)
    pw, pd = POCKET
    body -= m3.Manifold.cube([pw, pd, POCKET_DEPTH + 0.01]).translate([-pw / 2, -pd / 2, THICK - POCKET_DEPTH])
    body = _insert_holes(body)
    csk_h = (CSK_D - SCREW_D) / 2       # 90 degree cone
    for x, y in screw_points():
        body -= m3.Manifold.cylinder(THICK + 0.2, SCREW_D / 2, SCREW_D / 2, SEG).translate([x, y, -0.1])
        recess = CAP_DEPTH + CAP_RELIEF
        body -= m3.Manifold.cylinder(recess + 0.01, CAP_D / 2, CAP_D / 2, SEG).translate([x, y, -0.01])
        body -= m3.Manifold.cylinder(csk_h + 0.01, CSK_D / 2, SCREW_D / 2, SEG).translate([x, y, recess - 0.005])
    return body


def build_cap_manifold():
    """Disc that presses into a screw recess, flush with the plate's front.
    Printed like the plate: the room-facing face on the bed (z = 0)."""
    cap = m3.Manifold.cylinder(CAP_DEPTH, CAP_D / 2 - CAP_CLEAR, CAP_D / 2 - CAP_CLEAR, SEG)
    rc = CAP_D / 2 + CAP_RIB_INTERFERENCE - CAP_RIB_R
    for i in range(CAP_RIBS):
        a = 2 * np.pi * i / CAP_RIBS
        rib = (m3.Manifold.cylinder(CAP_DEPTH - CAP_RIB_LEAD, CAP_RIB_R, CAP_RIB_R, 16)
               + m3.Manifold.cylinder(CAP_RIB_LEAD, CAP_RIB_R, 0.05, 16).translate([0, 0, CAP_DEPTH - CAP_RIB_LEAD]))
        cap += rib.translate([rc * np.cos(a), rc * np.sin(a), 0])
    return cap


def build_cap():
    return from_manifold(build_cap_manifold())


def build_caps():
    """The four caps, side by side, for one print."""
    step = CAP_D + 4
    caps = m3.Manifold()
    for i in range(4):
        caps += build_cap_manifold().translate([(i % 2) * step, (i // 2) * step, 0])
    return from_manifold(caps)


def build_plate():
    return from_manifold(build_plate_manifold())


def build_test_ring():
    """The insert pattern alone, as thick as the plate under the pocket, to check
    the 50 mm square against the USL mount plate and the M3 screw length."""
    t = THICK - POCKET_DEPTH
    body = m3.Manifold.extrude(_rounded_square(RING_SIZE, 8.0), t)
    body -= m3.Manifold.cylinder(t + 0.2, RING_HOLE / 2, RING_HOLE / 2, SEG).translate([0, 0, -0.1])
    return from_manifold(_insert_holes(body))


def write_preview(path):
    """To-scale view from the room side, with the box and the alarm outlined."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 8))
    outline = sbox(-SIZE / 2 + CORNER_R, -SIZE / 2 + CORNER_R, SIZE / 2 - CORNER_R, SIZE / 2 - CORNER_R).buffer(CORNER_R)
    ax.add_patch(plt.Polygon(list(outline.exterior.coords), fc="#eeeeec", ec="k"))
    pw, pd = POCKET
    ax.add_patch(plt.Rectangle((-pw / 2, -pd / 2), pw, pd, fc="none", ec="0.6", ls=":", label="back pocket (ceiling side)"))
    ax.add_patch(plt.Rectangle((-28.5, -47.5), 57, 95, fc="none", ec="tab:blue", ls="--", label="single-gang box (~57 x 95)"))
    ax.add_patch(plt.Circle((0, 0), 60, fc="none", ec="tab:red", label="USL-Smoke ⌀120"))
    for x, y in insert_points():
        ax.add_patch(plt.Circle((x, y), INSERT_D / 2, fc="tab:green"))
    for x, y in screw_points():
        ax.add_patch(plt.Circle((x, y), CAP_D / 2, fc="white", ec="k"))
        ax.add_patch(plt.Circle((x, y), SCREW_D / 2, fc="k"))
    ax.plot([], [], "o", color="tab:green", label=f"M3 insert, {USL_HOLE_SQ:.0f} mm square")
    ax.plot([], [], "o", color="k", label=f"ceiling screw under a flush ⌀{CAP_D:.1f} cap")
    ax.set_xlim(-72, 72); ax.set_ylim(-72, 72); ax.set_aspect("equal"); ax.grid(alpha=0.3)
    ax.set_title(f"USL-Smoke plate, room side, mm: {SIZE:.0f} x {SIZE:.0f} x {THICK:.0f}, R{CORNER_R:.0f}")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.05), ncol=2, fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def main():
    plate, ring, caps = build_plate(), build_test_ring(), build_caps()
    plate.export(os.path.join(HERE, "usl-smoke-mount-plate.stl"))
    caps.export(os.path.join(HERE, "usl-smoke-screw-caps.stl"))
    ring.export(os.path.join(HERE, "usl-smoke-insert-test-ring.stl"))
    write_preview(os.path.join(HERE, "preview-plate.png"))
    for name, m in (("plate", plate), ("test ring", ring), ("caps", caps)):
        print(f"{name}: {np.round(m.extents, 2)} mm, watertight={m.is_watertight}, {m.volume / 1000:.1f} cm3")


if __name__ == "__main__":
    main()
