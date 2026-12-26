"""Print-in-place side controls using bed-level XY-plane flexures.

X is normal to the side walls, +Z is towards the build plate (rear face at Z=22).
Both the left slider (bed-level X torsion-bending bar + zero-prebend self-centering
fork) and right dual keys (bed-level X diving-board flexures) shift bending strain
into continuous XY-plane filament fibers rather than Z-axis inter-layer tension.
"""
import cadquery as cq
from primitives import box

KEYS = (38.225, 29.376)
SW = 34.418
TIP = 80.68

# Left slider: zero-prebend wide fork straddling both board detents (32.643..36.193).
FORK = 3.85
SLIDER_BAR_ROOT_X = 70.5
SLIDER_BAR_TIP_X = 84.5
SLIDER_BAR_W = 1.20       # along Y (3 fused Arachne walls)
SLIDER_BAR_H = 1.20       # along Z from bed Z=22.0 (6 solid layers)
SLIDER_BAR_CHAMFER = 0.25 # bottom-edge 45 deg bevel clears wall_mount when twisted
SLIDER_TOWER_W = 3.60     # sturdy vertical tower along Y (~1.2 MPa Z-stress)
SLIDER_TOWER_T = 1.25     # along X (84.25..85.50)

# Right dual keys: bed-level X diving-boards (100% XY continuous filaments).
KEY_BAR_ROOT_X = -76.5
KEY_BAR_TIP_X = -84.5
KEY_BAR_W = 5.00          # along Y
KEY_BAR_H = 1.00          # along Z from bed Z=22.0 (5 solid layers)
KEY_LEAF_W = 5.60         # along Y
KEY_LEAF_T = 1.20         # sturdy vertical leaf along X (-85.50..-84.30)
KEY_SLOT = 0.65

# Socket-face centres measured on the manufacturer's assembly, not body centres.
USB = {
    'usb_a': (0.1, 12.25, 16.4, 9.2, 0.95),
    'usb_c_1': (-33.915, 10.47, 12.4, 6.45, 0.95),
    'usb_c_2': (-18.65005, 10.47, 12.4, 6.45, 0.95),
}

PARAMETERS = dict(
    side_ports_yz={k: dict(zip(('y', 'z', 'width', 'height', 'corner_clip'), v))
                   for k, v in USB.items()},
    usb_mouth_chamfer=0.25,
    usb_inner_land_x=82.55,
    key_centres_y=list(KEYS),
    key_tip_x=-TIP,
    key_stem_thickness=KEY_LEAF_T,
    key_flexure_length=round(abs(KEY_BAR_TIP_X - KEY_BAR_ROOT_X), 2),
    key_flexure_thickness_z=KEY_BAR_H,
    key_slot=KEY_SLOT,
    slider_centre_y=SW,
    slider_fork_width=FORK,
    slider_bar_length=round(SLIDER_BAR_TIP_X - SLIDER_BAR_ROOT_X, 2),
    slider_bar_section=[SLIDER_BAR_W, SLIDER_BAR_H],
    slider_tower_width=SLIDER_TOWER_W,
    slider_static_prebend_mm=0.0,
)


def yz(x0, x1, y, z, w, h, r):
    return (cq.Workplane('YZ', origin=(x0, y, z)).sketch().rect(w, h)
            .vertices().fillet(r).finalize().extrude(x1 - x0).val())


def ramp(y, width, points):
    return (cq.Workplane('XZ', origin=(0, y + width / 2, 0))
            .polyline(points).close().extrude(width).val())


def usb_ports(body):
    for y, z, w, h, r in USB.values():
        # Return the inner wall toward the metal face and keep the glass seat free.
        lo = z - h / 2 - 1.10
        hi = z + h / 2 + 1.00
        inner = PARAMETERS['usb_inner_land_x']
        collar = ramp(y, w + 2.2, [(83.8, lo), (inner, lo), (inner, hi), (83.8, hi + 1.3)])
        body = body.fuse(collar)
        c = PARAMETERS['usb_mouth_chamfer']

        def wire(x, offset):
            a, b = w / 2 + offset, h / 2 + offset
            k = r + 0.586 * offset
            return (cq.Workplane('YZ', origin=(x, y, z))
                    .polyline([(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k),
                               (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)])
                    .close().val())

        cut = cq.Solid.makeLoft([wire(80, 0), wire(85.5 - c, 0), wire(85.5, c), wire(86, c)],
                                ruled=True)
        body = body.cut(cut)
    return body.clean()


