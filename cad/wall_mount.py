"""One-piece flush wall-mount backplate with bottom cable pass-through and USB-C side guide.

Engineering frame (+Y up, +Z rear):
- Mates flush to the shell rear plane at Z = SPEC['face_z'] (22.03 mm), sharing
  the exact lower gravity-hook interface (X = ±62.5, Y = -28, 8 mm downward drop).
- Prints flat with its wall-contact back face (Z = 32.03 mm) directly on the bed,
  so the front-facing 7.8 mm deep cable channel, 45-degree M4 countersinks, and
  upward-growing 51.6-degree gravity hooks are 100% support-free with zero bridges.
"""
import cadquery as cq
from primitives import box, rr
from interface import hanger, SPEC

FACE_Z = SPEC['face_z']
THICKNESS = 10.0
BACK_Z = FACE_Z + THICKNESS
BACK_FLOOR = 2.2
CHANNEL_DEPTH = THICKNESS - BACK_FLOOR  # 7.8 mm open channel facing shell
CHANNEL_FLOOR_Z = BACK_Z - BACK_FLOOR   # 29.83 mm

WIDTH = 152.0
Y_TOP = 42.0
Y_BOT = -46.0
HEIGHT = Y_TOP - Y_BOT
CENTRE_Y = (Y_TOP + Y_BOT) / 2.0

# Symmetric 90 x 60 mm M4 wall-mount hole pattern
WALL_HOLES = [(-45.0, 30.0), (45.0, 30.0), (-45.0, -30.0), (45.0, -30.0)]
SCREW_CLEAR_D = 4.5
SCREW_HEAD_D = 9.0
SCREW_CBORE_DEPTH = 3.5  # Z = 22.03 .. 25.53; then 45 deg cone to Z = 27.78 (4.25 mm solid clamp)

BOTTOM_EXIT_WIDTH = 24.0
SIDE_GUIDE_Y = (-20.5, 12.0)       # Wide entry into central bay (clears H2 USB-C & USB-A)
SIDE_SHELF_X_MIN = 70.0            # Outside right lower aperture cover (X <= 68.5)
SIDE_SHELF_Y = (-42.2, 12.0)       # Vertical transition shelf serving H1 (-33.9) & H2 (-18.65)

PARAMETERS = dict(
    wall_mount_width=WIDTH,
    wall_mount_height=HEIGHT,
    wall_mount_thickness=THICKNESS,
    wall_mount_back_floor=BACK_FLOOR,
    wall_mount_channel_depth=round(CHANNEL_DEPTH, 2),
    wall_mount_hook_y=-28.0,
    wall_mount_screw_pattern=[90.0, 60.0],
    wall_mount_screw_size='M4 countersunk or pan-head',
    wall_mount_bottom_cable_exit=[BOTTOM_EXIT_WIDTH, round(CHANNEL_DEPTH, 2)],
    wall_mount_usb_side_guide='+X (front-left USB side), Y=-42.2..+12.0 mm',
    wall_mount_style='one_piece_flush_wall_plate',
)


def to_print(shape):
    """Wall-contact back face (BACK_Z) flat on the bed, hooks pointing straight up."""
    return shape.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, BACK_Z))


def _m4_countersunk_hole(x, y):
    """Through-hole + self-supporting 45-degree countersink + deep front counterbore."""
    r_thru = SCREW_CLEAR_D / 2.0
    r_head = SCREW_HEAD_D / 2.0
    cone_h = r_head - r_thru  # 45 deg cone: 2.25 mm
    z_cbore_end = FACE_Z + SCREW_CBORE_DEPTH
    z_cone_end = z_cbore_end + cone_h
    thru = cq.Solid.makeCylinder(r_thru, THICKNESS + 0.4, cq.Vector(x, y, FACE_Z - 0.2))
    cbore = cq.Solid.makeCylinder(r_head, SCREW_CBORE_DEPTH + 0.2, cq.Vector(x, y, FACE_Z - 0.2))
    cone = cq.Solid.makeCone(r_head, r_thru, cone_h, cq.Vector(x, y, z_cbore_end))
    return thru.fuse(cbore).fuse(cone).clean()


