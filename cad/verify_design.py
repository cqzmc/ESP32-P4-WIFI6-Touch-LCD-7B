"""Discrete mechanical assembly checks for the gravity mounts, not strength proof."""
from pathlib import Path
import json, math
import cadquery as cq
from fit_reference import assembled_screen_component,reference_notes
from primitives import box,rr
from interface import SPEC,receiver,flat_adapter as tile
from wire_route import (wire_envelope,board_wire_envelope,board_plug_envelope,
                        BOARD_PLUG_XY,PLUG_WALL_LAND)
from screen_geometry import glass_envelope,CAMERA,camera_cover
from wall_mount import WALL_HOLES,FACE_Z as WM_FACE_Z,BACK_Z as WM_BACK_Z
from evidence import hashes,model_sources,stl_inputs

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/current/verification'
ENCLOSURE_DEPTH=json.loads((ROOT/'cad/parameters.json').read_text())['depth']
read=lambda n:cq.Shape.importBrep(str(OUT/f'{n}.brep'))
body=read('shell');pod=read('speaker');stand=read('stand');wall_mount=read('wall_mount')
checks={}
def check(name,a,b):
    ab=a.BoundingBox();bb=b.BoundingBox()
    disjoint=any([ab.xmax<bb.xmin,bb.xmax<ab.xmin,ab.ymax<bb.ymin,
                  bb.ymax<ab.ymin,ab.zmax<bb.zmin,bb.zmax<ab.zmin])
    if disjoint:
        v=0.0
    elif b is board:
        # Exact intersection with the assembly AABB first often proves that
        # a rear module is wholly outside the electronics, without 1339 booleans.
        clipped=a.intersect(box(bb.xlen,bb.ylen,bb.zlen,(bb.xmin+bb.xmax)/2,
                                (bb.ymin+bb.ymax)/2,bb.zmin))
        v=clipped.intersect(b).Volume() if clipped.Solids() else 0.0
    else:
        v=a.intersect(b).Volume()
    checks[name]={'intersection_mm3':round(v,7),'pass':v<.001}
    print(name,checks[name],flush=True)

# A 1 mm expanded aperture projection must be covered by solid stand and wall_mount material.
for x in [-62.5,62.5]:
    expanded=rr(12,11,1.8,22.3,1,x,-36).fuse(box(6.8,18.7,1,x,-32.15,22.3))
    v=expanded.cut(stand).Volume()
    checks[f'lower_aperture_{x}_covered_with_1mm_margin']={'uncovered_mm3':round(v,7),'pass':v<.001}
    print('Mount cover',x,checks[f'lower_aperture_{x}_covered_with_1mm_margin'],flush=True)
    vw=expanded.cut(wall_mount).Volume()
    checks[f'wall_mount_lower_aperture_{x}_covered_with_1mm_margin']={'uncovered_mm3':round(vw,7),'pass':vw<.001}
    print('Wall mount cover',x,checks[f'wall_mount_lower_aperture_{x}_covered_with_1mm_margin'],flush=True)

print('Load assembled screen reference',flush=True)
expected=json.loads((ROOT/'cad/vendor_reference.json').read_text())
source=json.loads((ROOT/'design/reference/source.json').read_text())
assert source['sha256']==expected['sha256'] and source['components']==expected['components'], 'Rebuild vendor cache'
rows=json.loads((ROOT/'design/reference/components.json').read_text())
components=[assembled_screen_component(row['id']) for row in rows]
board=cq.Compound.makeCompound(components)
# AABB culling excludes only components entirely inside the guaranteed empty
# core, below the four bosses (which start at Z14.8). Every other part is kept.
candidates=[]
for component in components:
    b=component.BoundingBox()
    inside=(b.xmin>-82.44 and b.xmax<82.44 and b.ymin>-47.95 and b.ymax<49.95
            and b.zmin>1.9 and b.zmax<14.79)
    if not inside:candidates.append(component)
print('Exact screen/case candidates',len(candidates),'of',len(components),flush=True)
check('installed_screen_vs_case',cq.Compound.makeCompound(candidates),body)
check('complete_touch_fpc_and_glass_vs_case',components[1337],body)
check('complete_lcd_fpc_and_metal_vs_case',components[1338],body)
# Independent ribbon-entry allowances cross the glass-seat edge all the way
# from the open front into the recess. The previous LCD roof blocked this path
# even though the installed vendor FPC posed no interference.
for name,x,width in [('touch',-64.,19.),('lcd',.5,29.)]:
    check(f'{name}_fpc_front_entry_open',box(width,1.6,10,x,-49.7,-.1),body)
