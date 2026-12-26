"""Slim speaker pod with a segmented racetrack grille. Assembly units are mm."""
import math
import cadquery as cq
from primitives import box, rr
from interface import SPEC, hanger

FACE=SPEC['face_z']
CY=14.
SKIN=49.8                 # Outside grille surface, on the build plate
FLOOR=48.4                # Inside grille surface
SEAT=47.                  # Four frame seats, unchanged
WIDTH=110.4
HEIGHT=49.6
RADIUS=7.5
EAR=69.4
CLIP_WIDTH=6.2
SLOT=2.4
PARAMETERS=dict(speaker_front_z=SEAT,pod_front_width=EAR*2,pod_rear_width=WIDTH,
                pod_height=HEIGHT,pod_radius=RADIUS,pod_y=CY,
                pod_inner=[101.,46.,round(FLOOR-FACE,3)],
                pod_depth=round(SKIN-FACE,3),pod_back_z=SKIN,
                pod_grille_thickness=round(SKIN-FLOOR,2),
                pod_grille_gap=round(FLOOR-SEAT,2),pod_slot_width=SLOT,
                pod_slot_count=27,pod_long_wall=1.8,
                clip_width=CLIP_WIDTH,clip_thickness=1.2,clip_length=21.,
                clip_count=4,pod_style='segmented_racetrack')


def grille():
    """Short straight spans tied to two spines and rounded split returns."""
    z=FLOOR-.25
    cut_depth=SKIN-z+.25
    # Capsule ends are semicircular. Leave continuous webs between each
    # straight and its returns, and across the horizontal centre of each arc.
    def slit(x1,x2,y):
        return (cq.Workplane('XY',origin=((x1+x2)/2,y,z))
                .slot2D(x2-x1+SLOT,SLOT).extrude(cut_depth).val())

    cutters=[slit(-11.6,11.6,CY),slit(16.6,28,CY),slit(-28,-16.6,CY)]
    for radius in (4.3,8.6,12.9,17.2):
        cutters.extend([slit(-11.6,11.6,CY+dy) for dy in (-radius,radius)])
        theta=math.asin(2.5/radius)
        a,b=radius-SLOT/2,radius+SLOT/2
        def arc(r,angle):
            return 28+r*math.cos(angle),CY+r*math.sin(angle)
        mid=(theta+math.pi/2)/2
        end=arc(radius,theta)
        cap=(end[0]+SLOT/2*math.sin(theta),end[1]-SLOT/2*math.cos(theta))
        path=(cq.Workplane('XY',origin=(0,0,z)).moveTo(16.6,CY+a)
              .lineTo(28,CY+a).threePointArc(arc(a,mid),arc(a,theta))
              .threePointArc(cap,arc(b,theta)).threePointArc(arc(b,mid),(28,CY+b))
              .lineTo(16.6,CY+b).threePointArc((16.6-SLOT/2,CY+radius),(16.6,CY+a))
              .close().extrude(cut_depth).val())
        for upper in (path,path.mirror('YZ')):
            cutters.extend([upper,upper.mirror('XZ',(0,CY,0))])
    return cq.Compound.makeCompound(cutters)


def shoulder():
    """Short local mounting pad, grown from the end wall in print order."""
    pad=rr(21.4,26.6,6.,FACE,25.,EAR-10.7,22.4)
    # The changing slope keeps the first visible part of the end wall straight.
    # Tangencies at each end avoid a hard break on the outer face.
    sweep=(cq.Workplane('XZ',origin=(0,50,0)).moveTo(49,FACE)
           .lineTo(EAR,FACE).lineTo(EAR,25)
           .bezier([(EAR,31),(53.,39.2),(53.,47.)],includeCurrent=True)
           .lineTo(49,47.).close().extrude(70).val())
    return pad.intersect(sweep)


def build_speaker():
    # A chamfer on the bed side grows by one layer width per layer height.
    pod=(cq.Workplane(obj=rr(WIDTH,HEIGHT,RADIUS,FACE,SKIN-FACE,y=CY))
         .faces('>Z').edges().chamfer(1.4).val())
    ear=shoulder()
    pod=pod.fuse(ear,ear.mirror('YZ'))
    start=FACE-.2
    pod=pod.cut(rr(101,46,1,start,FLOOR-start,y=CY))
    # Keep the entire wire bend at the left end, including its rounded tip.
    pod=pod.cut(box(5.5,9,48.6-start,x=-50.75,y=CY,z=start))
    pod=pod.cut(grille())
    for x in (-45.6,45.6):
        for y in (CY-18.1,CY+18.1):
            pod=pod.fuse(cq.Solid.makeCylinder(3,FLOOR-SEAT+.2,cq.Vector(x,y,SEAT)))

    # Moving the clips onto the ends leaves both long walls uninterrupted.
    # Each flexure has a 1.7 mm deep free space and its own lead-in ramp.
    clips=[]
    for y in (CY-10.8,CY+10.8):
        relief=box(4.4,CLIP_WIDTH+1.6,44-start,51.2,y,start)
        tab=(cq.Workplane('XZ',origin=(0,y+CLIP_WIDTH/2,0))
             .polyline([(51.7,23),(51.7,44.3),(50.5,44.3),(50.5,26.4),
                        (49.2,24.8),(49.2,24.5),(50.5,23)])
             .close().extrude(CLIP_WIDTH).val())
        pod=pod.cut(relief,relief.mirror('YZ'))
        clips.extend([tab,tab.mirror('YZ')])
    pod=pod.fuse(*clips)
    for x in SPEC['columns']:
        pod=pod.fuse(hanger(x,20))
    return pod.clean(),clips
