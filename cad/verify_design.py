"""Discrete mechanical assembly checks for the gravity mounts, not strength proof."""
from pathlib import Path
import json, math
import cadquery as cq
from fit_reference import assembled_screen_component,reference_notes
from primitives import box,rr
from check_controls import check_controls
from interface import SPEC,receiver,flat_adapter as tile
from wire_route import (wire_envelope,board_wire_envelope,board_plug_envelope,
                        BOARD_PLUG_XY,PLUG_WALL_LAND)
from screen_geometry import glass_envelope,CAMERA,camera_cover
from wall_mount import (WALL_HOLES, KEYHOLE_X, KEYHOLE_ENTRY_Y, KEYHOLE_SEAT_Y,
                        BOX86_X_CENTRES, BOX86_Y, BOX86_TRAVEL,
                        TOP_SLOT_XY, TOP_SLOT_TRAVEL, CLIP_SLOTS,
                        CENTER_HOLE_XY, CENTER_HOLE_D,
                        FACE_Z as WM_FACE_Z, BACK_Z as WM_BACK_Z, WEB_TOP_Z as WM_WEB_TOP_Z)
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
    inside=(b.xmin>-80.65 and b.xmax<82.44 and b.ymin>-47.95 and b.ymax<49.95
            and b.zmin>1.9 and b.zmax<14.79)
    if not inside:candidates.append(component)
print('Exact screen/case candidates',len(candidates),'of',len(components),flush=True)
# The preloaded fork seats on the supplied slide switch. Use the complete
# deformed shell here. The other checks use the free, printable solid.
assembled_case=check_controls(body,components,checks)
check('installed_screen_vs_case',cq.Compound.makeCompound(candidates),assembled_case)
check('complete_touch_fpc_and_glass_vs_case',components[1337],body)
check('complete_lcd_fpc_and_metal_vs_case',components[1338],body)
# Independent ribbon-entry allowances cross the glass-seat edge all the way
# from the open front into the recess. The previous LCD roof blocked this path
# even though the installed vendor FPC posed no interference.
for name,x,width in [('touch',-64.,19.),('lcd',.5,29.)]:
    check(f'{name}_fpc_front_entry_open',box(width,1.6,10.6,x,-49.7,-.7),body)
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
# Slim monocoque T-rib wall-mount cable channels, central Ø42 mm hole & multi-scene mounts:
# 1. Central Ø42 mm closed through-wall cable pass-through hole (Ø41.6 mm clear cylinder).
center_wall_hole=cq.Solid.makeCylinder(CENTER_HOLE_D/2.-.2,WM_BACK_Z-WM_FACE_Z+4.,
                                       cq.Vector(CENTER_HOLE_XY[0],CENTER_HOLE_XY[1],WM_FACE_Z-1.))
check('wall_mount_center_wall_hole_open',center_wall_hole,wall_mount)
# 2. Bottom pass-through channel (18 x 4.2 mm clear prism into central Ø42 mm hole).
bottom_cable=box(18.,24.,4.2,0.,-34.,WM_FACE_Z+.1)
check('wall_mount_bottom_cable_exit_open',bottom_cable,wall_mount)
check('wall_mount_bottom_cable_exit_vs_case',bottom_cable,body)
# 3. +X (front-left USB side) cable transition from H1/H2/USB-A to central Ø42 mm hole & bottom exit.
usb_side_shelf=box(5.5,44.,4.2,73.,-19.,WM_FACE_Z+.1)
usb_side_in=box(56.,10.,4.2,48.,-14.,WM_FACE_Z+.1)
usb_route=usb_side_shelf.fuse(usb_side_in).fuse(bottom_cable)
check('wall_mount_usb_side_cable_route_open',usb_route,wall_mount)
check('wall_mount_usb_side_cable_route_vs_case',usb_route,body)
# 4. Six M4 mounting holes (VESA 75x75 + lower 100x60): shafts + recessed 3.2 mm heads clear plate & shell.
screw_probes=cq.Compound.makeCompound([
    cq.Solid.makeCylinder(2.15,WM_BACK_Z-WM_FACE_Z+4.9,cq.Vector(x,y,WM_FACE_Z+.1)).fuse(
        cq.Solid.makeCylinder(4.3,3.2,cq.Vector(x,y,WM_FACE_Z+.1)))
    for x,y in WALL_HOLES])