check('speaker_vs_screen',pod,board)
check('pedestal_vs_screen',stand,board)
check('pedestal_vs_speaker',stand,pod)
check('wall_mount_vs_screen',wall_mount,board)
for name,module,direction in [('speaker',pod,-1),('pedestal',stand,1),('wall_mount',wall_mount,1)]:
    other=stand if name=='speaker' else (pod if name=='pedestal' else None)
    for dz in [6,3,1,0]:
        moved=module.translate((0,-direction*8,dz))
        check(f'{name}_entry_normal_{dz}',moved,body)
        if other is not None:
            check(f'{name}_entry_normal_{dz}_vs_other_module',moved,other)
    for dy in [8,6,4,2,0]:
        moved=module.translate((0,-direction*dy,0))
        check(f'{name}_lower_{dy}',moved,body)
        if other is not None:
            check(f'{name}_lower_{dy}_vs_other_module',moved,other)
    # Gravity must push each joint into a positive stop, without a locking pin.
    ang=0. if name=='wall_mount' else math.radians(20)
    gravity=(0,direction*.3*math.cos(ang),-direction*.3*math.sin(ang))
    v=module.translate(gravity).intersect(body).Volume()
    checks[f'{name}_gravity_seat_blocks_0p3mm']={'blocking_mm3':round(v,7),'pass':v>.01}
    print(f'{name}_gravity_seat_blocks_0p3mm',checks[f'{name}_gravity_seat_blocks_0p3mm'],flush=True)
    v=module.translate((0,0,1)).intersect(body).Volume()
    checks[f'{name}_wide_heads_prevent_normal_pullout']={'blocking_mm3':round(v,7),'pass':v>.01}
    print(f'{name}_wide_heads_prevent_normal_pullout',checks[f'{name}_wide_heads_prevent_normal_pullout'],flush=True)
    # Measure both directions using the real local joint, not just a far-away
    # pull-out obstruction. The previous check alone allowed visibly loose fits.
    row=20 if name=='speaker' else -28
    joint_travel=[]
    for x in SPEC['columns']:
        crop=box(24,40,13,x,row,14)
        local_case=body.intersect(crop);local_module=module.intersect(crop)
        def free_travel(sign,lateral=False):
            lo,hi=0.,.35 if lateral else 1.
            for _ in range(13 if lateral else 12):
                mid=(lo+hi)/2
                offset=(sign*mid,0,0) if lateral else (0,0,sign*mid)
                v=local_module.translate(offset).intersect(local_case).Volume()
                if v>1e-6:hi=mid
                else:lo=mid
            return lo
        outward=free_travel(1);inward=free_travel(-1)
        joint_travel.append((outward,inward))
        checks[f'{name}_joint_{x}_axial_play']={
            'outward_mm':round(outward,4),'inward_mm':round(inward,4),
            'total_mm':round(outward+inward,4),'target_mm':SPEC['axial_play_target'],
            'intersection_threshold_mm3':1e-6,
            'pass':min(outward,inward)>.005 and
                   abs(outward+inward-SPEC['axial_play_target'])<.006}
        joint=checks[f'{name}_joint_{x}_axial_play']
        if name=='speaker':
            # The compact shoulders must hide the whole entry, not just the stem.
            cover=rr(12,11,1.8,22.3,1,x,28).fuse(box(6.8,18.7,1,x,24.15,22.3))
            missed=cover.cut(module).Volume()
            joint['uncovered_with_1mm_margin_mm3']=round(missed,7)
            joint['pass'] &= missed<.001
        if name=='pedestal':
            # Use the complete slot and shoulder. Stem width alone overstates
            # side play. Check centring at the end and clearance on the way in.
            sides=[free_travel(sign,True) for sign in (-1,1)]
            approach=max(local_module.translate((dx,-dy,0)).intersect(local_case).Volume()
                         for dx in (-.09,.09) for dy in (6.,3.,1.))
            heel=local_module.translate((0,.18,0)).intersect(local_case).Volume()
            # Sensitivity study only. The actual shell is never recut.
            wider=local_case.cut(box(5.,16.7,4.,x,-32.15,18.2))
            free=max(local_module.translate((0,0,dz)).intersect(wider).Volume()
                     for dz in (-.029,.029))
            blocked=min(local_module.translate((0,0,dz)).intersect(wider).Volume()
                        for dz in (-.031,.031))
            joint.update(lateral_minus_plus_mm=[round(v,5) for v in sides],
                         lateral_total_mm=round(sum(sides),5),
                         approach_max_intersection_mm3=round(approach,7),
                         heel_contact_at_0p18_mm3=round(heel,7),
                         simulated_5mm_neck_free_at_0p029_mm3=round(free,7),
                         simulated_5mm_neck_block_at_0p031_mm3=round(blocked,7))
            joint['pass'] &= min(sides)>.005 and sum(sides)<.04 and approach<1e-6 and heel>1e-5
            joint['pass'] &= free<1e-6 and blocked>1e-6
        print('Joint play',name,x,joint,flush=True)
    # A small normal gap can still permit visible rocking on a tall stand.
    # Sample both tilt directions on the real whole module at five normal
    # positions within the common free range of its two joints.
    out_limit=min(p[0] for p in joint_travel);in_limit=min(p[1] for p in joint_travel)
    offsets=[-in_limit+.001+i*(out_limit+in_limit-.002)/4 for i in range(5)]
    angles={}
    for sign in [-1,1]:
        values=[]
        for dz in offsets:
            lo,hi=0.,1.
            for _ in range(9):
                mid=(lo+hi)/2
                moved=module.rotate((0,row,22),(1,row,22),sign*mid).translate((0,0,dz))
                if moved.intersect(body).Volume()>1e-6:hi=mid
                else:lo=mid
            values.append(round(lo,4))
        angles[str(sign)]=values
    largest=max(v for values in angles.values() for v in values)
    checks[f'{name}_fore_aft_rocking']={
        'normal_offsets_mm':[round(v,4) for v in offsets],
        'free_angles_deg':angles,'max_sampled_deg':largest,'limit_deg':.30,
        'limitation':'Five normal positions and two rigid tilt directions, not a continuous sweep or deformation analysis.',
        'pass':largest<=.30}
    print('Fore-aft rocking',name,checks[f'{name}_fore_aft_rocking'],flush=True)

