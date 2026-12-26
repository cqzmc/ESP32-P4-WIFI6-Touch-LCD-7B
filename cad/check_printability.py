"""Layer footprint audit: self-support, new islands and two-ended short bridges.

This analyses geometry, independently of switching slicer supports off. It does
not simulate filament flow/cooling or prove physical print quality.
"""
from pathlib import Path
import json,math
import numpy as np
import trimesh
from shapely.geometry import Point,LineString,box as rectangle
from shapely.ops import unary_union
from evidence import hashes,model_sources

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/current'


def fin_sections(mesh):
    """Nominal fore/aft bending demand below the hooks, not an allowable load.

    Approximate four 0.4 mm walls by a 1.6 mm perimeter, ignoring all infill.
    Apply a whole example load to either arm individually. Use centroidal Ixx
    of the perimeter polygon, subtracting its holes, in print coordinates.
    """
    def ixx(ring,cy):
        x,y=np.asarray(ring.coords).T
        y=y-cy
        cross=x[:-1]*y[1:]-x[1:]*y[:-1]
        return abs(float(np.sum(cross*(y[:-1]**2+y[:-1]*y[1:]+y[1:]**2))/12))

    heights=np.arange(4.1,39.3,.4)
    samples=[]
    for h,section in zip(heights,mesh.section_multiplane([0,0,0],[0,0,1],heights)):
        fins=section.polygons_full
        assert len(fins)==2,('separate fins expected',h)
        for fin in fins:
            wall=fin.difference(fin.buffer(-1.6))
            cy=wall.centroid.y
            inertia=ixx(wall.exterior,cy)-sum(ixx(r,cy) for r in wall.interiors)
            modulus=inertia/max(cy-wall.bounds[1],wall.bounds[3]-cy)
            stress=5/wall.area+(5*30+2*120)/modulus
            samples.append((stress,h,wall.area,modulus))
    peak,height,area,modulus=max(samples)
    return {'sections_per_fin':len(heights),'step_mm':.4,'wall_band_mm':1.6,
            'assumed_vertical_N':5,'eccentricity_mm':30,'horizontal_N':2,'lever_mm':120,
            'peak_nominal_MPa':round(peak,3),'peak_height_mm':round(height,2),
            'area_at_peak_mm2':round(area,2),'section_modulus_at_peak_mm3':round(modulus,2),
            'limitations':'One fin with full example moment, ideal perimeter only. No material limit, hook stress, root concentration, layer bonding, creep or stability prediction.'}


