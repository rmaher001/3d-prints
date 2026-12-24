"""Invariants for the USL-Smoke ceiling mounting plate.

The plate replaces a wired Nest Protect 2nd Gen on a single-gang box. It has to
cover the Nest's footprint, close the box, take the USL-Smoke's own mount plate on
heat-set inserts, screw to the ceiling in solid drywall well clear of the box with
the heads hidden under flush caps, and print front face down with no supports.

Model coordinates are the print orientation: the room-facing front is on the bed
(z = 0), the ceiling-facing back is on top (z = THICK).

    ../tools/venv/bin/python -m pytest test_create_plate.py -q
"""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import create_plate as cp

PLATE = cp.build_plate()
RING = cp.build_test_ring()

NEST_2ND_GEN = 134.0        # Google: 13.4 x 13.4 cm
USL_DIA = 120.0             # Ubiquiti tech specs
SINGLE_GANG_OUTER = (57.0, 95.0)   # typical PVC single-gang box outside, incl. rim
M3_INSERT_LEN = 4.0
BED = 256.0


def solid(mesh, x, y, z):
    return bool(mesh.contains([[x, y, z]])[0])


# --- shape and printer ---------------------------------------------------------

def test_plate_is_one_watertight_body():
    assert PLATE.is_watertight
    assert len(PLATE.split(only_watertight=True)) == 1


def test_plate_covers_the_nest_footprint_exactly():
    w, d, h = PLATE.extents
    assert math.isclose(w, NEST_2ND_GEN, abs_tol=0.02)
    assert math.isclose(d, NEST_2ND_GEN, abs_tol=0.02)
    assert math.isclose(h, cp.THICK, abs_tol=0.02)
    assert cp.THICK == 7.0


def test_plate_fits_the_bed():
    assert max(PLATE.extents[:2]) < BED - 10


def test_corners_are_rounded_r25():
    half = NEST_2ND_GEN / 2
    # a square corner would be solid right at the corner; R25 leaves it empty
    assert not solid(PLATE, half - 1, half - 1, cp.THICK / 2)
    # on the 45 degree line the R25 arc sits at half - r + r/sqrt2 from the centre
    on_arc = half - cp.CORNER_R + cp.CORNER_R / math.sqrt(2)
    assert solid(PLATE, on_arc - 0.5, on_arc - 0.5, cp.THICK / 2)
    assert not solid(PLATE, on_arc + 0.5, on_arc + 0.5, cp.THICK / 2)


def test_front_edge_has_a_45_degree_chamfer_on_the_bed():
    half = NEST_2ND_GEN / 2
    # on the bed the outline is CHAMFER smaller all round; above the chamfer it is full size
    assert not solid(PLATE, half - cp.CHAMFER + 0.3, 0, 0.1)
    assert solid(PLATE, half - cp.CHAMFER - 0.3, 0, 0.1)
    assert solid(PLATE, half - 0.3, 0, cp.CHAMFER + 0.3)
    assert cp.CHAMFER == 1.5


@pytest.mark.parametrize("dx,dy", [(1, 0), (-1, 0), (0, 1), (0, -1)])
def test_chamfer_runs_along_every_side(dx, dy):
    half = NEST_2ND_GEN / 2
    for d, z, want in ((half - cp.CHAMFER + 0.3, 0.1, False), (half - cp.CHAMFER - 0.3, 0.1, True),
                       (half - 0.75 + 0.3, 0.75, False), (half - 0.75 - 0.3, 0.75, True)):
        assert solid(PLATE, dx * d, dy * d, z) is want, (d, z)


@pytest.mark.parametrize("sx,sy", [(1, 1), (-1, 1), (1, -1), (-1, -1)])
def test_chamfer_follows_the_corner_arcs_at_45_degrees(sx, sy):
    """The corner arcs share one centre: radius R - CHAMFER on the bed, R above the chamfer."""
    c = NEST_2ND_GEN / 2 - cp.CORNER_R
    for z in (0.1, cp.CHAMFER / 2, cp.CHAMFER + 0.2):
        r = cp.CORNER_R - cp.CHAMFER + min(z, cp.CHAMFER)
        on = c + r / math.sqrt(2)
        assert solid(PLATE, sx * (on - 0.35), sy * (on - 0.35), z), z
        assert not solid(PLATE, sx * (on + 0.35), sy * (on + 0.35), z), z


# --- the box -------------------------------------------------------------------