for x in [-68,68]:
    airway=cq.Solid.makeCylinder(1.6,105,cq.Vector(x,-44.9,9.9))
    for name,shape in [('case',body),('pedestal',stand),('wall_mount',wall_mount)]:
        # The case's own rear hole is already cut; test the whole acoustic ray.
        check(f'mic_{x}_clear_{name}',airway,shape)
# Flush wall-mount cable channels & M4 mounting holes:
# 1. Bottom pass-through opening (20 x 7.0 mm clear prism passes a standard USB-C plug).
bottom_cable=box(20.,30.,7.0,0.,-34.,WM_FACE_Z+.2)
check('wall_mount_bottom_cable_exit_open',bottom_cable,wall_mount)
check('wall_mount_bottom_cable_exit_vs_case',bottom_cable,body)
# 2. +X (front-left USB side) cable transition from H1/H2 ports to central bay & bottom exit.
usb_side_shelf=box(5.5,48.,7.0,73.,-17.,WM_FACE_Z+.2)
usb_side_in=box(72.,28.,7.0,40.,-4.5,WM_FACE_Z+.2)
usb_route=usb_side_shelf.fuse(usb_side_in).fuse(bottom_cable)
check('wall_mount_usb_side_cable_route_open',usb_route,wall_mount)
check('wall_mount_usb_side_cable_route_vs_case',usb_route,body)
# 3. Four M4 wall screw shafts (entering the wall) and recessed heads stay clear of wall_mount and shell.
screw_probes=cq.Compound.makeCompound([
    cq.Solid.makeCylinder(2.15,WM_BACK_Z-WM_FACE_Z+4.9,cq.Vector(x,y,WM_FACE_Z+.1)).fuse(
        cq.Solid.makeCylinder(4.3,3.2,cq.Vector(x,y,WM_FACE_Z+.1)))
    for x,y in WALL_HOLES])
check('wall_mount_m4_screws_clear_plate',screw_probes,wall_mount)
check('wall_mount_m4_screws_clear_case',screw_probes,body)
for label,dims in [('min',(99,44,20.5)),('nominal',(99.5,44.5,20.8)),('max',(100,45,21.1))]:
    w,h,d=dims;speaker=box(w,h,d,0,14,47.0-d)
    check(f'speaker_envelope_{label}',speaker,pod)