def key(y):
    """Bed-level X diving-board flexure driving a sturdy 1.20 mm vertical key leaf.

    Pushing inward (+X) bends the bed-level diving-board inward (-Z, into the
    hollow interior) with continuous XY-plane filament tension (~8 MPa at
    actuation, ~12 MPa at the 0.75 mm hard stop).
    """
    # Bed-level horizontal flexure anchored into the rear wall at X = -76.5.
    # Overlap 0.6 mm into the fixed rear wall for a solid root fusion.
    bar = box(abs(KEY_BAR_TIP_X - KEY_BAR_ROOT_X) + 0.6, KEY_BAR_W, KEY_BAR_H,
              (KEY_BAR_ROOT_X + KEY_BAR_TIP_X) / 2 + 0.3, y, 22.0 - KEY_BAR_H)
    # Vertical leaf matching the shell's 1.0 mm 45-deg rear bevel (Z=22->21, X=-84.5->-85.5).
    leaf_prof = [(-84.5, 22.0), (-85.5, 21.0), (-85.5, 7.4), (-84.3, 7.4),
                 (-84.3, 21.0), (-83.5, 21.0), (-83.5, 22.0)]
    leaf = ramp(y, KEY_LEAF_W, leaf_prof)
    # Keep the leaf width at KEY_BAR_W on the bed, flaring at 45 deg to KEY_LEAF_W above Z=21.0.
    w_clip = (cq.Workplane('YZ', origin=(-86.5, y, 0))
              .polyline([(-KEY_BAR_W / 2, 22.2), (KEY_BAR_W / 2, 22.2),
                         (KEY_BAR_W / 2, 21.0), (KEY_LEAF_W / 2, 20.6),
                         (KEY_LEAF_W / 2, 7.0), (-KEY_LEAF_W / 2, 7.0),
                         (-KEY_LEAF_W / 2, 20.6), (-KEY_BAR_W / 2, 21.0)])
              .close().extrude(4.0).val())
    leaf = leaf.intersect(w_clip)
    # 45-deg self-supporting inward push rib terminating 0.25 mm from board plunger.
    push = ramp(y, 2.4, [(-84.5, 9.55), (-TIP, 9.55), (-TIP, 11.35), (-84.5, 15.17)])
    # Tactile raised outer pad, bottom-clipped at 45 deg for zero overhang.
    pad = yz(-85.95, -85.25, y, 10.5, 5.2, 4.4, 1.55)
    pad = cq.Workplane(obj=pad).faces('<X').edges().fillet(0.18).val()
    pad = pad.intersect(ramp(y, 7.0, [(-86.2, 7.0), (-85.0, 7.0), (-85.0, 13.3), (-86.2, 12.10)]))
    return bar.fuse(leaf, push, pad).clean()


def slider_bar():
    """Bed-level X torsion-bending bar (X=70.5..84.5, Z=20.8..22.0)."""
    ch = SLIDER_BAR_CHAMFER
    hw = SLIDER_BAR_W / 2.0
    z_top = 22.0 - SLIDER_BAR_H
    pts = [(-hw + ch, 22.0), (hw - ch, 22.0), (hw, 22.0 - ch),
           (hw, z_top), (-hw, z_top), (-hw, 22.0 - ch)]
    # Extend 0.6 mm into fixed rear wall at root X=70.5 for clean union.
    return (cq.Workplane('YZ', origin=(SLIDER_BAR_ROOT_X - 0.6, SW, 0))
            .polyline(pts).close()
            .extrude(SLIDER_BAR_TIP_X - SLIDER_BAR_ROOT_X + 0.6).val())


def slider_tower():
    """Sturdy vertical tower, thumb grip, and zero-prebend flared fork."""
    hw_bar = SLIDER_BAR_W / 2.0
    hw_twr = SLIDER_TOWER_W / 2.0
    hw_head = FORK / 2.0 + 1.15  # 1.925 + 1.15 = 3.075 mm -> outer fork span 6.15 mm
    # Vertical body in YZ, flared cleanly at 45 deg in print order (Z=22 -> Z=7.8).
    # Tower matches shell's 1.0 mm 45-deg rear bevel (X=84.5 at Z=22 -> X=85.5 at Z=21).
    yz_prof = [
        (-hw_bar, 22.0), (hw_bar, 22.0), (hw_bar, 20.8),
        (hw_twr, 19.6), (hw_twr, 14.0), (hw_head, 14.0 - (hw_head - hw_twr)),
        (hw_head, 7.8), (-hw_head, 7.8),
        (-hw_head, 14.0 - (hw_head - hw_twr)), (-hw_twr, 14.0),
        (-hw_twr, 19.6), (-hw_bar, 20.8),
    ]
    core = (cq.Workplane('YZ', origin=(84.25, SW, 0))
            .polyline(yz_prof).close().extrude(1.25).val())
    # Clip bottom rear bevel so outer face slopes 45 deg from (84.5, 22) to (85.5, 21)
    # and anchor seamlessly into the X-bar at X=83.6..84.5.
    bevel_env = ramp(SW, 8.0, [(83.5, 22.0), (84.5, 22.0), (85.5, 21.0),
                               (85.5, 7.5), (83.5, 7.5)])
    core = core.intersect(bevel_env)
    # Add a small 45-deg heel gusset tying the X-bar (X=83.6..84.5) into the tower (X=84.25).
    gusset = ramp(SW, SLIDER_BAR_W, [(83.55, 22.0), (84.5, 22.0), (84.5, 20.1), (83.55, 20.8)])
    core = core.fuse(gusset).clean()

    # Outer thumb grip pad (4.8 x 4.4 mm, bottom-clipped at 45 deg for zero overhang).
    grip = yz(85.35, 86.02, SW, 10.0, 4.8, 4.4, 0.95)
    grip = cq.Workplane(obj=grip).faces('>X').edges().fillet(0.18).val()
    grip_clip = ramp(SW, 7.0, [(85.0, 7.0), (86.4, 7.0), (86.4, 11.4), (85.0, 12.8)])
    grip = grip.intersect(grip_clip)
    # Three vertical tactile grip ribs, also clipped by the same 45-deg ramp (zero flat overhang).
    for dy in (-1.20, 0.0, 1.20):
        rib = yz(85.94, 86.30, SW + dy, 10.0, 0.56, 3.0, 0.25).intersect(grip_clip)
        grip = grip.fuse(rib)

    # Zero-prebend open flared fork straddling both board detents (32.643..36.193).
    # Each tooth is 1.15 mm wide (3 Arachne lines), X=82.65..84.50 (clears PCB 82.01 & glass 82.14).
    tooth_w = 1.15
    fingers = []
    for side in (-1, 1):
        cy = SW + side * (FORK / 2.0 + tooth_w / 2.0)
        finger = ramp(cy, tooth_w, [(84.50, 7.80), (82.65, 7.80),
                                    (82.65, 10.85), (84.50, 12.70)])
        # Flared entry chamfer on the screen-facing side guides the board lever smoothly in.
        lead = (cq.Workplane('YZ', origin=(82.40, SW, 0))
                .polyline([(0, 7.7), (side * (FORK / 2.0 + 0.55), 7.7),
                           (side * (FORK / 2.0), 8.95), (0, 8.95)])
                .close().extrude(1.90).val())
        fingers.append(finger.cut(lead))
    return core.fuse(grip, *fingers).clean()