def test_back_is_closed_over_the_box():
    """The plate is the box cover: nothing passes from the front to the back
    inside the box outline."""
    bx, by = SINGLE_GANG_OUTER[0] / 2, SINGLE_GANG_OUTER[1] / 2
    columns = [(x, y) for x in (-bx + 2, -10, 0, 10, bx - 2) for y in (-by + 2, -20, 0, 20, by - 2)]
    columns += cp.insert_points()
    zs = [0.1 + 0.2 * i for i in range(int(cp.THICK / 0.2))]
    for x, y in columns:
        assert any(solid(PLATE, x, y, z) for z in zs), f"open column at ({x}, {y})"


def test_back_pocket_clears_a_proud_box_rim():
    pw, pd = cp.POCKET
    assert pw >= SINGLE_GANG_OUTER[0] + 5 and pd >= SINGLE_GANG_OUTER[1] + 5
    assert cp.POCKET_DEPTH == 1.5
    top = cp.THICK - cp.POCKET_DEPTH / 2
    assert not solid(PLATE, 0, 0, top)
    assert not solid(PLATE, pw / 2 - 0.5, pd / 2 - 0.5, top)
    assert solid(PLATE, pw / 2 + 0.5, 0, top)


# --- the USL-Smoke mount plate -------------------------------------------------

INSERTS = [(sx * cp.USL_HOLE_SQ / 2, sy * cp.USL_HOLE_SQ / 2) for sx in (-1, 1) for sy in (-1, 1)]


def test_insert_pattern_is_the_50mm_template_square_centred():
    assert cp.USL_HOLE_SQ == 50.0
    assert sorted(cp.insert_points()) == sorted(INSERTS)


@pytest.mark.parametrize("x,y", INSERTS)
def test_insert_holes_open_on_the_front_and_take_the_insert(x, y):
    r = cp.INSERT_D / 2
    assert not solid(PLATE, x, y, 0.1)
    assert not solid(PLATE, x + r - 0.15, y, M3_INSERT_LEN)
    assert solid(PLATE, x + r + 0.3, y, M3_INSERT_LEN)
    assert cp.INSERT_DEPTH >= M3_INSERT_LEN + 0.5


@pytest.mark.parametrize("x,y", INSERTS)
def test_insert_holes_are_blind_with_plastic_behind_them(x, y):
    """The inserts sit inside the back pocket; at least 0.8 mm (4 layers) must
    stay between the hole and the pocket so the box stays closed."""
    skin = cp.THICK - cp.POCKET_DEPTH - cp.INSERT_DEPTH
    assert skin >= 0.8 - 1e-9
    assert solid(PLATE, x, y, cp.INSERT_DEPTH + skin / 2)


# --- ceiling screws ------------------------------------------------------------

SCREWS = cp.screw_points()


def _dist_to_box(x, y, half_w, half_l):
    return math.hypot(max(abs(x) - half_w, 0), max(abs(y) - half_l, 0))


def test_four_ceiling_screws_one_in_each_corner():
    assert len(SCREWS) == 4
    assert {(x > 0, y > 0) for x, y in SCREWS} == {(True, True), (True, False), (False, True), (False, False)}
    for x, y in SCREWS:
        assert abs(x) == abs(y)


def test_ceiling_screws_land_in_solid_drywall_well_clear_of_the_box_cutout():
    # under the alarm there is only the box and the ragged drywall round its
    # cut-out, nothing to screw into (Richard): each hole's edge sits at least
    # 20 mm from the box, whichever way the box is turned
    bw, bl = SINGLE_GANG_OUTER[0] / 2, SINGLE_GANG_OUTER[1] / 2
    for x, y in SCREWS:
        for hw, hl in ((bw, bl), (bl, bw)):
            assert _dist_to_box(x, y, hw, hl) - cp.SCREW_D / 2 >= 20


def test_screws_sit_outside_the_alarm_so_the_caps_carry_the_hiding():
    for x, y in SCREWS:
        assert math.hypot(x, y) - cp.CAP_D / 2 > USL_DIA / 2


@pytest.mark.parametrize("x,y", SCREWS)
def test_cap_recess_keeps_3mm_of_plate_to_the_outline(x, y):
    # walk out along the diagonal past the recess: still plate at mid-thickness
    # (z = 0.1 is the thinnest place: the front chamfer and the recess are both there)
    d = cp.CAP_D / 2 + 3
    for z in (0.1, cp.THICK / 2):
        assert solid(PLATE, x + math.copysign(d / math.sqrt(2), x), y + math.copysign(d / math.sqrt(2), y), z)


