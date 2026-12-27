"""One-piece slim monocoque T-rib multi-scene wall-mount backplate.

Engineering frame (+Y up, +Z rear):
- Mates flush to the shell rear plane at Z = SPEC['face_z'] (22.03 mm), sharing
  the exact lower gravity-hook interface (X = ±62.5, Y = -28, 8 mm downward drop).
- Slim 5.4 mm monocoque T-rib chassis (46% thinner than the original 10 mm slab):
  a solid 1.6 mm wall-contact mounting deck (8 solid 0.20 mm layers -> zero sparse
  infill, zero internal bridges) stiffened by a continuous 5.4 mm tall outer flange,
  closed Ø42 mm central cable hub collar, and sleek 1.6 mm orthogonal T-ribs.
- Multi-scenario mounting interfaces (all recessed 3.8 mm below FACE_Z):
  * Central Ø42 mm closed circular through-wall cable hole (0.6 mm anti-chafe lip)
  * VESA 75 x 75 mm (4x M4 hybrid countersunk/pan-head holes)
  * 86-type / Euro wall junction box (60 mm horizontal slots, 57-63 mm pitch)
  * Dual 100 mm pitch keyhole hanging slots (upper) + matching 100 x 60 mm lower M4 holes
  * Top-center horizontal leveling M4 slot (±5 mm single-nail hang / 3-point anchor)
  * 6x snap-clip / buckle / zip-tie / Velcro-strap slots (flush 3.8 mm front bay)
  * Flat bed-smooth wall-contact back face for 3M VHB / Command Strips
- Prints flat with its wall-contact back face (Z = 27.43 mm) directly on the bed:
  strictly receding footprint -> 100% support-free with zero overhangs and zero bridges.
"""
import cadquery as cq
from primitives import box, rr
from interface import hanger, SPEC

FACE_Z = SPEC['face_z']
THICKNESS = 5.4
BACK_Z = FACE_Z + THICKNESS                   # 27.43 mm
WEB_T = 1.6                                   # 8 solid 0.20 mm layers (zero infill/bridges!)
WEB_TOP_Z = BACK_Z - WEB_T                    # 25.83 mm -> 3.8 mm open front recess
CABLE_FLOOR = 1.0                             # 5 solid layers under bottom & +X cable channels
CHANNEL_DEPTH = THICKNESS - CABLE_FLOOR       # 4.4 mm clear channel facing shell
CHANNEL_FLOOR_Z = BACK_Z - CABLE_FLOOR        # 26.43 mm

WIDTH = 152.0
Y_TOP = 42.0
Y_BOT = -46.0
HEIGHT = Y_TOP - Y_BOT
CENTRE_Y = (Y_TOP + Y_BOT) / 2.0              # -2.0 mm

FRAME_WALL = 2.4                              # Solid perimeter flange (thicker than shell walls)
RIB_W = 1.6                                   # Solid T-ribs (28% thicker than shell ribs)

# Central through-wall cable pass-through hole & closed stiffening collar
CENTER_HOLE_XY = (0.0, CENTRE_Y)
CENTER_HOLE_D = 42.0
CENTER_COLLAR_OD = 46.0                       # 2.0 mm solid closed ring wall
CENTER_LIP_CHAMFER = 0.6

# 1. VESA 75 x 75 mm M4 mounting pattern (centered at (0, -2.0))
VESA_HOLES = [
    (-37.5, CENTRE_Y + 37.5), (37.5, CENTRE_Y + 37.5),
    (-37.5, CENTRE_Y - 37.5), (37.5, CENTRE_Y - 37.5),
]
# 2. Outer 100 x 60 mm wide wall-screw pattern:
#    Upper pair shares the seated top of the 100 mm keyholes; lower pair are M4 holes.
KEYHOLE_X = (-50.0, 50.0)
KEYHOLE_ENTRY_Y = 19.0
KEYHOLE_SEAT_Y = 29.5
KEYHOLE_ENTRY_D = 9.4
KEYHOLE_SLOT_W = 4.6

