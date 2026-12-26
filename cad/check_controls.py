"""Sample the free and posed controls. Kinematic geometry check, not FEA/fatigue proof."""
import math
import cadquery as cq
from primitives import box
from side_controls import (
    key, slider, slider_bar, slider_tower,
    SW, KEYS, SLIDER_BAR_ROOT_X, SLIDER_BAR_TIP_X, SLIDER_BAR_W, SLIDER_BAR_H,
    SLIDER_BAR_CHAMFER, KEY_BAR_ROOT_X, KEY_BAR_TIP_X, KEY_BAR_H,
)


def _bar_wire(x, cy, cz, twist_deg):
    ch = SLIDER_BAR_CHAMFER
    hw = SLIDER_BAR_W / 2.0
    hh = SLIDER_BAR_H / 2.0
    pts = [(-hw + ch, hh), (hw - ch, hh), (hw, hh - ch),
           (hw, -hh), (-hw, -hh), (-hw, hh - ch)]
    w = cq.Workplane('YZ', origin=(x, cy, cz)).polyline(pts).close().val()
    return w.rotate((x, cy, cz), (x + 1.0, cy, cz), twist_deg)


def posed_slider(dy):
    """Coupled torsion + XY-bending pose of the bed-level X-bar and rigid vertical tower.

    With a 14.0 mm X-bar (1.20 x 1.20 mm) driving a fork at Z=9.80 (dZ=11.6 mm),
    ~77% of tip Y-displacement comes from bar torsion about X and ~23% from
    in-plane XY cantilever bending of the bar.
    """
    if abs(dy) < 1e-6:
        return slider()
    z_mid = 22.0 - SLIDER_BAR_H / 2.0  # 21.40 mm
    dz = z_mid - 9.80                  # 11.60 mm
    L = SLIDER_BAR_TIP_X - SLIDER_BAR_ROOT_X  # 14.0 mm
    # Partition displacement into bending (~23%) and torsion (~77%) matching
    # analytical E=2800 MPa / G=1037 MPa stiffness ratio for 1.20 x 1.20 mm bar.
    dy_bend = 0.23 * dy
    dy_tors = 0.77 * dy
    # Note right-hand rule around +X: rotating a point at (z_mid - dz) by +angle
    # moves Y by +dz * sin(angle)! Check: (0, 0, -dz) rotated +theta around +X ->
    # y' = y cos - z sin = +dz * sin(theta).
    theta = math.asin(dy_tors / dz)
    theta_deg = math.degrees(theta)

    # Loft twisted & bent X-bar along 7 stations from root to tip.
    stations = []
    for i in range(7):
        u = i / 6.0
        x = SLIDER_BAR_ROOT_X + u * L
        # Cantilever bending shape: (3 u^2 - u^3) / 2
        y_off = dy_bend * (1.5 * u * u - 0.5 * u * u * u)
        stations.append(_bar_wire(x, SW + y_off, z_mid, u * theta_deg))
    bar = cq.Solid.makeLoft(stations, ruled=True)

    # Rigid vertical tower translates by dy_bend and rotates by theta about X-axis at tip.
    tower = (slider_tower()
             .rotate((SLIDER_BAR_TIP_X, SW, z_mid),
                     (SLIDER_BAR_TIP_X + 1.0, SW, z_mid), theta_deg)
             .translate((0.0, dy_bend, 0.0)))
    return bar.fuse(tower).clean()


def installed(body, dy=0.0):
    """Return (fixed_shell, posed_slider_solid). Zero prebend (dy=0) at rest."""
    if abs(dy) < 1e-6:
        return body.cut(slider()), slider()
    cut_env = box(SLIDER_BAR_TIP_X - SLIDER_BAR_ROOT_X + 3.0, 9.0, 16.0,
                  (SLIDER_BAR_ROOT_X + SLIDER_BAR_TIP_X) / 2 + 1.0, SW, 7.0)
    free = slider().intersect(cut_env)
    fixed = body.cut(free)
    return fixed, posed_slider(dy)


