"""STEP glass profiles and local FPC clearances, in assembly coordinates."""
import cadquery as cq
from primitives import box

# Front lip and rear glass are different outlines in the manufacturer's solid.
GLASS_FRONT=(164.28,99.17,.25)
GLASS_REAR=(163.88,98.77,1.65)
LIP=.60
ENTRY_Z=-LIP-.1
SCREEN=dict(protective_lip=LIP,front_edge_radius=.45,rear_bevel=1.,
            width=171.,height=105.17,pocket_width=165.08,pocket_height=99.17,
            pocket_y=.5,enclosure_y=.5,glass_clearance_y_each=.2,
            glass_front_outline=list(GLASS_FRONT),glass_rear_outline=list(GLASS_REAR),
            front_mouth_height=99.77,front_lip_pocket_height=99.57,
            screen_reference_basis='STEP glass profiles; local FPC loops retained')
CAMERA=dict(camera_notch_width=10.,camera_notch_depth=10.,camera_notch_radius=.8,
            camera_cover_height=8.,camera_cover_width=28.,camera_cover_depth=12.,
            camera_cover_wall=2.,camera_crown_flat=8.,camera_inner_radius=1.,
            camera_cover_front='open',
            camera_reference='Tangent double arcs blend a 28 mm shoulder into the top rim. Open 10 x 6 mm cavity with 12 mm depth from glass datum, R1 inside. Rear slope runs out at the Z21 bevel.')


def glass_envelope(tolerance=.1):
    return box(GLASS_FRONT[0]+tolerance,GLASS_FRONT[1]+tolerance,.25,y=.5).fuse(
        box(GLASS_REAR[0]+tolerance,GLASS_REAR[1]+tolerance,1.65,y=.5,z=.25))


def flex_reliefs():
    # Both FPCs must enter from the open screen face. A roof can clear the
    # installed vendor pose yet trap the real ribbon during screen insertion.
    # Extend beyond the glass seat edge so no front lip remains across either entry.
    profiles={
        'touch_fpc':(-74.5,21.,[(-46.9,ENTRY_Z),(-50.7,ENTRY_Z),
                               (-50.7,10.8),(-46.9,10.8)]),
        'lcd_fpc':(-14.8,30.6,[(-46.8,ENTRY_Z),(-50.7,ENTRY_Z),
                               (-50.7,10.1),(-46.8,10.1)])}
    return {name:(cq.Workplane('YZ',origin=(x,0,0)).polyline(points).close()
                  .extrude(width).val()) for name,(x,width,points) in profiles.items()}


def camera_relief():
    # A narrow opening at the screen edge clears the camera head and ribbon.
    # The cut is no wider than the slot that has to stay open, so the rest of
    # the top rim is continuous material and shelters the camera area.
    # Do not extend it to the old rearward ribbon hole: that depth described
    # a different cable exit, not the camera body. Both values are provisional.
    width=CAMERA['camera_notch_width'];depth=CAMERA['camera_notch_depth']
    radius=CAMERA['camera_notch_radius']
    # End inside the open cavity without touching its ceiling or corner rounds.
    rear=(cq.Workplane('XZ',origin=(0,54,depth-2)).sketch().rect(width,4)
          .vertices().fillet(radius).finalize().extrude(20).val())
    entry=box(width,20,depth-radius-ENTRY_Z,0,44,ENTRY_Z)
    return rear.fuse(entry).clean()


def camera_cover(top_y,depth):
    """Two tangent arcs on each side tie the lens crown into the bezel."""
    half=CAMERA['camera_cover_width']/2.
    flat=CAMERA['camera_crown_flat']/2.
    h=CAMERA['camera_cover_height']
    t=CAMERA['camera_cover_wall']
    d=CAMERA['camera_cover_depth']
    # Each S-curve consists of two equal circular arcs, horizontal at both ends.
    run=(half-flat)/2.
    radius=(run**2+(h/2)**2)/h
    def roof(half_width,height,end):
        return (cq.Workplane('YZ',origin=(-half_width,top_y,0))
                .polyline([(0,ENTRY_Z),(height,ENTRY_Z),(height,d),(0,end)])
                .close().extrude(2*half_width).val())
    end=depth-SCREEN['rear_bevel']
    outer=(cq.Workplane('XY',origin=(0,top_y,-LIP))
           .moveTo(-half,0).radiusArc((-half+run,h/2),-radius)
           .radiusArc((-flat,h),radius).lineTo(flat,h)
           .radiusArc((half-run,h/2),radius).radiusArc((half,0),-radius)
           .close().extrude(depth+LIP).val().intersect(roof(half,h,end)))
    # Round only the inner ceiling. The lower corners meet the slot at full width.
    w=CAMERA['camera_notch_width']
    cavity=(cq.Workplane('XY',origin=(0,top_y,ENTRY_Z))
            .moveTo(-w/2,0).lineTo(w/2,0).lineTo(w/2,h-t).lineTo(-w/2,h-t)
            .close().extrude(depth-ENTRY_Z).edges('|Z and >Y')
            .fillet(CAMERA['camera_inner_radius']).val()
            .intersect(roof(w/2,h-t,end-t)))
    return outer.cut(cavity).clean()


def shell_blank(p):
    """Roll the exterior lip continuously around the display and camera."""
    top=p['enclosure_y']+p['height']/2
    raw=(cq.Workplane('XY').sketch().rect(p['width'],p['height']).vertices()
         .fillet(p['outer_radius']).finalize().extrude(p['depth']+LIP)
         .faces('>Z').edges().chamfer(p['rear_bevel'])
         .translate((0,p['enclosure_y'],-LIP)).val())
    raw=raw.fuse(camera_cover(top,p['depth'])).clean()
    return (cq.Workplane(obj=raw).edges(cq.NearestToPointSelector(
            (0,top+CAMERA['camera_cover_height'],-LIP)))
            .fillet(p['front_edge_radius']).val())