LOWER_OUTER_HOLES = [(-50.0, KEYHOLE_SEAT_Y - 60.0), (50.0, KEYHOLE_SEAT_Y - 60.0)]  # (±50, -30.5)
WALL_HOLES = VESA_HOLES + LOWER_OUTER_HOLES

# 3. 86-type / Euro junction box 60 mm horizontal slotted M4 holes (57..63 mm pitch)
BOX86_Y = CENTRE_Y
BOX86_X_CENTRES = (-30.0, 30.0)
BOX86_TRAVEL = 3.0                            # ±1.5 mm per side -> 57..63 mm pitch
BOX86_SLOT_W = 4.4

# 4. Top-center horizontal leveling M4 slot (single-nail hang or 3-point anchor)
TOP_SLOT_XY = (0.0, 33.0)
TOP_SLOT_TRAVEL = 10.0                        # ±5.0 mm horizontal leveling
TOP_SLOT_W = 4.5

# 5. Hybrid M4 hole profile in the 1.6 mm solid deck (3.8 mm open bay above deck)
SCREW_CLEAR_D = 4.5
SCREW_HEAD_CLEAR_D = 8.8                      # Keeps perimeter rim clear around VESA heads
SCREW_CSK_CHAMFER = 0.6                       # 45-deg centering bevel Ø4.5..Ø5.7 mm

# 6. Six snap-clip / buckle / zip-tie / Velcro-strap slots in the recessed 1.6 mm deck
#    (3.8 mm open front bay lets latches, zip-tie heads, and Velcro straps sit 100% flush)
CLIP_SLOTS = [
    (-64.5, 24.0, 3.8, 16.0),                  # Upper-left outer vertical clip/strap slot
    (64.5, 24.0, 3.8, 16.0),                   # Upper-right outer vertical clip/strap slot
    (-21.0, 33.0, 11.0, 3.8),                  # Upper-mid left horizontal clip/hook/tie slot
    (21.0, 33.0, 11.0, 3.8),                   # Upper-mid right horizontal clip/hook/tie slot
    (-21.5, -34.5, 3.8, 12.0),                 # Lower-left vertical clip/strain-relief slot
    (21.5, -34.5, 3.8, 12.0),                  # Lower-right vertical clip/strain-relief slot
]

# 7. Cable routing corridors (4.4 mm clear channel over 1.0 mm solid wall-side floor tie)
BOTTOM_EXIT_WIDTH = 20.0
SIDE_CORRIDOR_Y = (-19.5, -8.5)               # 11.0 mm wide x 4.4 mm deep +X USB corridor
SIDE_SHELF_X_MIN = 70.0                       # Clears right lower aperture cover (X <= 68.5)
SIDE_SHELF_Y = (-42.2, 4.0)                   # Serves H1 (-33.9), H2 (-18.65), and USB-A (+0.1)

PARAMETERS = dict(
    wall_mount_width=WIDTH,
    wall_mount_height=HEIGHT,
    wall_mount_thickness=THICKNESS,
    wall_mount_back_floor=WEB_T,
    wall_mount_channel_depth=round(CHANNEL_DEPTH, 2),
    wall_mount_hook_y=-28.0,
    wall_mount_center_hole_diameter=CENTER_HOLE_D,
    wall_mount_vesa_pattern=[75.0, 75.0],
    wall_mount_86box_pitch_mm=[57.0, 63.0],
    wall_mount_keyhole_pitch_mm=100.0,
    wall_mount_screw_pattern=[100.0, 60.0],
    wall_mount_clip_slot_count=len(CLIP_SLOTS),
    wall_mount_screw_size='M4 countersunk or pan-head (VESA 75x75, 86-box 60 mm, 100x60 mm, 100 mm keyholes)',
    wall_mount_bottom_cable_exit=[BOTTOM_EXIT_WIDTH, round(CHANNEL_DEPTH, 2)],
    wall_mount_usb_side_guide='+X (front-left USB side), Y=-42.2..+4.0 mm -> Y=-19.5..-8.5 mm corridor',
    wall_mount_style='slim_monocoque_trib_multiscene_wall_plate',
)