tabs=read('speaker_clips')
rigid=pod.cut(tabs)
for dz in [-25,-10,0]:
    check(f'speaker_push_into_rigid_box_{dz}',box(100,45,21.1,0,14,25.9+dz),rigid)

# Measure the delivered solid independently of the grille and clip cutters.
holes=box(94,38,1.4,0,14,48.4).cut(pod)
area=holes.Volume()/1.4
seats=cq.Compound.makeCompound([cq.Solid.makeCylinder(2.95,1.36,cq.Vector(x,y,47.02))
                               for x in (-45.6,45.6) for y in (-4.1,32.1)])
missing=seats.cut(pod).Volume()
clearance=box(84,36,1.38,0,14,47.01).intersect(pod).Volume()
envelope=checks['speaker_envelope_max']
envelope.update(grille_open_area_mm2=round(area,2),through_slots=len(holes.Solids()),
                seat_missing_mm3=round(missing,7),grille_gap_blocked_mm3=round(clearance,7))
envelope['pass'] &= len(holes.Solids())==27 and area>1195 and missing<.001 and clearance<.001
# Each tab must have a clear outward path for the 0.8 mm overlap of the
# maximum frame plus 0.2 mm. This tests void space, not elastic behaviour.
backstop=cq.Compound.makeCompound([box(1.,6.2,20.8,s*52.2,y,23.05)
                                  for s in (-1,1) for y in (3.2,24.8)])
blocked=backstop.intersect(pod).Volume()
clips_check=checks['speaker_push_into_rigid_box_-10']
clips_check.update(end_tabs=len(tabs.Solids()),clip_back_clearance_blocked_mm3=round(blocked,7))
clips_check['pass'] &= len(tabs.Solids())==4 and blocked<.001
print('Speaker grille and frame',envelope,clips_check,flush=True)
for dy in [0,4,8]:
    route=wire_envelope(dy).translate((0,4,-.6))
    check(f'wire_{dy}_vs_case',route,body)
    check(f'wire_{dy}_vs_pod',route,pod.translate((0,dy,0)))
    interference=route.intersect(box(100,45,21.1,0,14+dy,25.9)).Volume()
    result=checks[f'wire_{dy}_vs_pod']
    result['max_speaker_intersection_mm3']=round(interference,7)
    result['pass'] &= interference<.001
check('board_speaker_plug_allowance',board_plug_envelope(),body)
check('board_speaker_wire_channel',board_wire_envelope(),body)
check('board_speaker_wire_vs_electronics',board_wire_envelope(),board)
# A recessed path must leave a continuous outside skin, rather than an exposed slit.
for name,x,y,z in [('plug',*BOARD_PLUG_XY,21.05),('channel',-24.25,29.4675,21.0)]:
    probe=box(4,4,.9,x,y,z);missing=probe.cut(body).Volume()
    checks[f'{name}_recess_preserves_outer_skin']={'missing_mm3':round(missing,7),'pass':missing<.001}
# Preserve both the 1.5 mm inner land and the original continuous sidewall.
land_start=49.95-PLUG_WALL_LAND
wall_probe=box(12,50.8-land_start,2.5,BOARD_PLUG_XY[0],(50.8+land_start)/2,18.45)
missing=wall_probe.cut(body).Volume()
checks['plug_recess_sidewall_is_continuous']={'inner_land_mm':PLUG_WALL_LAND,
    'missing_mm3':round(missing,7),'pass':missing<.001}
check('TF_card_path',box(11.5,18,1.5,2.13,-51,8.85),body)
# Check the front exit and entry independently of the CAD cutter.
# This does not prescribe the full internal flex route or camera mounting pose.
# The old exit at Z15.5 is intentionally closed; it must not force a deep notch.
# The slot is 10 mm wide and 10 mm deep, so the guaranteed ribbon exit band is
# the slot width itself; the ribbon must fit that opening.
camera=box(10,6,.4,0,53.67,3.)
check('top_camera_ribbon_exit',camera,body)
for name,shape in [('speaker',pod),('pedestal',stand),('wall_mount',wall_mount)]:check(f'camera_exit_vs_{name}',camera,shape)
# The slot is 10 mm wide at the screen face, but the 0.8 mm rear corner fillet
# necks the bottom of the pocket down to 8.4 mm. Probe both sections: the
# nominal entry and the guaranteed throat that the ribbon must pass through.
nominal_entry=box(10,6,1.9,0,53.67,-.1)
throat=box(8.4,6,9.9,0,53.67,-.1)
entry_block=nominal_entry.intersect(body).Volume()
throat_block=throat.intersect(body).Volume()
checks['camera_front_entry_open']={'nominal_entry_mm3':round(entry_block,7),
    'throat_mm3':round(throat_block,7),'nominal_width_mm':10.,'throat_width_mm':8.4,
    'pass':entry_block<.001 and throat_block<.001}
