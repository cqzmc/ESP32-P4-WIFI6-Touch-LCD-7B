"""Current design: swept fins, open-centre plinth and concealed receivers.

Engineering frame is unchanged. Desktop parts are designed in actual printing
coordinates for continuous layerwise growth without disposable supports.
"""
from pathlib import Path
import json,math
import cadquery as cq
import trimesh
from primitives import box,rr
from interface import SPEC,receiver,flat_adapter
from speaker import build_speaker,PARAMETERS as SPEAKER_PARAMETERS,SKIN
from stand import build_stand,to_print,PARAMETERS as STAND_PARAMETERS
from wall_mount import build_wall_mount,to_print as wall_to_print,PARAMETERS as WALL_PARAMETERS
from evidence import model_sources,stl_inputs
from screen_geometry import SCREEN,CAMERA,flex_reliefs,camera_relief,camera_cover,camera_cover_slot
from wire_route import (board_plug_recess,board_wire_channel,BOARD_PLUG_XY,CHANNEL_WIDTH,
                        PLUG_WALL_LAND,PLUG_POCKET_HEIGHT,PLUG_ALLOWANCE)

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/current'
for name in ['STL','STEP','previews','verification']:
    (OUT/name).mkdir(parents=True,exist_ok=True)
P=json.loads((ROOT/'cad/parameters.json').read_text())
P.update(revision='current',maximum_module_short_bridge=4.5)
P.update(SPEAKER_PARAMETERS)
P.update(STAND_PARAMETERS)
P.update(WALL_PARAMETERS)
P.update(SCREEN)
P.update(pod_gap=SPEC['face_z']-SPEC['case_back_z'])
P.pop('camera_slot',None);P.pop('camera_slot_centre_z',None)
P.update(CAMERA)
P.update(flex_relief='Both touch and LCD FPC notches open through the screen face; complete FPC geometry retained',
         speaker_plug_pocket=[12,PLUG_POCKET_HEIGHT,2.6],speaker_plug_xy=list(BOARD_PLUG_XY),
         speaker_plug_pocket_limit_y=49.95-PLUG_WALL_LAND,
         speaker_plug_wall_land=PLUG_WALL_LAND,speaker_plug_allowance=list(PLUG_ALLOWANCE),
         speaker_wire_channel_width=CHANNEL_WIDTH,speaker_wire_channel_depth=2.5,
         shell_rear_skin_recessed=1.2,shell_side_wall_thinned=2.0,shell_top_wall_thinned=2.235,
         shell_rib_top_z=15.8,shell_rib_width=1.25,
         physical_status='Glass fit confirmed by physical prototype; slim speaker, swept stand, camera hood, ribbed shell and wall plate await physical recheck')
P['interface']=SPEC.copy()
P['stand_hook_y']=-28.0
P['speaker_hook_head_width']=8.0


print('Screen shell: ribbed lightweight body, narrowed camera hood, gravity mounts',flush=True)
body=rr(P['width'],P['height'],5,0,22,y=.5)
body=body.cut(box(165.08,P['pocket_height'],2.9,y=.5,z=-1)).cut(
    box(P['core_width'],P['core_height'],16.5,y=P['core_y'],z=1.9))
lead=(cq.Workplane('XY',origin=(0,.5,-.01)).rect(166.28,P['front_mouth_height'])
      .workplane(offset=.31).rect(165.68,P['front_lip_pocket_height'])
      .workplane(offset=.30).rect(165.08,P['pocket_height']).loft(ruled=True).val())
