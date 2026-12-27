"""Validate distributed files and evidence using only the Python standard library."""
from pathlib import Path,PurePosixPath
import hashlib,json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/current'
V=OUT/'verification'
read=lambda name:json.loads((V/name).read_text(encoding='utf-8'))
manifest=read('release_sha256.json')
required={'README.md','LICENSE','.gitignore','.gitattributes',
          'docs/INSTALL_GUIDE.md',
          '.github/workflows/cad.yml','.github/workflows/release.yml'}
required.add('output/current/previews/hero.png')
required.add('output/current/previews/shell.png')
required.add('output/current/previews/side_controls.png')
required.add('output/current/previews/camera_clearance.png')
required.add('output/current/previews/wall_mount.png')
required.add('output/current/previews/speaker.png')
required.update(p.relative_to(ROOT).as_posix() for p in (ROOT/'cad').iterdir()
                if p.suffix in ['.py','.json'] or p.name=='requirements.txt')
required.update(f'output/current/previews/assembly_{name}.png'
                for name in ['speaker','screen','mounts'])
assert required<=manifest.keys(), 'Missing documentation or source in release manifest'
for name,digest in manifest.items():
    path=PurePosixPath(name)
    assert not path.is_absolute() and '..' not in path.parts, name
    assert not name.startswith('design/') and path.suffix not in ['.brep','.stp','.dwg','.pdf','.gcode'], name
    assert path.name!='.DS_Store', name
    actual=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
    assert actual==digest, 'Release files changed; refresh the checked manifest: '+name
parts=['shell','speaker','stand','wall_mount']
assert sorted(p.stem for p in (OUT/'STL').glob('*.stl'))==sorted(parts)
for name in parts:
    for suffix,folder in [('stl','STL'),('step','STEP')]:
        assert f'output/current/{folder}/{name}.{suffix}' in manifest
expected_3mf=[
    'ESP32-P4-7B_X2D_PLA_all_4parts.3mf',
    'ESP32-P4-7B_X2D_PLA_desk_kit.3mf',
    'ESP32-P4-7B_X2D_PLA_wall_kit.3mf',
    'ESP32-P4-7B_X2D_PETG_all_4parts.3mf',
]
assert sorted(p.name for p in (OUT/'3MF').glob('*.3mf'))==sorted(expected_3mf)
for name in expected_3mf:
    assert f'output/current/3MF/{name}' in manifest
build=read('print_validation.json');fit=read('fit_validation.json')
layer=read('support_free_geometry.json');sliced=read('slice_validation.json')
assert set(build['parts'])==set(parts) and all(
    p['valid_CAD'] and p['watertight'] and p['solids']==1 and abs(p['z_min'])<.001
    for p in build['parts'].values())
assert len(fit['checks'])==146 and all(p['pass'] for p in fit['checks'].values())
for name in ['complete_touch_fpc_and_glass_vs_case','complete_lcd_fpc_and_metal_vs_case',
             'touch_fpc_front_entry_open','lcd_fpc_front_entry_open',
             'camera_front_entry_open','camera_notch_preserves_rear_web',
             'camera_head_entry','bezel_above_glass','key1_press','key2_press',
             'slider_seated','slider_angled_entry','slider_a_travel','slider_b_travel','usb_a_plug_access',
             'usb_c1_plug_access','usb_c2_plug_access','usb_c_divider','usb_a_c_land',
             'max_lens_insertion_0.2','max_lens_insertion_0.5','max_lens_insertion_0.9',
             'board_speaker_plug_allowance','board_speaker_wire_channel',
             'speaker_joint_-62.5_axial_play','speaker_joint_62.5_axial_play',
             'pedestal_joint_-62.5_axial_play','pedestal_joint_62.5_axial_play',
             'wall_mount_joint_-62.5_axial_play','wall_mount_joint_62.5_axial_play',
             'speaker_fore_aft_rocking','pedestal_fore_aft_rocking','wall_mount_fore_aft_rocking',
             'wall_mount_lower_aperture_-62.5_covered_with_1mm_margin',
             'wall_mount_lower_aperture_62.5_covered_with_1mm_margin',
             'wall_mount_bottom_cable_exit_open','wall_mount_usb_side_cable_route_open',
             'wall_mount_center_wall_hole_open','wall_mount_keyholes_clear_plate',
             'wall_mount_86box_slots_clear_plate','wall_mount_top_slot_and_clips_clear_plate',
             'mic_-68_clear_wall_mount','mic_68_clear_wall_mount',
             'plug_recess_sidewall_is_continuous']:
    assert fit['checks'][name]['pass'],name
assert fit['checks']['speaker_envelope_max']['through_slots']==27
assert fit['checks']['speaker_push_into_rigid_box_-10']['end_tabs']==4
for x in (-62.5,62.5):
    assert fit['checks'][f'speaker_joint_{x}_axial_play']['uncovered_with_1mm_margin_mm3']<.001
    joint=fit['checks'][f'pedestal_joint_{x}_axial_play']
    assert 0<joint['lateral_total_mm']<.04 and joint['heel_contact_at_0p18_mm3']>1e-5
    assert joint['approach_max_intersection_mm3']<1e-6
assert set(layer['parts'])==set(parts[1:]) and all(p['pass'] for p in layer['parts'].values())
camera=layer['features']['camera_notch']
assert camera['pass'] and not camera['unsupported_regions'] and not camera['new_islands']
assert not camera['bridging_allowed']
for feature in ('keys','slider','usb'):
    audit=layer['features'][feature]
    assert audit['pass'] and not audit['new_islands'] and not audit['unsupported_regions']
assert set(sliced['parts'])==set(parts) and not sliced['support_enabled']
for name,p in sliced['parts'].items():
    assert p['pass'] and p['support_toolpath_seconds']==0 and not p['warning']
    assert p['input_sha256']==manifest[f'output/current/STL/{name}.stl']
for report in [build,fit,layer]:
    for field in ['model_source_sha256','stl_sha256']:
        assert report[field]
        for name,digest in report[field].items():assert manifest[name]==digest, name
expected=json.loads((ROOT/'cad/vendor_reference.json').read_text())
assert fit['vendor_sha256']==expected['sha256']
print(f'RELEASE_VERIFIED: {len(manifest)} files, 4 parts, 4 X2D 3MFs, 146 fit checks, 3 module layer audits, camera notch layer audit, 4 slices')