rear_web=box(20,1,11.8,0,51.5,10.2)
missing=rear_web.cut(body).Volume()
# The shoulders beside the slot are the cover over the camera area: they must
# stay solid from the screen face all the way to the back.
shoulders=box(6,1,22,8,51.5,0).fuse(box(6,1,22,-8,51.5,0))
shoulder_missing=shoulders.cut(body).Volume()
# The raised hood over the camera: side walls, closed ridge and rear flank must
# all be solid, and the cavity in front of them must stay clear for the camera.
TOP_Y=53.085
CW=CAMERA['camera_cover_width'];CD=CAMERA['camera_cover_depth']
CH=CAMERA['camera_cover_height'];CT=CAMERA['camera_cover_wall']
CR=CAMERA['camera_cover_top_round']
hood=box(CT,CH-CR,CD,-(CW-CT)/2,TOP_Y+(CH-CR)/2,0).fuse(box(CT,CH-CR,CD,(CW-CT)/2,TOP_Y+(CH-CR)/2,0))
hood=hood.fuse(box(CW-2*CR,CT,CD,0,TOP_Y+CH-CT/2,0))
hood_missing=hood.cut(body).Volume()
# The rear flank slopes smoothly back to the rim at Z=ENCLOSURE_DEPTH. Sample it:
# the wall has to be filled just under that surface and there must be no flat plateau
# above it, so the raised area really does end in a support-free slope.
flank_missing=0.;flank_over=0.
for z in [14.,18.,21.]:
    top=TOP_Y+CH*(ENCLOSURE_DEPTH-z)/(ENCLOSURE_DEPTH-CD)
    inside=box(CW-2*CR,.5,.5,0,top-.55,z-.25)
    outside=box(CW-2*CR,1.,.5,0,top+.85,z-.25)
    flank_missing+=inside.cut(body).Volume()
    flank_over+=outside.intersect(body).Volume()
# The whole arched hood body must be present, ridge and flank included.
hood_shape_missing=camera_cover(TOP_Y,ENCLOSURE_DEPTH).cut(body).Volume()
# Inner cavity clears the 8.5 x 8.5 mm camera head (5.5 mm above rim) plus margin,
# and matches the inner rounded arch corners (r_in = CR - CT).
r_in=max(0.,CR-CT)
cavity=box(CW-2*CT,CH-CT-r_in,CD,0,TOP_Y+(CH-CT-r_in)/2,0).fuse(
    box(CW-2*CT-2*r_in,CH-CT,CD,0,TOP_Y+(CH-CT)/2,0))
cavity_blocked=cavity.intersect(body).Volume()
checks['camera_notch_preserves_rear_web']={'missing_mm3':round(missing,7),
    'shoulders_missing_mm3':round(shoulder_missing,7),
    'hood_missing_mm3':round(hood_missing,7),
    'flank_missing_mm3':round(flank_missing,7),
    'flank_over_mm3':round(flank_over,7),
    'hood_shape_missing_mm3':round(hood_shape_missing,7),
    'cavity_blocked_mm3':round(cavity_blocked,7),
    'slot_width_mm':10.,'slot_depth_mm':10.,'rear_web_depth_mm':11.8,
    'cover_height_mm':CH,'cover_width_mm':CW,'cover_depth_mm':CD,'cover_wall_mm':CT,
    'cover_top_round_mm':CR,
    'pass':missing<.001 and shoulder_missing<.001 and hood_missing<.001
            and flank_missing<.001 and flank_over<.001
            and hood_shape_missing<.001 and cavity_blocked<.001}
print('camera_notch_preserves_rear_web',checks['camera_notch_preserves_rear_web'],flush=True)
# The STEP's two glass outlines plus 0.1 mm overall manufacturing allowance.
lens=glass_envelope(.1)
for angle in [30,20,12,8,5,3,1,0]:
    check(f'max_lens_insertion_{angle}',lens.rotate((82.14,0,0),(82.14,1,0),-angle),body)