def to_print(shape):
    """Wall-contact back face (BACK_Z) flat on the bed, hooks pointing straight up."""
    return shape.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, BACK_Z))


def _capsule_z(x0, y0, x1, y1, width, z, depth):
    """Axis-aligned stadium/capsule solid along X or Y."""
    if abs(y1 - y0) < 1e-6:
        length = abs(x1 - x0)
        cx, cy = (x0 + x1) / 2.0, y0
        r = width / 2.0
        core = box(length, width, depth, cx, cy, z)
        return core.fuse(cq.Solid.makeCylinder(r, depth, cq.Vector(x0, cy, z))).fuse(
            cq.Solid.makeCylinder(r, depth, cq.Vector(x1, cy, z)))
    length = abs(y1 - y0)
    cx, cy = x0, (y0 + y1) / 2.0
    r = width / 2.0
    core = box(width, length, depth, cx, cy, z)
    return core.fuse(cq.Solid.makeCylinder(r, depth, cq.Vector(cx, y0, z))).fuse(
        cq.Solid.makeCylinder(r, depth, cq.Vector(cx, y1, z)))


def _m4_deck_hole(x, y):
    """M4 through-hole + 45-deg CSK centering bevel in the 1.6 mm solid deck + rim clearance."""
    r_thru = SCREW_CLEAR_D / 2.0
    r_head = SCREW_HEAD_CLEAR_D / 2.0
    thru = cq.Solid.makeCylinder(r_thru, THICKNESS + 0.4, cq.Vector(x, y, FACE_Z - 0.2))
    head_clear = cq.Solid.makeCylinder(r_head, WEB_TOP_Z - (FACE_Z - 0.2),
                                       cq.Vector(x, y, FACE_Z - 0.2))
    cone = cq.Solid.makeCone(r_thru + SCREW_CSK_CHAMFER, r_thru, SCREW_CSK_CHAMFER,
                             cq.Vector(x, y, WEB_TOP_Z))
    return thru.fuse(head_clear).fuse(cone).clean()