body=body.cut(lead)
# Thin side and bottom walls below the confirmed glass seat (Z=4.6..18.4) using a
# support-free >=48 deg inward chamfer (Z=2.2..4.6) to cut perimeter walls & print time,
# while preserving the 2.235 mm top wall (Y>=50.85) behind the camera web and plug land.
WALL_X_IN=P['width']/2.-P['shell_side_wall_thinned']           # 83.5 mm (2.0 mm side wall)
WALL_Y_TOP_IN=P['height']/2.+P['enclosure_y']-P['shell_top_wall_thinned']  # 50.85 mm (2.235 mm top wall)
WALL_Y_BOT_IN=-P['height']/2.+P['enclosure_y']+P['shell_side_wall_thinned']  # -50.085 mm (2.0 mm bottom wall)
W_THIN=2.*WALL_X_IN;H_THIN=WALL_Y_TOP_IN-WALL_Y_BOT_IN;CY_THIN=(WALL_Y_TOP_IN+WALL_Y_BOT_IN)/2.
wall_chamfer=(cq.Workplane('XY',origin=(0,P['core_y'],2.2)).rect(P['core_width'],P['core_height'])
              .workplane(offset=2.4).center(0,CY_THIN-P['core_y']).rect(W_THIN,H_THIN)
              .loft(ruled=True).val())
wall_cavity=rr(W_THIN,H_THIN,3.,4.55,13.85,0,CY_THIN)
body=body.cut(wall_chamfer).cut(wall_cavity)
for relief in flex_reliefs().values():body=body.cut(relief)
# Recess non-functional rear floor areas from 3.6 mm down to 1.2 mm solid skin
# (Z=20.8..22.0) in three clean smooth pockets to eliminate slow gyroid infill &
# internal bridging, while retaining full 3.6 mm around all 4 gravity-hook pads,
# 4 screw bosses, mic holes, plug recess + 1.5 mm wall land, and wire channel.
POCKET_Z_END=P['depth']-P['shell_rear_skin_recessed']  # 20.8 mm
central_pocket=rr(102.,91.,4.,18.3,POCKET_Z_END-18.3,0.,.5)
plug_cy=(P['core_y']+P['core_height']/2.)-PLUG_WALL_LAND-PLUG_POCKET_HEIGHT/2.
wire_ko=rr(16.,PLUG_POCKET_HEIGHT+5.,2.,18.2,4.,BOARD_PLUG_XY[0],plug_cy)
# Preserve full 3.6 mm land & continuous top sidewall above plug recess (Y=48.45..51.5).
wire_ko=wire_ko.fuse(box(16.,4.,4.,BOARD_PLUG_XY[0],49.5,18.2))
wire_ko=wire_ko.fuse(rr(14.,11.,2.,18.2,4.,0.,14.))
_a=BOARD_PLUG_XY;_b=(0.,14.)
_dx,_dy=_b[0]-_a[0],_b[1]-_a[1];_wlen=math.hypot(_dx,_dy)
wire_ko=wire_ko.fuse(box(_wlen,CHANNEL_WIDTH+3.4,4.,z=18.2).rotate(
    (0,0,0),(0,0,1),math.degrees(math.atan2(_dy,_dx))).translate(
    ((_a[0]+_b[0])/2.,(_a[1]+_b[1])/2.,0)))
for _px,_py in [_a,_b]:
    wire_ko=wire_ko.fuse(cq.Solid.makeCylinder((CHANNEL_WIDTH+3.4)/2.,4.,cq.Vector(_px,_py,18.2)))