def slider():
    """Complete single-solid left slider (bed-level X-bar + tower + fork)."""
    return slider_bar().fuse(slider_tower()).clean()


def controls(body):
    body = usb_ports(body)

    # --- RIGHT DUAL KEYS ---
    # Inner anchor web tying both ends of each travel stop before its 6.9 mm bridge.
    body = body.fuse(ramp(33.8, 18.55, [(-83.8, 6.3), (-82.65, 6.3),
                                        (-82.65, 12.0), (-83.8, 13.15)]))
    for y in KEYS:
        # Side-wall aperture (6.90 mm wide -> 0.65 mm clearance around 5.60 mm leaf),
        # running from Z=6.8 down through the bed (Z=22.4) so the bed-level bar prints free.
        aperture = yz(-87.0, -82.6, y, 14.6, KEY_LEAF_W + 2 * KEY_SLOT, 15.6, 0.50)
        # Rear-floor U-slot freeing the bed-level X diving-board (X=-84.5..-76.5).
        bar_slot = box(abs(KEY_BAR_TIP_X - KEY_BAR_ROOT_X) + 1.5,
                       KEY_BAR_W + 2 * KEY_SLOT, 4.6,
                       (KEY_BAR_ROOT_X + KEY_BAR_TIP_X) / 2 - 0.75, y, 18.0)
        body = body.cut(aperture).cut(bar_slot)
        # Travel stop at X=-83.55..-82.65 -> 0.75 mm gap from 1.20 mm key leaf (-84.30).
        stop = box(0.90, 7.7, 2.25, -83.10, y, 6.40)
        body = body.fuse(stop, key(y))

    # --- LEFT SLIDER ---
    # Rear-floor U-slot freeing the bed-level X torsion-bending bar (X=70.5..84.5).
    # Bar width 1.20 mm inside 3.40 mm slot -> 1.10 mm clearance per side (max bend ~0.55 mm).
    slider_bar_slot = box(SLIDER_BAR_TIP_X - SLIDER_BAR_ROOT_X + 1.5,
                          SLIDER_BAR_W + 2.20, 4.6,
                          (SLIDER_BAR_ROOT_X + SLIDER_BAR_TIP_X) / 2 + 0.75, SW, 18.0)
    # Side-wall keyhole pocket: narrow lower channel around the 3.60 mm tower, flaring
    # cleanly at 45 deg into a 11.4 mm inner / 10.6 mm outer window for ±2.30 mm travel.
    # Pocket top ends at Z=6.80 (1.00 mm = 5 layers clear above slider top Z=7.80).
    pocket_pts = [
        (-1.70, 22.4), (1.70, 22.4),
        (1.70, 20.8), (3.60, 18.9), (3.60, 14.8),
        (5.70, 12.7), (5.70, 6.80),
        (-5.70, 6.80), (-5.70, 12.7),
        (-3.60, 14.8), (-3.60, 18.9), (-1.70, 20.8),
    ]
    pocket = (cq.Workplane('YZ', origin=(83.30, SW, 0))
              .polyline(pocket_pts).close().extrude(3.2).val())
    # Outer window cut slightly narrower (10.6 mm) in the outer wall (X=84.5..87) to keep
    # top bridge compact while clearing the 4.8 mm thumb grip across ±2.30 mm travel.
    outer_win = yz(84.45, 87.0, SW, 9.90, 10.6, 6.20, 0.55)
    body = body.cut(slider_bar_slot).cut(pocket).cut(outer_win)
    return body.fuse(slider()).clean()