for dy in [-.1,.1]:check(f'glass_short_edge_allowance_{dy}',lens.translate((0,dy,0)),body)

# Same hook envelope fits either port orientation; no auxiliary fastener.
for y in SPEC['rows']:
    for x in SPEC['columns']:
        check(f'standard_tile_fits_at_{x}_{y}',tile(x,y),body)

notes={'revision':'current','screen_reference':reference_notes(),
       'screen_case_candidate_count':len(candidates),'total_screen_components':len(components),
       'candidate_culling':'Only AABBs wholly in guaranteed empty core X +/-82.44,Y[-47.95,49.95],Z(1.9,14.79) excluded.',
       'mechanical_only':'Gravity mount is a project mechanical interface, not an electrical standard.',
       'load':'Opposite slot orientations seat both loads under gravity; no auxiliary lock. Lift along the rear plane to remove.',
       'speaker_pod':'Four frame seats and end clips. Clearance and open grille area are geometric checks, not predictions of cone excursion, clip stress, sound quality or fatigue.',
       'stand':'Flat shoulders, tapered heels. Lateral play at nominal Z. Approach tested at +/-0.09 mm lateral offset with 6, 3 and 1 mm to go. Heel contact is tested before the 0.20 mm end stop. No friction strips, deformation, wear or pull force modelled.',
       'camera':'10 mm wide top-centre slot open from the screen face to Z=10 mm; rounded rear corners; 11.8 mm rear wall depth retained. The rim either side of the slot stays continuous and covers the camera area. The former rearward ribbon hole is closed. A narrowed arched hood covers the front of the top edge: 14 mm wide, 8 mm high, 2 mm uniform walls (3 mm outer / 1 mm inner top rounds), and a 10 x 6 x 12 mm cavity flush with the 10 mm slot, sized from the real prototype camera photo (~8.5 x 8.5 mm head). Behind the arch the roof slopes smoothly back to the rim to Z=22 mm (~51 deg from horizontal) for support-free printing.',
       'camera_limitation':'Hood dimensions were narrowed from real prototype photo feedback (~8.5 x 8.5 mm head inside previous 18 x 10 mm hood). Full internal flex routing and optical field of view still require physical confirmation on the updated print.',
       'wall_mount':'One-piece 10 mm flush wall-mount backplate sharing the reversed lower gravity hooks (X=±62.5, Y=-28, 8 mm downward drop), broad upper support rail, four 90 x 60 mm M4 countersunk/counterbored wall holes, +X (front-left USB side) cable transition guide covering both USB-C ports, and a 24 x 7.8 mm bottom cable pass-through exit. Covers lower mounting slots with >=1 mm margin and clears both 3.2 mm microphone rays.',
       'printing':'Support disabled; geometry-audited continuous growth and short two-ended bridges.',
       'limitations':'Discrete positions, not continuous sweep, strength or fatigue simulation. No anti-lift retention is intended.',
       'physical_fit':'Maintainer physical prototype confirms glass fit and camera narrowing direction. Narrowed camera hood, ribbed lightened shell, flush wall-mount backplate and other corrected features await another physical check.',
       'fpc_entry':'Independent front-to-recess ribbon allowance prisms check both entrances; installed vendor FPC clearance alone does not establish installability.',
       'hook_clearance':f'Real local joints checked in both normal directions; target total free travel {SPEC["axial_play_target"]:.2f} mm. Whole-module rocking is sampled at five normal positions in both tilt directions. Tight nominal clearance requires physical rechecking.',
       'speaker_plug':'Board-side PH2.0 position from vendor model. Provisional 10 x 6.5 x 5.5 mm mating allowance; PH reference housing XY is 5.8 x 4.5 mm (JST ePH.pdf), not a measurement or identification of the user plug.'}
(OUT/'fit_validation.json').write_text(json.dumps({'checks':checks,'notes':notes,
    'model_source_sha256':model_sources(),'stl_sha256':stl_inputs(),
    'brep_sha256':hashes([OUT/f'{n}.brep' for n in ['shell','speaker','stand','wall_mount','speaker_clips']]),
    'vendor_sha256':source['sha256']},indent=2),encoding='utf-8',newline='\n')
print('FIT_REPORT_SAVED',flush=True)
assert all(v['pass'] for v in checks.values()),[k for k,v in checks.items() if not v['pass']]