central_pocket=central_pocket.cut(wire_ko).clean()
side_pocket_l=rr(25.,28.,3.,18.3,POCKET_Z_END-18.3,-67.5,-4.)
side_pocket_r=rr(25.,28.,3.,18.3,POCKET_Z_END-18.3, 67.5,-4.)
body=body.cut(central_pocket).cut(side_pocket_l).cut(side_pocket_r)
# Internal 6.2 mm deep T-section stiffening ribs (Z=15.8..21.0, width 1.25 mm)
# anchored into all four outer walls, tying the 4 screw bosses, hook pads,
# bottom TF/FPC rim and top camera web together while staying >=0.5 mm clear of PCB.
RIB_Z=P['shell_rib_top_z'];RIB_W=P['shell_rib_width'];RIB_H=(POCKET_Z_END+.2)-RIB_Z
ribs=[
    box(W_THIN+.4,RIB_W,RIB_H,0.,8.5,RIB_Z),        # full-width upper beam (clears USB-A & wire port)
    box(W_THIN+.4,RIB_W,RIB_H,0.,-18.,RIB_Z),       # full-width lower beam (ties lower hook pads)
    box(RIB_W,59.,RIB_H,0.,-20.5,RIB_Z),            # central lower vertical spine (stiffens TF/LCD FPC rim)
    box(RIB_W,31.5,RIB_H,0.,35.25,RIB_Z),           # central upper vertical spine (backs camera notch)
    box(RIB_W,H_THIN+.4,RIB_H,36.,CY_THIN,RIB_Z),   # +X full-height vertical rib
    box(RIB_W,77.,RIB_H,-36.,-11.5,RIB_Z),          # -X vertical rib stopping before diagonal wire channel
]
for sx in [-1,1]:
    # Corner boss gussets tying all 4 M2.5 screw bosses directly into the ±X side walls
    ribs.append(box(8.5,RIB_W,RIB_H,sx*80.,-43.5,RIB_Z))
    ribs.append(box(8.5,RIB_W,RIB_H,sx*80.,45.5,RIB_Z))
rib_union=ribs[0]
for r in ribs[1:]:rib_union=rib_union.fuse(r)
body=body.fuse(rib_union)
for x,y in [(-78,-43.5),(-78,45.50005),(78.00009,-43.5),(78.00009,45.50005)]:
    body=body.fuse(cq.Solid.makeCylinder(4,3.7,cq.Vector(x,y,14.8)))
    body=body.cut(cq.Solid.makeCylinder(1.4,8,cq.Vector(x,y,14.7)))
    body=body.cut(cq.Solid.makeCylinder(2.6,2.2,cq.Vector(x,y,20)))
for x,y,z,w,h in [(84,-33.915,9.97,12.4,6.4),(84,-18.65005,9.97,12.4,6.4),
                  (84,.1,10.8,16.8,10.6),(84,34.4178,9.45,14.2,7.4),(-84,33.80051,10.45,17.2,7.4)]:
    opening=(cq.Workplane('YZ',origin=(x-6,y,z)).sketch().rect(w,h).vertices()
             .fillet(1).finalize().extrude(12).val());body=body.cut(opening)
for x,y,z,w,h,r in [(2.13,-44,10.1,19,6.2,.8)]:
    opening=(cq.Workplane('XZ',origin=(x,y,z)).sketch().rect(w,h).vertices().fillet(r)
             .finalize().extrude(14).val());body=body.cut(opening)
body=body.cut(camera_relief())
# Raised arched hood over the camera slot. It is added after the relief cut so the
# relief cannot shave the closed ridge; only the front wall gets its own slot.
# The hood covers the front of the top edge only, so the flat area over the
# camera is gone and the rim behind it stays flush with the shell.
TOP_Y=P['height']/2+P['enclosure_y']
body=body.fuse(camera_cover(TOP_Y,P['depth'])).clean()
if CAMERA['camera_cover_front']=='closed':
    body=body.cut(camera_cover_slot(TOP_Y)).clean()
for x in [-68,68]:body=body.cut(cq.Solid.makeCylinder(1.6,4.3,cq.Vector(x,-44.9,17.9)))
# 4 clean wider ventilation slots (22 x 2.4 mm) clear of X=0 and X=±36 ribs:
# larger total open area than the old 18 small holes with far fewer wall loops.
for x in [-18,18]:
    for y in [-29,-37]:body=body.cut(rr(22,2.4,1.1,18.2,4,x,y))
body=body.cut(rr(10,7,1.3,18.2,4,0,14))
body=body.cut(board_plug_recess(P['core_y']+P['core_height']/2)).cut(board_wire_channel())
for y,direction in [(20,-1),(-28,1)]:
    for x in SPEC['columns']:body=body.cut(receiver(x,y,direction))
