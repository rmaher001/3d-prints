"""Invariants for the USL-Smoke ceiling mounting plate.

The plate replaces a wired Nest Protect 2nd Gen on a single-gang box. It has to
cover the Nest's footprint, close the box, take the USL-Smoke's own mount plate on
heat-set inserts, screw to the ceiling beside the box with the heads hidden under
the alarm, and print front face down with no supports.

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


def test_four_ceiling_screws_beside_the_box_long_sides():
    assert len(SCREWS) == 4
    for x, y in SCREWS:
        assert abs(x) - cp.CSK_D / 2 > SINGLE_GANG_OUTER[0] / 2 + 2, "screw head over the box"


def test_ceiling_screw_heads_hide_under_the_alarm():
    for x, y in SCREWS:
        assert math.hypot(x, y) + cp.CSK_D / 2 < USL_DIA / 2 - 2


@pytest.mark.parametrize("x,y", SCREWS)
def test_ceiling_screw_holes_go_through_and_are_countersunk_on_the_front(x, y):
    for z in (0.1, cp.THICK / 2, cp.THICK - 0.1):
        assert not solid(PLATE, x, y, z)
    # countersink: full head diameter at the front face, clearance hole at the back
    assert not solid(PLATE, x + cp.CSK_D / 2 - 0.3, y, 0.1)
    assert solid(PLATE, x + cp.SCREW_D / 2 + 0.3, y, cp.THICK - 0.3)


@pytest.mark.parametrize("x,y", SCREWS)
def test_countersink_is_a_90_degree_cone_then_a_plain_clearance_hole(x, y):
    csk_h = (cp.CSK_D - cp.SCREW_D) / 2
    for z in (0.3, csk_h / 2, csk_h - 0.3):
        r = cp.CSK_D / 2 - z            # 45 degree wall
        assert not solid(PLATE, x + r - 0.25, y, z), z
        assert solid(PLATE, x + r + 0.25, y, z), z
    for z in (csk_h + 0.3, cp.THICK / 2, cp.THICK - 0.3):
        for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            assert not solid(PLATE, x + ax * (cp.SCREW_D / 2 - 0.25), y + ay * (cp.SCREW_D / 2 - 0.25), z)
            assert solid(PLATE, x + ax * (cp.SCREW_D / 2 + 0.3), y + ay * (cp.SCREW_D / 2 + 0.3), z)


def test_screws_and_inserts_keep_apart():
    for sx, sy in SCREWS:
        for ix, iy in INSERTS:
            assert math.hypot(sx - ix, sy - iy) > cp.CSK_D / 2 + cp.INSERT_D / 2 + 3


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


def test_main_writes_both_stls_and_the_preview(tmp_path, monkeypatch):
    import trimesh
    monkeypatch.setattr(cp, "HERE", str(tmp_path))
    cp.main()
    plate = trimesh.load(tmp_path / "usl-smoke-mount-plate.stl")
    ring = trimesh.load(tmp_path / "usl-smoke-insert-test-ring.stl")
    assert plate.is_watertight and math.isclose(plate.extents[0], NEST_2ND_GEN, abs_tol=0.02)
    assert ring.is_watertight and math.isclose(ring.extents[0], cp.RING_SIZE, abs_tol=0.02)
    assert (tmp_path / "preview-plate.png").stat().st_size > 20000
