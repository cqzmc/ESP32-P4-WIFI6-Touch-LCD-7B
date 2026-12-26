"""STEP glass profiles and local FPC clearances, in assembly coordinates."""
import math
import cadquery as cq
from primitives import box

# Front lip and rear glass are different outlines in the manufacturer's solid.
GLASS_FRONT=(164.28,99.17,.25)
GLASS_REAR=(163.88,98.77,1.65)
SCREEN=dict(width=171.,height=105.17,pocket_width=165.08,pocket_height=99.17,
            pocket_y=.5,enclosure_y=.5,glass_clearance_y_each=.2,
            glass_front_outline=list(GLASS_FRONT),glass_rear_outline=list(GLASS_REAR),
            front_mouth_height=99.77,front_lip_pocket_height=99.57,
            screen_reference_basis='STEP glass profiles; local FPC loops retained')
CAMERA=dict(camera_notch_width=10.,camera_notch_depth=10.,camera_notch_radius=.8,
            camera_cover_height=8.,camera_cover_width=14.,camera_cover_depth=12.,
            camera_cover_wall=2.,camera_cover_top_round=3.,camera_cover_front='open',
            camera_reference='Centred 10 mm slot at the screen edge, 10 mm deep, with a narrowed arched hood over the top edge: 14 mm wide, 8 mm high, 2 mm uniform walls (10 x 6 mm inner cavity flush with the 10 mm slot, matching 3 mm outer / 1 mm inner top rounds), and an open front sized to the real prototype camera head (~8.5 x 8.5 mm). The arch spans the front 12 mm of the top edge; behind it the roof slopes smoothly back to the rim to Z=22 mm (~51 deg from horizontal) so the part stays support-free.')


def glass_envelope(tolerance=.1):
    return box(GLASS_FRONT[0]+tolerance,GLASS_FRONT[1]+tolerance,.25,y=.5).fuse(
        box(GLASS_REAR[0]+tolerance,GLASS_REAR[1]+tolerance,1.65,y=.5,z=.25))


def flex_reliefs():
    # Both FPCs must enter from the open screen face. A roof can clear the
    # installed vendor pose yet trap the real ribbon during screen insertion.
    # Extend beyond the glass seat edge so no front lip remains across either entry.
    profiles={
        'touch_fpc':(-74.5,21.,[(-46.9,-.01),(-50.7,-.01),
                               (-50.7,10.8),(-46.9,10.8)]),
        'lcd_fpc':(-14.8,30.6,[(-46.8,-.01),(-50.7,-.01),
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
    rear=(cq.Workplane('XZ',origin=(0,60,depth-2)).sketch().rect(width,4)
          .vertices().fillet(radius).finalize().extrude(20).val())
    entry=box(width,20,depth-radius+.01,0,50,-.01)
    return rear.fuse(entry).clean()


def camera_cover(top_y,depth):
    """Raised arched hood over the camera slot at the top edge.

    The two sides rise from the top rim and close into a rounded ridge that
    peaks over the camera, so the top edge reads as an arch instead of a
    block. The arch spans the front camera_cover_depth of the top edge only;
    behind it the roof slopes back down to the rim, so the flat area over the
    camera is gone.

    That rear slope is not cosmetic. The shell prints on its rear face, so the
    hood overhangs the rim; if the hood simply stopped, the whole overhang
    would appear in one printed layer as a floating island. The slope makes
    every layer grow out of the layer below it, which keeps the part
    support-free.

    Outer face stands camera_cover_height above the top edge and spans
    camera_cover_width across the long axis, with camera_cover_wall walls and a
    closed ridge. The cavity opens downward into the shell interior, so the
    camera rises through the 10 mm neck and sits inside the hood.

    camera_cover_front='open' also walls the screen side and leaves only the
    10 mm slot for the camera to come in through.
    """
    h=CAMERA['camera_cover_height'];w=CAMERA['camera_cover_width']
    t=CAMERA['camera_cover_wall']
    d=min(CAMERA['camera_cover_depth'],depth)
    r=min(CAMERA['camera_cover_top_round'],w/2.,h)
    r_in=max(0.,r-t)
    closed=CAMERA['camera_cover_front']=='closed'
    front_z=t if closed else 0.0
    # Elevation profile: vertical flanks that close into a rounded ridge.
    # Rounding the inner cavity corners by (r - t) keeps uniform wall thickness
    # around the arch instead of pinching the 45-degree diagonal corner.
    def arch_solid(width,height,rad,z0,z1):
        rad=min(rad,width/2.-.01,height-.01)
        if rad<=.05:
            return box(width,height,z1-z0,0,top_y+height/2,z0)
        cx=width/2.-rad;cy=top_y+height-rad;k=rad*math.sqrt(.5)
        return (cq.Workplane('XY',origin=(0,0,z0))
                .moveTo(-width/2.,top_y).lineTo(width/2.,top_y)
                .lineTo(width/2.,cy)
                .threePointArc((cx+k,cy+k),(cx,top_y+height))
                .lineTo(-cx,top_y+height)
                .threePointArc((-cx-k,cy+k),(-width/2.,cy))
                .close().extrude(z1-z0).val())
    # Roof envelope: full height over the front of the top edge, then a smooth
    # self-supporting rear flank back to the rim at Z=depth.
    def envelope(y_top,z_end,width):
        profile=[(top_y,front_z),(y_top,front_z),(y_top,d),(top_y,z_end)]
        return (cq.Workplane('YZ',origin=(-width/2.,0,0))
                .polyline(profile).close().extrude(width).val())
    outer=arch_solid(w,h,r,0.,depth).intersect(envelope(top_y+h,depth,w)).clean()
    # The cavity reaches the screen face unless the front wall is kept.
    cavity=arch_solid(w-2*t,h-t,r_in,front_z,depth).intersect(
        envelope(top_y+h-t,depth-t,w)).clean()
    return outer.cut(cavity).clean()


def camera_cover_slot(top_y):
    """10 mm slot through the hood front wall, aligned with the shell neck.

    It stops at the underside of the roof so the closed top stays sealed.
    """
    width=CAMERA['camera_notch_width'];h=CAMERA['camera_cover_height']
    t=CAMERA['camera_cover_wall']
    return box(width,h-t,t,0,top_y+(h-t)/2,0)
