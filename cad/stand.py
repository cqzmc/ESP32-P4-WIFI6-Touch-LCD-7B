"""One-piece swept fins on a continuous, open-centre desk plinth (mm)."""
import math
import cadquery as cq
from primitives import rr
from interface import SPEC, BEARING_Z, HEAD_TIP_Z

A=math.radians(20);C=math.cos(A);S=math.sin(A);GROUND=82*C
PARAMETERS=dict(foot_width=146.,foot_depth=104.,foot_thickness=3.8,
                foot_rear_offset=18.,foot_opening=[104.,84.],stand_angle=20.,stand_hook_y=-28.,
                cover_max_width=16.4,cover_top_height=52.3,
                stand_stem_width=4.5,stand_hook_head_width=8.6,
                stand_wedge_width_at_entry=4.77,stand_wedge_slope=.15,
                grip_recess_depth=.20,
                stand_style='one_piece_swept_fins_ring',assembly_pieces=1)

def to_print(shape):return shape.rotate((0,0,0),(1,0,0),110).translate((0,0,GROUND))
def to_engineering(shape):return shape.translate((0,0,-GROUND)).rotate((0,0,0),(1,0,0),-110)
def dh(y,z):return (S*y+C*z,C*y-S*z+GROUND)
def at_z(h,z):return z/C+(h-GROUND)*math.tan(A)
def xh_prism(points):
    return cq.Workplane('XZ',origin=(0,200,0)).polyline(points).close().extrude(400).val()
def profile_prism(points):
    return (cq.Workplane('YZ',origin=(-200,0,0)).polyline([(-d,h) for d,h in points])
            .close().extrude(400).val())


def swept_fin():
    """Right hand fin. D is positive rearwards, H is height above the desk."""
    h=PARAMETERS['cover_top_height']
    face=SPEC['face_z']
    # The flared root runs along the rail. The two curves meet the straight
    # bearing face and the rounded crown tangentially. No horizontal roof.
    front=at_z(18,face)
    wing=(cq.Workplane('YZ',origin=(62.5-PARAMETERS['cover_max_width']/2,0,0))
          .moveTo(17,3)
          .bezier([(5,4),(-front+8*math.tan(A),10),(-front,18)],includeCurrent=True)
          .lineTo(-at_z(h,face),h).lineTo(-20,h)
          .threePointArc((-20-3/math.sqrt(2),h-3+3/math.sqrt(2)),(-23,h-3))
          .bezier([(-23,33),(-13,10),(-49,3)],includeCurrent=True)
          .close().extrude(PARAMETERS['cover_max_width']))
    # Round the visible outside edges before cutting the microphone scallop.
    wing=wing.faces('|X').edges().fillet(1.6).val()
    # Leave the full +/-68 microphone rays open even deep behind the shell.
    trim=(cq.Workplane('XZ',origin=(0,100,0)).moveTo(70.7,0)
          .bezier([(70.7,10),(65,11),(65,23)],includeCurrent=True)
          .bezier([(65,29.8),(70.7,30.85),(70.7,37)],includeCurrent=True)
          .lineTo(100,37).lineTo(100,0).close().extrude(200).val())
    return wing.cut(trim)


def friction_recesses(x):
    """Optional adhesive grip strips sit outside the neck on the two lands.

    The rigid face still seats without strips. Recesses end ahead of the
    Z=22.3 cover check and have a sloping upper lip in the print direction.
    """
    back=SPEC['face_z']+PARAMETERS['grip_recess_depth']
    return [(cq.Workplane('YZ',origin=(x+offset-1.4,0,0))
             .polyline([(-30.8,21.8),(-30.8,back),(-24.6,back),(-24.1,21.8)])
             .close().extrude(2.8).val()) for offset in (-4.65,4.65)]


def stand_hook(x):
    """Flat bearing lands decouple axial grip from errors in printed slot width.

    Only the last part of the stroke brings the flared heel to the slot mouth.
    In print coordinates the cap cannot fan out until its rear face is supported.
    """
    half=PARAMETERS['stand_stem_width']/2
    cap=PARAMETERS['stand_hook_head_width']/2
    y=PARAMETERS['stand_hook_y']
    lo,hi=y-4,y+4
    mouth=y-SPEC['travel']+SPEC['entry'][1]/2
    slope=PARAMETERS['stand_wedge_slope']
    edge=PARAMETERS['stand_wedge_width_at_entry']/2
    heel=edge+(mouth-lo)*slope
    start=mouth+(edge-half)/slope
    side=[(heel,lo),(half,start),(half,hi-1.25),(2.0,hi)]
    stem=(cq.Workplane('XY',origin=(x,0,BEARING_Z-.2))
          .polyline(side+[(-u,v) for u,v in reversed(side)]).close()
          .extrude(SPEC['stem_end_z']-BEARING_Z+.2).val())
    head=(cq.Workplane('XY',origin=(x,y,HEAD_TIP_Z)).rect(2*cap,8)
          .extrude(BEARING_Z-HEAD_TIP_Z).edges('|Z').fillet(.55).val())
    d0,h0=dh(lo,SPEC['stem_end_z'])
    ramp=.78
    front=profile_prism([(d0,h0),(d0+30,h0),(d0+30,h0+24),(d0-ramp*24,h0+24)])
    grow=h0+(d0-at_z(h0,BEARING_Z))/(ramp+math.tan(A))
    lateral=xh_prism([(x-half,grow),(x+half,grow),(x+half+14,grow+20),
                      (x-half-14,grow+20)])
    foot=to_print(stem).intersect(front)
    flange=to_print(head).intersect(front).intersect(lateral)
    return to_engineering(foot.fuse(flange).clean())


def build_stand():
    p=PARAMETERS
    # Move the footprint 6 mm rearward to add leverage against a screen press.
    ring=rr(p['foot_width'],p['foot_depth'],21,0,p['foot_thickness'],y=-p['foot_rear_offset'])
    opening=rr(*p['foot_opening'],25,-1,p['foot_thickness']+2,y=-p['foot_rear_offset'])
    foot=(cq.Workplane(obj=ring.cut(opening)).faces('>Z').edges().fillet(1.45).val())
    right=swept_fin()
    stand=to_engineering(foot.fuse(right,right.mirror('YZ')))
    features={}
    for x in SPEC['columns']:
        male=stand_hook(x)
        stand=stand.cut(*friction_recesses(x)).fuse(male)
        features['hook_left' if x<0 else 'hook_right']=male
    return stand.clean(),features