def audit(path,limit,region=None):
    m=trimesh.load_mesh(path)
    heights=np.arange(.10,m.bounds[1,2]-.0001,.2)
    sections=m.section_multiplane([0,0,0],[0,0,1],heights)
    previous=None;fail=[];bridges=[];islands=[];max_gap=0
    for h,section in zip(heights,sections):
        if section is None:continue
        current=unary_union(section.polygons_full).buffer(0)
        if region is not None:
            current=current.intersection(rectangle(*region)).buffer(0)
        if previous is not None:
            polys=[current] if current.geom_type=='Polygon' else list(current.geoms)
            for p in polys:
                if p.area>.03 and p.intersection(previous.buffer(.25)).area<.001:
                    islands.append({'height':round(float(h),2),'area':round(p.area,4)})
            over=current.difference(previous.buffer(.28))
            pieces=[over] if over.geom_type=='Polygon' else list(getattr(over,'geoms',[]))
            for p in pieces:
                if p.area<.025:continue
                pts=[p.representative_point()]
                coords=list(p.exterior.coords)
                pts += [Point(v) for v in coords[::max(1,len(coords)//18)]]
                x0,y0,x1,y1=p.bounds
                if p.area>.15:
                    pts += [Point(x,y) for x in np.arange(x0+.2,x1,.5)
                            for y in np.arange(y0+.2,y1,.5) if p.contains(Point(x,y))]
                point=max(pts,key=lambda q:q.distance(previous))
                gap=point.distance(previous);max_gap=max(max_gap,gap)
                if gap<=.31:continue
                best=math.inf
                for angle in np.arange(0,180,10):
                    u=np.array([math.cos(math.radians(angle)),math.sin(math.radians(angle))])
                    pos=np.array([point.x,point.y]);line=LineString([pos-u*(limit+1),pos+u*(limit+1)])
                    # Endpoints may overlap the edge of a 0.4 mm extrusion.
                    hits=line.intersection(previous.buffer(.20))
                    hits=[hits] if hits.geom_type in ['LineString','Point'] else list(getattr(hits,'geoms',[]))
                    minus=[];plus=[]
                    for seg in hits:
                        cs=list(seg.coords)
                        ts=[float((np.array(v[:2])-pos)@u) for v in cs]
                        if not ts:continue
                        if max(ts)<0:minus.append(-max(ts))
                        elif min(ts)>0:plus.append(min(ts))
                    if minus and plus:
                        span=min(minus)+min(plus)
                        # The whole crossing must have material in this layer;
                        # do not mistake a cantilever around a hole for a bridge.
                        crossing=LineString([pos-u*min(minus),pos+u*min(plus)])
                        if crossing.difference(current.buffer(.04)).length<.12:best=min(best,span)
                item={'height':round(float(h),2),'gap_from_previous_mm':round(gap,3),
                      'point_xy':[round(point.x,3),round(point.y,3)],
                      'two_end_span_mm':round(best,3) if math.isfinite(best) else None,
                      'area_mm2':round(p.area,3)}
                if best<=limit+.15:bridges.append(item)
                else:fail.append(item)
        previous=current
    return {'file':path.name,'layer_height_mm':.2,'self_support_allowance_mm':.28,
            'layers_checked':len(heights),'bridge_limit_mm':limit,
            'maximum_gap_from_previous_mm':round(max_gap,3),
            'maximum_two_end_bridge_mm':max([v['two_end_span_mm'] for v in bridges],default=0),
            'bridge_regions':bridges,'unsupported_regions':fail,'new_islands':islands,
            'pass':not fail and not islands}

def audit_camera_notch(path):
    # Inspect the actual delivered STL at its top edge. This region should
    # only recede as it prints: a restored front crossbar would create an
    # unsupported span even when a slicer's support option is disabled.
    m=trimesh.load_mesh(path)
    # The camera cover adds a raised hood above the top edge, so the audited
    # band has to cover the hood as well as the slot underneath it.
    region=rectangle(-20,m.bounds[0,1]-.1,20,m.bounds[0,1]+12)
    heights=np.arange(.10,m.bounds[1,2]-.0001,.2)
    sections=m.section_multiplane([0,0,0],[0,0,1],heights)
    previous=None;unsupported=[];islands=[];max_area=0.
    for h,section in zip(heights,sections):
        if section is None:continue
        current=unary_union(section.polygons_full).intersection(region).buffer(0)
        if previous is not None:
            supported=previous.buffer(.28)
            excess=current.difference(supported).area
            max_area=max(max_area,excess)
            if excess>.025:
                unsupported.append({'height':round(float(h),2),'area_mm2':round(excess,4)})
            polys=[current] if current.geom_type=='Polygon' else list(current.geoms)
            for p in polys:
                if p.area>.03 and p.intersection(supported).area<.001:
                    islands.append({'height':round(float(h),2),'area_mm2':round(p.area,4)})
        previous=current
    return {'file':path.name,'region_print_xy_mm':[round(float(v),4) for v in region.bounds],
            'layer_height_mm':.2,'layers_checked':len(heights),'self_support_allowance_mm':.28,
            'bridging_allowed':False,'maximum_unsupported_area_mm2':round(max_area,4),
            'unsupported_regions':unsupported,'new_islands':islands,
            'pass':not unsupported and not islands}


report={'revision':'current','parts':{},'features':{},
        'method':'0.20 mm horizontal sections; previous-layer footprint; two-ended bridge tests with 0.20 mm bead overlap at anchors; separate from slicer support switch.',
        'limitation':'Geometric audit, not physical filament-flow or strength validation.'}
for name in ['speaker','stand','wall_mount']:
    print('Layer audit',name,flush=True)
    r=audit(OUT/'STL'/f'{name}.stl',4.5)
    if name=='stand':
        r['fin_bending_estimate']=fin_sections(trimesh.load_mesh(OUT/'STL/stand.stl'))
    report['parts'][name]=r
    print(name,'pass',r['pass'],'bridges',r['maximum_two_end_bridge_mm'],
          'unsupported',len(r['unsupported_regions']),'islands',len(r['new_islands']),flush=True)
camera=audit_camera_notch(OUT/'STL/shell.stl')
for name,bounds,limit in [('keys',(-90,-38.0,-75,-20),8.),
                          ('slider',(69,-38.0,90,-20),11.5),
                          ('usb',(82.45,-8,90,49),16.6)]:
    result=audit(OUT/'STL/shell.stl',limit,bounds)
    result['region_print_xy_mm']=bounds
    report['features'][name]=result
    print(name,result['pass'],result['maximum_two_end_bridge_mm'],flush=True)
report['features']['camera_notch']=camera
print('Camera notch layer audit',camera,flush=True)
report['model_source_sha256']=model_sources()
report['stl_sha256']=hashes([OUT/'STL'/f'{name}.stl' for name in ['shell',*report['parts']]])
(OUT/'verification/support_free_geometry.json').write_text(json.dumps(report,indent=2),encoding='utf-8',newline='\n')
assert all(r['pass'] for r in report['parts'].values())
assert camera['pass'],camera
assert all(r['pass'] for r in report['features'].values())