def build_wall_mount():
    """Return (wall_mount_solid, features_dict) in engineering assembly coordinates."""
    # 1. Outer contoured slab (152 x 88 x 10 mm) with R=6 rounded corners
    plate = rr(WIDTH, HEIGHT, 6.0, FACE_Z, THICKNESS, 0.0, CENTRE_Y)

    # 2. Chamfer both lower outer corners to keep both full 3.2 mm microphone rays
    #    (X = ±68, Y = -44.9) completely open while covering lower apertures (Y >= -41.5).
    mic_step_r = (cq.Workplane('XY', origin=(0, 0, FACE_Z - 0.5))
                  .polyline([(63.0, -50.0), (80.0, -50.0), (80.0, -42.2), (66.8, -42.2)])
                  .close().extrude(THICKNESS + 1.0).val())
    plate = plate.cut(mic_step_r).cut(mic_step_r.mirror('YZ'))

    # 3. Front-facing 7.8 mm deep open cable routing cavity (Z = 22.03 .. 29.83):
    #    - Central roomy bay between the 4 screw bosses (reduces weight & houses slack)
    #    - Bottom center 24 x 7.8 mm cable pass-through mouth (passes full USB-C plugs)
    #    - Wide +X (front-left USB side) horizontal transition channel above right hook tower
    #    - +X outer vertical transition shelf (X >= 70) guiding lower USB-C (H1, Y=-33.9)
    #      around the right hook tower into the main channel without nearing the mic.
    cut_z = FACE_Z - 0.1
    cut_d = CHANNEL_DEPTH + 0.1  # stops cleanly at CHANNEL_FLOOR_Z = 29.83 mm

    # Central vertical bay between screw bosses (X in [-33, +33], Y in [-20.5, +33.5])
    central_bay = rr(66.0, 54.0, 6.0, cut_z, cut_d, 0.0, 6.5)
    # Left (-X) weight-saving recess between left rim (X=-66) and central bay
    left_bay = rr(38.0, 32.5, 5.0, cut_z, cut_d, -47.0, -4.25)
    # Bottom center cable pass-through exit (24 mm wide, exiting past Y=-46)
    bottom_exit = box(BOTTOM_EXIT_WIDTH, 32.0, cut_d, 0.0, -33.0, cut_z)
    # Smooth flared throat joining bottom_exit (X=±12) into central_bay (X=±33)
    flare = (cq.Workplane('XY', origin=(0, 0, cut_z))
             .polyline([(-12.0, -25.0), (12.0, -25.0), (24.0, -14.0), (-24.0, -14.0)])
             .close().extrude(cut_d).val())
    # Wide +X (USB side) horizontal entry corridor (Y in [-20.5, +12.0], X from 0 out past +76)
    side_corridor = box(78.0, SIDE_GUIDE_Y[1] - SIDE_GUIDE_Y[0], cut_d,
                        39.0, sum(SIDE_GUIDE_Y) / 2.0, cut_z)
    # Outer +X vertical transition shelf (X in [70.0, 78.0], Y in [-43.0, +12.0])
    side_shelf = box(8.0, SIDE_SHELF_Y[1] - SIDE_SHELF_Y[0] + 1.0, cut_d,
                     SIDE_SHELF_X_MIN + 4.0, (SIDE_SHELF_Y[0] - 1.0 + SIDE_SHELF_Y[1]) / 2.0, cut_z)
    # Smooth 45-degree bevel on top-right corner of right hook tower so a cable
    # routed up from H1 (Y=-33.9) glides into side_corridor without a sharp edge
    # (expanded right lower aperture ends at X<=65.9 above Y=-30.5, so this stays clear).
    hook_corner_bevel = (cq.Workplane('XY', origin=(0, 0, cut_z))
                         .polyline([(66.8, -20.5), (70.5, -20.5), (70.5, -24.2)])
                         .close().extrude(cut_d).val())

    cavity = (central_bay.fuse(left_bay).fuse(bottom_exit).fuse(flare)
              .fuse(side_corridor).fuse(side_shelf).fuse(hook_corner_bevel).clean())
    plate = plate.cut(cavity)

    # 4. Four M4 countersunk/counterbored wall mounting holes (90 x 60 mm rectangle)
    for x, y in WALL_HOLES:
        plate = plate.cut(_m4_countersunk_hole(x, y))

    # 5. Two standard lower gravity hooks (X = ±62.5, Y = -28, direction = +1)
    #    Screen drops down 8 mm onto the fixed wall plate; hooks point straight up
    #    in print orientation (51.6 deg slope -> 100% support-free, identical to speaker).
    features = {}
    for x in SPEC['columns']:
        hook = hanger(x, -28.0)
        plate = plate.fuse(hook)
        features['hook_left' if x < 0 else 'hook_right'] = hook

    return plate.clean(), features