def check_controls(body, parts, checks):
    # 1. Free slider sits with ZERO prebend around both board detents!
    raw = body.intersect(parts[1203]).Volume()
    gap = slider().distance(parts[1203])
    checks['slider_seated'] = {
        'free_overlap_mm3': round(raw, 6),
        'offset_mm': 0.0,
        'free_clearance_mm': round(gap, 4),
        'seated_intersection_mm3': round(raw, 7),
        'pass': raw < 1e-5 and gap > 0.08 and body.isValid() and len(body.Solids()) == 1,
    }
    print('seat', checks['slider_seated'], flush=True)

    # 2. Check full toggling stroke in both directions (-Y to Detent A, +Y to Detent B).
    fixed = body.cut(slider())
    local = fixed.intersect(box(20.0, 18.0, 18.0, 79.0, SW, 5.0))
    lever = parts[1203].intersect(box(4.0, 8.0, 4.0, 83.5, SW, 8.0))
    housing = parts[1199]
    stroke_full = 2.30
    for sign, label in [(-1, 'a'), (1, 'b')]:
        target = lever if sign < 0 else lever.mirror('XZ', (0, SW, 0))
        volumes = []
        for stroke in [0.80, 1.55, stroke_full]:
            moving = posed_slider(stroke * sign)
            volumes.append(
                moving.intersect(local).Volume()
                + moving.intersect(parts[0]).Volume()
                + moving.intersect(housing).Volume()
            )
        # Inner fork tooth reaches past the far detent face, proving positive drive.
        drive = moving.intersect(target).Volume()
        checks[f'slider_{label}_travel'] = {
            'stroke_mm': stroke_full,
            'drive_overlap_mm3': round(drive, 5),
            'obstruction_mm3': round(max(volumes), 6),
            'pass': max(volumes) < 0.001 and drive > 0.004,
        }
        print(label, checks[f'slider_{label}_travel'], flush=True)

    # 3. Screen angled entry into the FREE (unpushed!) zero-prebend fork.
    section = body.intersect(box(12.0, 14.0, 22.0, 82.0, SW, 0.0))
    path = []
    for deg in [30, 20, 12, 8, 6, 4, 2, 1, 0]:
        path.append(lever.rotate((82.14, 0, 0), (82.14, 1, 0), -deg).intersect(section).Volume())
    checks['slider_angled_entry'] = {'peak_mm3': round(max(path), 6), 'pass': max(path) < 0.001}
    print('lever insertion', path, flush=True)

    # 4. Right dual keys: bed-level X diving-board rotates cleanly about its midpoint pivot.
    z_key_mid = 22.0 - KEY_BAR_H / 2.0  # 21.50 mm
    x_key_piv = (KEY_BAR_ROOT_X + KEY_BAR_TIP_X) / 2.0  # -80.50 mm
    dz_key = z_key_mid - 10.45  # 11.05 mm
    for i, y in zip((735, 736), KEYS):
        k = key(y)
        button = parts[i]
        kgap = k.distance(button)
        # Moving leaf + push rib (above bed flexure) rotates about virtual diving-board hinge.
        nose = k.intersect(box(8.0, 7.0, 15.0, -83.5, y, 6.0))
        nonmoving = body.intersect(box(14.0, 9.0, 18.0, -82.0, y, 5.0)).cut(k)

        def press_dx(dx):
            ang = math.degrees(math.asin(dx / dz_key))
            # Rotate around +Y axis at (x_key_piv, y, z_key_mid):
            # point at z_key_mid - dz moves +X by +dz * sin(-ang)? Wait:
            # R_y(a) maps (x, z) -> (x cos a + z sin a, -x sin a + z cos a).
            # For z = -dz < 0, x' = -dz * sin(a). So negative angle moves +X (inward)!
            return nose.rotate((x_key_piv, y, z_key_mid), (x_key_piv, y + 1.0, z_key_mid), -ang)

        # 0.25 mm static gap + 0.25 mm assumed switch stroke = 0.50 mm actuation.
        pressed = press_dx(0.55)
        pin = button.intersect(box(0.54, 3.0, 3.0, -80.16, y, 9.0))
        drive = pressed.intersect(pin.translate((0.25, 0, 0))).Volume()
        btn_housing = button.intersect(box(5.0, 6.0, 5.0, -77.37, y, 8.0))
        blocked = sum(pressed.intersect(v).Volume() for v in [btn_housing, parts[0], nonmoving])
        # Hard travel stop engages cleanly around 0.75..0.85 mm.
        stop = press_dx(0.90).intersect(nonmoving).Volume()
        kpath = [button.rotate((82.14, 0, 0), (82.14, 1, 0), -a).intersect(k).Volume()
                 for a in [5, 3, 2, 1.5, 1, 0.5, 0]]
        item = {
            'gap_mm': round(kgap, 4),
            'assumed_key_stroke_mm': 0.25,
            'drive_mm3': round(drive, 6),
            'blocked_mm3': round(blocked, 6),
            'stop_overlap_mm3': round(stop, 6),
            'insertion_mm3': round(max(kpath), 6),
            'pass': (0.20 < kgap < 0.30 and drive > 0.001 and blocked < 0.001
                     and stop > 0.005 and max(kpath) < 0.001),
        }
        checks[f'key{i - 734}_press'] = item
        print(i, item, flush=True)

    return body