def build_wall_mount():
    """Return (wall_mount_solid, features_dict) in engineering assembly coordinates."""
    # 0. Outer boundary envelope (152 x 88 x 5.4 mm, R=6 corners, dual-mic corner chamfers)
    outer_env = rr(WIDTH, HEIGHT, 6.0, FACE_Z, THICKNESS, 0.0, CENTRE_Y)
    mic_step_r = (cq.Workplane('XY', origin=(0, 0, FACE_Z - 0.5))
                  .polyline([(63.0, -50.0), (80.0, -50.0), (80.0, -42.2), (66.8, -42.2)])
                  .close().extrude(THICKNESS + 1.0).val())
    outer_env = outer_env.cut(mic_step_r).cut(mic_step_r.mirror('YZ')).clean()

    # 1. Thin 1.6 mm solid wall-contact deck (8 layers -> zero sparse infill, zero bridges!)
    deck = outer_env.intersect(box(WIDTH + 2.0, HEIGHT + 2.0, WEB_T + 0.1,
                                   0.0, CENTRE_Y, WEB_TOP_Z))

    # 2. Raised 5.4 mm tall monocoque T-rib stiffening skeleton (z = FACE_Z .. BACK_Z)
    inner_bay = rr(WIDTH - 2.0 * FRAME_WALL, HEIGHT - 2.0 * FRAME_WALL, 3.0,
                   FACE_Z - 0.2, THICKNESS + 0.4, 0.0, CENTRE_Y)
    skeleton_parts = [
        outer_env.cut(inner_bay),
        cq.Solid.makeCylinder(CENTER_COLLAR_OD / 2.0, THICKNESS,
                              cq.Vector(CENTER_HOLE_XY[0], CENTER_HOLE_XY[1], FACE_Z)),
        # Compact symmetric gravity-hook aperture-cover towers (cover expanded slot + >=1 mm)
        rr(14.0, 21.5, 2.5, FACE_Z, THICKNESS, -62.5, -31.5),
        rr(14.0, 21.5, 2.5, FACE_Z, THICKNESS, 62.5, -31.5),
        # Tie left hook tower seamlessly into the -X outer flange & mic chamfer (zero notch)
        box(10.0, 21.5, THICKNESS, -71.5, -31.5, FACE_Z),
        # Upper full-width horizontal beam at Y=+8.5
        box(WIDTH, RIB_W, THICKNESS, 0.0, 8.5, FACE_Z),
        # Lower hook-tie horizontal beams at Y=-22.5 (below +X USB corridor, above lower holes)
        box(65.0, 2.0, THICKNESS, -43.5, -22.5, FACE_Z),
        box(58.0, 2.0, THICKNESS, 40.0, -22.5, FACE_Z),
        # Left & right vertical columns at X=±43.5 (between VESA ±37.5 and keyholes/outer ±50)
        box(RIB_W, HEIGHT, THICKNESS, -43.5, CENTRE_Y, FACE_Z),
        box(RIB_W, 50.5, THICKNESS, 43.5, 16.75, FACE_Z),       # upper +X down to Y=-8.5
        box(RIB_W, 26.5, THICKNESS, 43.5, -32.75, FACE_Z),      # lower +X below Y=-19.5
        # Right cable-channel upper guide rib (Y=-7.5, X=36..70, clear of 86-box heads)
        box(34.0, RIB_W, THICKNESS, 53.0, -7.5, FACE_Z),
        # Upper-center flanking ribs (X=±11.5, between top leveling slot & upper clip slots)
        box(RIB_W, 24.0, THICKNESS, -11.5, 30.0, FACE_Z),
        box(RIB_W, 24.0, THICKNESS, 11.5, 30.0, FACE_Z),
        # Bottom cable-exit flanking guide walls (X=±11.0, framing the 20 mm bottom cable exit)
        box(2.0, 26.0, THICKNESS, -11.0, -33.0, FACE_Z),
        box(2.0, 26.0, THICKNESS, 11.0, -33.0, FACE_Z),
    ]

    plate = deck
    for s in skeleton_parts:
        plate = plate.fuse(s)
    plate = plate.intersect(outer_env).clean()

    # 3. Front-facing 4.4 mm deep cable routing channels (stopping on 1.0 mm solid tie floor
    #    so the central Ø42 mm circle stays a complete closed ring & lower halves stay tied!)
    cut_z = FACE_Z - 0.1
    cut_d = CHANNEL_DEPTH + 0.1
    bottom_exit = box(BOTTOM_EXIT_WIDTH, 28.0, cut_d, 0.0, -34.0, cut_z)
    side_corridor = box(62.0, SIDE_CORRIDOR_Y[1] - SIDE_CORRIDOR_Y[0], cut_d,
                        46.0, sum(SIDE_CORRIDOR_Y) / 2.0, cut_z)
    side_shelf = box(8.0, (SIDE_SHELF_Y[1] - SIDE_SHELF_Y[0]) + 1.0, cut_d,
                     SIDE_SHELF_X_MIN + 4.0, (SIDE_SHELF_Y[0] - 1.0 + SIDE_SHELF_Y[1]) / 2.0, cut_z)
    # 45-deg cable-glide bevel on top-right corner of right hook tower (clears X<=65.9 aperture)
    hook_bevel = (cq.Workplane('XY', origin=(0, 0, cut_z))
                  .polyline([(66.5, -19.5), (70.5, -19.5), (70.5, -23.5)])
                  .close().extrude(cut_d).val())
    plate = plate.cut(bottom_exit.fuse(side_corridor).fuse(side_shelf).fuse(hook_bevel).clean())

    # 4. Large smooth weight-reduction & ventilation/tie windows in non-load-bearing bays
    left_window = rr(23.0, 24.0, 5.0, FACE_Z - 0.2, THICKNESS + 0.4, -58.5, -7.0)
    right_tie_win = rr(20.0, 9.5, 3.2, FACE_Z - 0.2, THICKNESS + 0.4, 57.5, 0.5)
    upper_vent_l = rr(13.0, 15.0, 4.0, FACE_Z - 0.2, THICKNESS + 0.4, -33.0, 19.0)
    upper_vent_r = rr(13.0, 15.0, 4.0, FACE_Z - 0.2, THICKNESS + 0.4, 33.0, 19.0)
    lower_vent_l = rr(15.0, 11.5, 3.5, FACE_Z - 0.2, THICKNESS + 0.4, -33.0, -14.0)
    plate = plate.cut(left_window.fuse(right_tie_win).fuse(upper_vent_l)
                      .fuse(upper_vent_r).fuse(lower_vent_l))

    # 5. Complete closed central Ø42 mm through-wall cable hole (+ 0.6 mm front anti-chafe lip)
    r_center = CENTER_HOLE_D / 2.0
    center_hole = cq.Solid.makeCylinder(r_center, THICKNESS + 0.4,
                                        cq.Vector(CENTER_HOLE_XY[0], CENTER_HOLE_XY[1], FACE_Z - 0.2))
    center_chamfer = cq.Solid.makeCone(r_center + CENTER_LIP_CHAMFER, r_center,
                                       CENTER_LIP_CHAMFER,
                                       cq.Vector(CENTER_HOLE_XY[0], CENTER_HOLE_XY[1], FACE_Z))
    plate = plate.cut(center_hole.fuse(center_chamfer))

    # 6. Multi-scenario mounting holes & slots in the 1.6 mm solid deck
    for x, y in WALL_HOLES:
        plate = plate.cut(_m4_deck_hole(x, y))
    for x in KEYHOLE_X:
        entry = cq.Solid.makeCylinder(KEYHOLE_ENTRY_D / 2.0, THICKNESS + 0.4,
                                      cq.Vector(x, KEYHOLE_ENTRY_Y, FACE_Z - 0.2))
        neck = _capsule_z(x, KEYHOLE_ENTRY_Y, x, KEYHOLE_SEAT_Y, KEYHOLE_SLOT_W,
                          FACE_Z - 0.2, THICKNESS + 0.4)
        plate = plate.cut(entry.fuse(neck))
    for x in BOX86_X_CENTRES:
        dx = BOX86_TRAVEL / 2.0
        plate = plate.cut(_capsule_z(x - dx, BOX86_Y, x + dx, BOX86_Y, BOX86_SLOT_W,
                                     FACE_Z - 0.2, THICKNESS + 0.4))
    dx_top = TOP_SLOT_TRAVEL / 2.0
    plate = plate.cut(_capsule_z(TOP_SLOT_XY[0] - dx_top, TOP_SLOT_XY[1],
                                 TOP_SLOT_XY[0] + dx_top, TOP_SLOT_XY[1], TOP_SLOT_W,
                                 FACE_Z - 0.2, THICKNESS + 0.4))
    for cx, cy, w, h in CLIP_SLOTS:
        plate = plate.cut(rr(w, h, min(w, h) * 0.35, FACE_Z - 0.2, THICKNESS + 0.4, cx, cy))

    # 7. Standard lower gravity hooks (X = ±62.5, Y = -28, direction = +1)
    features = {}
    for x in SPEC['columns']:
        hook = hanger(x, -28.0)
        plate = plate.fuse(hook)
        features['hook_left' if x < 0 else 'hook_right'] = hook

    return plate.clean(), features