check('wall_mount_m4_screws_clear_plate',screw_probes,wall_mount)
check('wall_mount_m4_screws_clear_case',screw_probes,body)
# 5. Dual 100 mm pitch keyhole hanging slots (entry Ø9.0, 4.3 mm neck, seated Ø9.4 x 3.2 mm head).
keyhole_probes=cq.Compound.makeCompound([
    cq.Solid.makeCylinder(4.5,WM_BACK_Z-WM_FACE_Z+2.,cq.Vector(x,KEYHOLE_ENTRY_Y,WM_FACE_Z+.1))
    .fuse(box(4.3,KEYHOLE_SEAT_Y-KEYHOLE_ENTRY_Y,WM_BACK_Z-WM_FACE_Z+2.,
              x,(KEYHOLE_ENTRY_Y+KEYHOLE_SEAT_Y)/2.,WM_FACE_Z+.1))
    .fuse(cq.Solid.makeCylinder(4.7,3.2,cq.Vector(x,KEYHOLE_SEAT_Y,WM_FACE_Z+.1)))
    for x in KEYHOLE_X])
check('wall_mount_keyholes_clear_plate',keyhole_probes,wall_mount)
check('wall_mount_keyholes_clear_case',keyhole_probes,body)
# 6. 86-box 60 mm horizontal slots (57..63 mm pitch, M4 shaft + Ø8.2 x 3.2 mm head across travel).
box86_probes=cq.Compound.makeCompound([
    cq.Solid.makeCylinder(2.1,WM_BACK_Z-WM_FACE_Z+2.,cq.Vector(x+dx,BOX86_Y,WM_FACE_Z+.1))
    .fuse(cq.Solid.makeCylinder(4.1,3.2,cq.Vector(x+dx,BOX86_Y,WM_FACE_Z+.1)))
    for x in BOX86_X_CENTRES for dx in (-BOX86_TRAVEL/2.,0.,BOX86_TRAVEL/2.)])
check('wall_mount_86box_slots_clear_plate',box86_probes,wall_mount)
check('wall_mount_86box_slots_clear_case',box86_probes,body)
# 7. Top-center leveling slot (±5 mm) and all 6 snap-clip / zip-tie slots (+ 3.2 mm flush latch bay).
aux_probes=[
    cq.Solid.makeCylinder(2.1,WM_BACK_Z-WM_FACE_Z+2.,cq.Vector(TOP_SLOT_XY[0]+dx,TOP_SLOT_XY[1],WM_FACE_Z+.1))
    .fuse(cq.Solid.makeCylinder(4.1,3.2,cq.Vector(TOP_SLOT_XY[0]+dx,TOP_SLOT_XY[1],WM_FACE_Z+.1)))
    for dx in (-TOP_SLOT_TRAVEL/2.,0.,TOP_SLOT_TRAVEL/2.)]
for cx,cy,w,h in CLIP_SLOTS:
    aux_probes.append(rr(w-.4,h-.4,min(w-.4,h-.4)*.35,WM_FACE_Z+.1,WM_BACK_Z-WM_FACE_Z+2.,cx,cy)
                      .fuse(box(w+2.,h+2.,3.2,cx,cy,WM_FACE_Z+.1)))
check('wall_mount_top_slot_and_clips_clear_plate',cq.Compound.makeCompound(aux_probes),wall_mount)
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
nominal_entry=box(10,6,2.5,0,53.67,-.7)
throat=box(8.4,6,10.5,0,53.67,-.7)
entry_block=nominal_entry.intersect(body).Volume()
throat_block=throat.intersect(body).Volume()
checks['camera_front_entry_open']={'nominal_entry_mm3':round(entry_block,7),
    'throat_mm3':round(throat_block,7),'nominal_width_mm':10.,'throat_width_mm':8.4,
    'pass':entry_block<.001 and throat_block<.001}
