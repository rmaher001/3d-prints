# Kitchen hub: heat-set insert practice block for the M3 x 5 x 4 inserts (Bambu Fastener Kit). Six blind holes, 3.9 to
# 4.4 mm in 0.1 steps, 6 mm deep, their axes parallel to the bed - the way the frame's insert holes come out when it
# prints standing. Little grooves on the top count the hole: 1 groove = 3.9 mm ... 6 grooves = 4.4 mm.
# Writes insert-practice.stl.
import numpy as np, trimesh
E = 'manifold'
D0, STEP, N, DEPTH = 3.9, 0.1, 6, 6.0
PITCH, W, H, T = 11.0, 6 * 11.0 + 6.0, 14.0, 12.0  # hole spacing; block length, height, thickness (holes go into T)
def box(x0, x1, y0, y1, z0, z1): return trimesh.creation.box((x1-x0, y1-y0, z1-z0)).apply_translation(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
block = box(0, W, 0, T, 0, H)
cuts = []
for i in range(N):
    x = 6.0 + PITCH / 2 + i * PITCH - 2.5
    d = D0 + i * STEP
    h = trimesh.creation.cylinder(radius=d / 2, height=DEPTH + 1, sections=64)
    h.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))   # axis along y, into the face
    h.apply_translation((x, (DEPTH + 1) / 2 - 1, H / 2))
    cuts.append(h)
    for g in range(i + 1):                                                            # count grooves on the top
        gx = x - i * 0.75 + g * 1.5
        cuts.append(box(gx - 0.35, gx + 0.35, 2, T - 2, H - 0.6, H + 1))
block = trimesh.boolean.difference([block] + cuts, engine=E)
assert block.is_watertight and len(block.split(only_watertight=False)) == 1
block.apply_translation(-block.bounds[0]); block.export('insert-practice.stl')
print('insert practice', np.round(block.bounds[1], 1), 'holes', [round(D0 + i * STEP, 1) for i in range(N)])

# Face finish test: a 40 x 40 x 2.5 mm square, the back cover's thickness, to check that the plate side comes out as
# one smooth sheet with the first-layer settings meant for the cover (slow, concentric, plate set to Smooth PEI).
sq = box(0, 40, 0, 40, 0, 2.5); sq.export('face-test.stl'); print('face test 40 x 40 x 2.5')