@pytest.mark.parametrize("x,y", SCREWS)
def test_ceiling_screw_holes_go_through_under_a_cap_recess_on_the_front(x, y):
    for z in (0.1, cp.THICK / 2, cp.THICK - 0.1):
        assert not solid(PLATE, x, y, z)
    # recess: a plain cylinder CAP_D wide, CAP_DEPTH + CAP_RELIEF deep, from the front face
    for z in (0.1, cp.CAP_DEPTH + cp.CAP_RELIEF - 0.1):
        assert not solid(PLATE, x + cp.CAP_D / 2 - 0.25, y, z)
        assert solid(PLATE, x + cp.CAP_D / 2 + 0.25, y, z)
    assert solid(PLATE, x + cp.CSK_D / 2 + 0.25, y, cp.CAP_DEPTH + cp.CAP_RELIEF + 0.1)
    assert solid(PLATE, x + cp.SCREW_D / 2 + 0.3, y, cp.THICK - 0.3)


@pytest.mark.parametrize("x,y", SCREWS)
def test_countersink_is_a_90_degree_cone_then_a_plain_clearance_hole(x, y):
    csk_h = (cp.CSK_D - cp.SCREW_D) / 2
    for dz in (0.3, csk_h / 2, csk_h - 0.3):
        r = cp.CSK_D / 2 - dz           # 45 degree wall
        z = cp.CAP_DEPTH + cp.CAP_RELIEF + dz
        assert not solid(PLATE, x + r - 0.25, y, z), z
        assert solid(PLATE, x + r + 0.25, y, z), z
    for z in (cp.CAP_DEPTH + cp.CAP_RELIEF + csk_h + 0.3, cp.THICK - 1.5, cp.THICK - 0.3):
        for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            assert not solid(PLATE, x + ax * (cp.SCREW_D / 2 - 0.25), y + ay * (cp.SCREW_D / 2 - 0.25), z)
            assert solid(PLATE, x + ax * (cp.SCREW_D / 2 + 0.3), y + ay * (cp.SCREW_D / 2 + 0.3), z)


def test_screws_and_inserts_keep_apart():
    for sx, sy in SCREWS:
        for ix, iy in INSERTS:
            assert math.hypot(sx - ix, sy - iy) > cp.CSK_D / 2 + cp.INSERT_D / 2 + 3


# --- caps over the screw heads ---------------------------------------------------

CAP = cp.build_cap()


def test_cap_is_one_watertight_disc_as_deep_as_the_recess_so_it_sits_flush():
    assert CAP.is_watertight
    assert len(CAP.split(only_watertight=True)) == 1
    assert math.isclose(CAP.extents[2], cp.CAP_DEPTH, abs_tol=0.02)


def test_cap_body_slides_in_and_its_ribs_grip_the_recess_wall():
    mid = cp.CAP_DEPTH / 2
    # between ribs the body is under the recess size: it goes in
    body_r = cp.CAP_D / 2 - cp.CAP_CLEAR
    assert 0.05 <= cp.CAP_CLEAR <= 0.25, "slides in, but not loose"
    assert 0.3 <= cp.CAP_RIB_R <= 0.8, "a rib thin enough to crush"
    rib_angles = [i * 360 / cp.CAP_RIBS for i in range(cp.CAP_RIBS)]
    gap = math.radians(rib_angles[0] + 180 / cp.CAP_RIBS)
    for z in (0.1, mid, cp.CAP_DEPTH - 0.1):    # full depth, so the face is flush
        assert solid(CAP, (body_r - 0.1) * math.cos(gap), (body_r - 0.1) * math.sin(gap), z)
        assert solid(CAP, 0, 0, z)
    assert not solid(CAP, (body_r + 0.05) * math.cos(gap), (body_r + 0.05) * math.sin(gap), mid)
    # on each rib it reaches past the recess wall: a press fit
    for a in rib_angles:
        t = math.radians(a)
        r = cp.CAP_D / 2 + cp.CAP_RIB_INTERFERENCE - 0.05
        assert solid(CAP, r * math.cos(t), r * math.sin(t), mid)
    # v2 printed with +0.2: the caps came out slightly too big (Richard, 2026-12-24);
    # the printed recess runs a little undersize, which gives the ribs their grip
    assert cp.CAP_RIBS >= 3 and 0.0 <= cp.CAP_RIB_INTERFERENCE <= 0.1