rear_web=box(20,1,11.8,0,51.5,10.2)
missing=rear_web.cut(body).Volume()
# The shoulders beside the slot are the cover over the camera area: they must
# stay solid from the screen face all the way to the back.
shoulders=box(6,1,22.6,8,51.5,-.6).fuse(box(6,1,22.6,-8,51.5,-.6))
shoulder_missing=shoulders.cut(body).Volume()
# The raised hood over the camera: side walls, closed ridge and rear flank must
# all be solid, and the cavity in front of them must stay clear for the camera.
TOP_Y=53.085
CW=CAMERA['camera_cover_width'];CD=CAMERA['camera_cover_depth']
CH=CAMERA['camera_cover_height'];CT=CAMERA['camera_cover_wall']
# Independently require the original 14 mm wide structural core and R1 cavity.
CORE=14.;CR=3.
hood=box(CT,CH-CR,CD,-(CORE-CT)/2,TOP_Y+(CH-CR)/2,0).fuse(box(CT,CH-CR,CD,(CORE-CT)/2,TOP_Y+(CH-CR)/2,0))
hood=hood.fuse(box(CORE-2*CR,CT,CD,0,TOP_Y+CH-CT/2,0))
hood_missing=hood.cut(body).Volume()
# The rear flank slopes smoothly back to the rim at the Z=21 rear bevel. Sample it:
# the wall has to be filled just under that surface and there must be no flat plateau
# above it, so the raised area really does end in a support-free slope.
flank_missing=0.;flank_over=0.
for z in [14.,18.,20.,21.]:
    top=TOP_Y+CH*(21.-z)/(21.-CD)
    inside=box(CORE-2*CR,.5,.5,0,top-.55,z-.25)
    outside=box(CORE-2*CR,1.,.5,0,top+.85,z-.25)
    flank_missing+=inside.cut(body).Volume()
    flank_over+=outside.intersect(body).Volume()
# The whole arched hood body must be present, ridge and flank included.
# The last 0.45 mm of the front face has a rolled edge.
hood_profile=camera_cover(TOP_Y,ENCLOSURE_DEPTH).intersect(box(32,12,22,0,57,0))
hood_shape_missing=hood_profile.cut(body).Volume()
# Inner cavity clears the 8.5 x 8.5 mm camera head (5.5 mm above rim) plus margin,
# and matches the inner rounded arch corners (r_in = CR - CT).
r_in=max(0.,CR-CT)
cavity=box(CORE-2*CT,CH-CT-r_in,CD,0,TOP_Y+(CH-CT-r_in)/2,0).fuse(
    box(CORE-2*CT-2*r_in,CH-CT,CD,0,TOP_Y+(CH-CT)/2,0))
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
    'crown_flat_mm':8.,'core_width_mm':CORE,'cavity_top_round_mm':1.,
    'pass':missing<.001 and shoulder_missing<.001 and hood_missing<.001
            and flank_missing<.001 and flank_over<.001
            and hood_shape_missing<.001 and cavity_blocked<.001}
print('camera_notch_preserves_rear_web',checks['camera_notch_preserves_rear_web'],flush=True)
# A nominal 8.5 mm camera head reaches 5.5 mm above the rim during insertion.
check('camera_head_entry',box(8.5,8.5,9.7,0,54.335,-.7),body)
# Confirm four continuous front lands against the glass datum, including both
# narrow lower FPC sections. Do not infer the stand-off from the hood height.
lands=cq.Compound.makeCompound([box(.85,89,.60,x,.5,-.6) for x in [-84.1,84.1]]+
    [box(160,.7,.60,0,-51.15,-.6)]+[box(73,1.,.6,x,51.55,-.6) for x in [-42,42]])
lost=lands.cut(body).Volume()
rise=components[1337].BoundingBox().zmin-body.BoundingBox().zmin
checks['bezel_above_glass']={'rise_mm':round(rise,4),'missing_mm3':round(lost,6),
    'pass':lost<.001 and abs(rise-.6)<.001}

# Close-fit plug allowances. Include the recessed barrel, not only the metal tip.
for name,x,y,z,w,h in [('usb_c1',81.682,-33.915,10.47,12,6),
                       ('usb_c2',81.682,-18.65005,10.47,12,6),
                       ('usb_a',82.,.1,12.25,16,8.8)]:
    probe=(cq.Workplane('YZ',origin=(x,y,z)).sketch().rect(w,h)
           .vertices().fillet(1.).finalize().extrude(6).val())
    check(f'{name}_plug_access',probe,body)
web=box(1.85,2.,6.,84.475,-26.282525,7.47)
missing=web.cut(body).Volume()
checks['usb_c_divider']={'missing_mm3':round(missing,7),'pass':missing<.001}
# Separate, solid lands between the three sockets.
land=box(1.85,3.8,5.,84.475,-10.28,8.4)
lost=land.cut(body).Volume()
checks['usb_a_c_land']={'land_width_mm':3.8,'missing_mm3':round(lost,7),'pass':lost<.001}

# The STEP's two glass outlines plus 0.1 mm overall manufacturing allowance.
lens=glass_envelope(.1)
for angle in [30,20,12,8,5,3,1,.9,.5,.2,0]:
    check(f'max_lens_insertion_{angle}',lens.rotate((82.14,0,0),(82.14,1,0),-angle),body)