body=body.clean()

print('Speaker: slim racetrack grille, short shoulders and four end clips',flush=True)
pod,clips=build_speaker()

print('Stand: swept fins, open-centre plinth and tapered hooks',flush=True)
stand,features=build_stand()
for name,shape in features.items():shape.exportBrep(str(OUT/'verification'/f'feature_stand_{name}.brep'))

print('Wall mount: one-piece flush backplate, M4 holes, bottom & USB-side cable guides',flush=True)
wall_mount,wm_features=build_wall_mount()
for name,shape in wm_features.items():shape.exportBrep(str(OUT/'verification'/f'feature_wall_mount_{name}.brep'))

parts={'shell':body,'speaker':pod,'stand':stand,'wall_mount':wall_mount}
report={'revision':'current','parameters':P,'parts':{},
        'quantity':{'shell':1,'speaker':1,'stand':1,'wall_mount':1},
        'notes':['No locking keys, pin holes, access windows or separate lids.',
                 'Speaker slides down. Screen moves down onto the reversed desk stand or flush wall-mount backplate.',
                 'Four one-piece printable parts: shell, speaker pod, desk stand, and flush wall-mount backplate (desk stand and wall mount share the lower gravity row).',
                 'Complete lower mounting apertures are covered by integral pads on both stand and wall mount.',
                 'Physical prototype confirms glass fit; the narrowed camera hood, ribbed lightened shell, flush wall-mount backplate and other corrected features require a physical recheck.']}
for name,shape in parts.items():
    print('Export',name,flush=True)
    assert shape.isValid() and len(shape.Solids())==1,(name,len(shape.Solids()))
    shape.exportBrep(str(OUT/'verification'/f'{name}.brep'))
    cq.exporters.export(shape,str(OUT/'STEP'/f'{name}.step'))
    if name in ['shell','speaker']:
        printable=shape.rotate((0,0,0),(1,0,0),180).translate((0,0,22 if name=='shell' else SKIN))
    elif name=='wall_mount':
        printable=wall_to_print(shape)
    else:printable=to_print(shape)
    b=printable.BoundingBox();printable=printable.translate((0,-(b.ymin+b.ymax)/2,-b.zmin))
    path=OUT/'STL'/f'{name}.stl'
    cq.exporters.export(printable,str(path),tolerance=.035,angularTolerance=.10)
    mesh=trimesh.load_mesh(path)
    assert mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1,name
    report['parts'][name]={'valid_CAD':True,'watertight':True,'solids':1,
        'bbox_mm':[round(float(v),3) for v in mesh.extents],
        'volume_cm3':round(shape.Volume()/1000,3),'z_min':round(float(mesh.bounds[0,2]),6)}
    print(report['parts'][name],flush=True)
cq.Compound.makeCompound(clips).exportBrep(str(OUT/'verification/speaker_clips.brep'))
assembly=cq.Assembly(name='ESP32_P4_enclosure')
for name,col in [('shell',(.48,.54,.56)),('speaker',(.26,.32,.35)),('stand',(.26,.32,.35))]:
    assembly.add(parts[name],name=name,color=cq.Color(*col))
assembly.export(str(OUT/'STEP/assembly.step'))
# Standard flat-print test adapter; follows the speaker printing direction.
adapter=flat_adapter()
adapter.exportBrep(str(OUT/'verification/adapter_tile.brep'))
cq.exporters.export(adapter,str(OUT/'STEP/expansion_adapter.step'))
(ROOT/'cad/parameters.json').write_text(json.dumps(P,indent=2),encoding='utf-8',newline='\n')
report.update(model_source_sha256=model_sources(),stl_sha256=stl_inputs())
(OUT/'verification/print_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8',newline='\n')
print('CURRENT_DESIGN_BUILT',flush=True)