def test_ribs_taper_at_the_back_end_so_the_cap_starts_by_hand():
    # the back (top in print) goes into the recess first
    t = math.radians(0)
    r = cp.CAP_D / 2 + cp.CAP_RIB_INTERFERENCE - 0.05
    assert solid(CAP, r * math.cos(t), r * math.sin(t), cp.CAP_DEPTH / 2)
    assert not solid(CAP, r * math.cos(t), r * math.sin(t), cp.CAP_DEPTH - 0.1)
    assert not solid(CAP, r * math.cos(t), r * math.sin(t), cp.CAP_DEPTH - 0.3)
    assert cp.CAP_RIB_LEAD >= 0.5, "a lead-in long enough to start by hand"


@pytest.mark.parametrize("x,y", SCREWS)
def test_screw_head_clears_the_cap(x, y):
    # the small M3 countersunk wood screw from the USL box (head ~6 mm, shank 3 mm;
    # Richard: "no big screws needed"); the recess runs on past the cap's back by a
    # relief, so a head left a little proud does not push the cap out
    assert 6.0 < cp.CSK_D <= 7.0
    assert 3.2 <= cp.SCREW_D <= 3.6
    assert cp.CAP_D <= 9.0, "a small cap for a small screw"
    assert cp.CAP_RELIEF >= 0.5
    for z in (cp.CAP_DEPTH + 0.1, cp.CAP_DEPTH + cp.CAP_RELIEF - 0.1):
        assert not solid(PLATE, x + cp.CAP_D / 2 - 0.25, y, z)
    assert solid(PLATE, x + cp.CSK_D / 2 + 0.25, y, cp.CAP_DEPTH + cp.CAP_RELIEF + 0.1)
    assert cp.CAP_DEPTH + cp.CAP_RELIEF + (cp.CSK_D - cp.SCREW_D) / 2 <= cp.THICK - 2


# --- test ring -----------------------------------------------------------------

def test_ring_carries_the_same_insert_holes_as_the_plate():
    assert RING.is_watertight
    for x, y in INSERTS:
        assert not solid(RING, x, y, 0.1)
        assert solid(RING, x + cp.INSERT_D / 2 + 0.3, y, M3_INSERT_LEN)
        assert solid(RING, x, y, cp.INSERT_DEPTH + 0.4)


def test_ring_is_as_thick_as_the_plate_under_the_pocket():
    """So the screw-length check on the ring holds for the plate."""
    assert math.isclose(RING.extents[2], cp.THICK - cp.POCKET_DEPTH, abs_tol=0.02)
    assert max(RING.extents[:2]) < 70


def test_ring_is_64_square_with_a_30mm_centre_hole():
    w, d, _ = RING.extents
    assert math.isclose(w, cp.RING_SIZE, abs_tol=0.02) and math.isclose(d, cp.RING_SIZE, abs_tol=0.02)
    mid = (cp.THICK - cp.POCKET_DEPTH) / 2
    assert not solid(RING, 0, 0, mid)
    assert not solid(RING, cp.RING_HOLE / 2 - 0.3, 0, mid)
    assert solid(RING, cp.RING_HOLE / 2 + 0.3, 0, mid)


# --- outputs -------------------------------------------------------------------

def test_preview_is_written(tmp_path):
    out = tmp_path / "p.png"
    cp.write_preview(str(out))
    assert out.stat().st_size > 20000


def test_main_writes_every_stl_and_the_preview(tmp_path, monkeypatch):
    import trimesh
    monkeypatch.setattr(cp, "HERE", str(tmp_path))
    cp.main()
    plate = trimesh.load(tmp_path / "usl-smoke-mount-plate.stl")
    ring = trimesh.load(tmp_path / "usl-smoke-insert-test-ring.stl")
    assert plate.is_watertight and math.isclose(plate.extents[0], NEST_2ND_GEN, abs_tol=0.02)
    assert ring.is_watertight and math.isclose(ring.extents[0], cp.RING_SIZE, abs_tol=0.02)
    caps = trimesh.load(tmp_path / "usl-smoke-screw-caps.stl")
    assert caps.is_watertight and len(caps.split(only_watertight=True)) == 4
    assert (tmp_path / "preview-plate.png").stat().st_size > 20000