for dy in [-.1,.1]:check(f'glass_short_edge_allowance_{dy}',lens.translate((0,dy,0)),body)

# Same hook envelope fits either port orientation; no auxiliary fastener.
for y in SPEC['rows']:
    for x in SPEC['columns']:
        check(f'standard_tile_fits_at_{x}_{y}',tile(x,y),body)

notes={'revision':'current','screen_reference':reference_notes(),
       'screen_case_candidate_count':len(candidates),'total_screen_components':len(components),
       'candidate_culling':'Only AABBs wholly in guaranteed empty core X [-80.65,82.44],Y[-47.95,49.95],Z(1.9,14.79) excluded.',
       'mechanical_only':'Gravity mount is a project mechanical interface, not an electrical standard.',
       'load':'Opposite slot orientations seat both loads under gravity; no auxiliary lock. Lift along the rear plane to remove.',
       'speaker_pod':'Four frame seats and end clips. Clearance and open grille area are geometric checks, not predictions of cone excursion, clip stress, sound quality or fatigue.',
       'stand':'Flat shoulders, tapered heels. Lateral play at nominal Z. Approach tested at +/-0.09 mm lateral offset with 6, 3 and 1 mm to go. Heel contact is tested before the 0.20 mm end stop. No friction strips, deformation, wear or pull force modelled.',
       'camera':CAMERA['camera_reference'],
       'camera_limitation':'8.5 mm head estimate from the initial prototype. Recheck lens position, field of view and flex routing on the new print.',
       'side_access':'Bed-level XY-plane flexures: 14.0 mm X torsion-bending bar with zero-prebend 3.85 mm self-centering slider fork (±2.30 mm travel) and 8.0 mm X diving-board dual keys (0.25 mm static gap, 0.75 mm travel stop). Assumed 0.25 mm key stroke and mirrored opposite slide position. Kinematic checks only, no retention force, creep or cyclic test. Assumed R1 plug bodies 16 x 8.8 mm (A) and 12 x 6 mm (C).',
       'wall_mount':'One-piece 5.4 mm slim monocoque T-rib wall-mount backplate (1.6 mm solid deck + 5.4 mm perimeter flange & orthogonal ribs) sharing the reversed lower gravity hooks (X=±62.5, Y=-28, 8 mm drop), central Ø42 mm closed through-wall cable hole, VESA 75 x 75 mm M4 holes, 86-box 60 mm horizontal slots (57-63 mm), dual 100 mm keyhole hanging slots + matching 100 x 60 mm lower M4 holes, top-center ±5 mm leveling slot, 6 recessed snap-clip/buckle/zip-tie slots, +X USB side cable corridor (4.4 mm deep) and 20 x 4.4 mm bottom cable exit. Covers lower mounting slots with >=1 mm margin and clears both 3.2 mm microphone rays.',
       'printing':'Support disabled; geometry-audited continuous growth and short two-ended bridges.',
       'limitations':'Discrete positions, not continuous sweep, strength or fatigue simulation. No anti-lift retention is intended.',
       'physical_fit':'Maintainer physical prototype confirms glass fit and camera narrowing direction. Blended camera crown, 0.60 mm lip, integral controls, flush wall-mount backplate and other corrected features await another physical check.',
       'fpc_entry':'Independent front-to-recess ribbon allowance prisms check both entrances; installed vendor FPC clearance alone does not establish installability.',
       'hook_clearance':f'Real local joints checked in both normal directions; target total free travel {SPEC["axial_play_target"]:.2f} mm. Whole-module rocking is sampled at five normal positions in both tilt directions. Tight nominal clearance requires physical rechecking.',
       'speaker_plug':'Board-side PH2.0 position from vendor model. Provisional 10 x 6.5 x 5.5 mm mating allowance; PH reference housing XY is 5.8 x 4.5 mm (JST ePH.pdf), not a measurement or identification of the user plug.'}
(OUT/'fit_validation.json').write_text(json.dumps({'checks':checks,'notes':notes,
    'model_source_sha256':model_sources(),'stl_sha256':stl_inputs(),
    'brep_sha256':hashes([OUT/f'{n}.brep' for n in ['shell','speaker','stand','wall_mount','speaker_clips']]),
    'vendor_sha256':source['sha256']},indent=2),encoding='utf-8',newline='\n')
print('FIT_REPORT_SAVED',flush=True)
assert all(v['pass'] for v in checks.values()),[k for k,v in checks.items() if not v['pass']]
