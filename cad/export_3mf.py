"""Export ready-to-print Bambu Studio .3mf project files for Bambu Lab X2D.

Generates clean, support-free, multi-plate sliced .3mf files directly from the
current verified STL solids so users can open and print immediately in Bambu
Studio or upload to MakerWorld / Bambu Handy.
"""
from pathlib import Path
import json
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/current'
STL_DIR = OUT / 'STL'
DEST = OUT / '3MF'

DEFAULT_APP = (Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'Bambu Studio'
               if os.name == 'nt' else Path('/Applications/BambuStudio.app'))
APP = Path(os.environ.get('BAMBU_APP', DEFAULT_APP))
if os.name == 'nt':
    EXE = APP / 'bambu-studio.exe'
    PROFILES = APP / 'resources/profiles/BBL'
else:
    EXE = APP / 'Contents/MacOS/BambuStudio'
    PROFILES = APP / 'Contents/Resources/profiles/BBL'

MACHINE_NAME = 'Bambu Lab X2D 0.4 nozzle'
PROCESS_BASE = '0.20mm Standard @BBL X2D'
MACHINE_JSON = PROFILES / 'machine' / f'{MACHINE_NAME}.json'

PROCESS_OVERRIDES = {
    'name': PROCESS_BASE,
    'from': 'system',
    'instantiation': 'true',
    'compatible_printers': [MACHINE_NAME],
    'enable_support': '0',
    'bridge_no_support': '1',
    'wall_generator': 'arachne',
    'layer_height': '0.2',
    'wall_loops': '4',
    'sparse_infill_density': '15%',
    'sparse_infill_pattern': 'gyroid',
    'support_threshold_angle': '45',
    'support_type': 'normal(auto)',
    'brim_type': 'no_brim',
    'curr_bed_type': 'Textured PEI Plate',
}

KITS = [
    ('ESP32-P4-7B_X2D_PLA_all_4parts.3mf',
     'Bambu PLA Basic @BBL X2D 0.4 nozzle', 'PLA',
     ['shell.stl', 'speaker.stl', 'stand.stl', 'wall_mount.stl']),
    ('ESP32-P4-7B_X2D_PLA_desk_kit.3mf',
     'Bambu PLA Basic @BBL X2D 0.4 nozzle', 'PLA',
     ['shell.stl', 'speaker.stl', 'stand.stl']),
    ('ESP32-P4-7B_X2D_PLA_wall_kit.3mf',
     'Bambu PLA Basic @BBL X2D 0.4 nozzle', 'PLA',
     ['shell.stl', 'wall_mount.stl']),
    ('ESP32-P4-7B_X2D_PETG_all_4parts.3mf',
     'Generic PETG @BBL X2D 0.4 nozzle', 'PETG',
     ['shell.stl', 'speaker.stl', 'stand.stl', 'wall_mount.stl']),
]


def flatten_profile(folder, name):
    path = PROFILES / folder / f'{name}.json'
    item = json.loads(path.read_text(encoding='utf-8'))
    parent = item.pop('inherits', '')
    base = flatten_profile(folder, parent) if parent else {}
    base.update(item)
    return base


def main():
    assert EXE.is_file(), f'Bambu Studio executable not found: {EXE} (set BAMBU_APP)'
    DEST.mkdir(parents=True, exist_ok=True)
    summary = {}

    with tempfile.TemporaryDirectory(prefix='esp32_export_3mf_') as td:
        tmp = Path(td)
        proc = flatten_profile('process', PROCESS_BASE)
        proc.update(PROCESS_OVERRIDES)
        proc_path = tmp / 'process.json'
        proc_path.write_text(json.dumps(proc), encoding='utf-8', newline='\n')

        for filename, filament_name, expected_type, stls in KITS:
            print(f'Exporting {filename} ({stls})...', flush=True)
            fila = flatten_profile('filament', filament_name)
            fila.update(name=filament_name, **{'from': 'system', 'instantiation': 'true'})
            fila_path = tmp / f'{Path(filename).stem}_filament.json'
            fila_path.write_text(json.dumps(fila), encoding='utf-8', newline='\n')

            job_dir = tmp / Path(filename).stem
            stl_paths = [str((STL_DIR / s).resolve()) for s in stls]
            cmd = [
                str(EXE),
                '--datadir', str(tmp / f'userdata_{Path(filename).stem}'),
                '--load-settings', f'{MACHINE_JSON};{proc_path}',
                '--load-filaments', str(fila_path),
                '--load-defaultfila',
                '--load-filament-ids', ','.join(['1'] * len(stls)),
                '--arrange', '1',
                '--orient', '0',
                '--slice', '0',
                '--outputdir', str(job_dir),
                '--export-3mf', filename,
                *stl_paths,
            ]
            res = subprocess.run(cmd, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, errors='replace')
            assert res.returncode == 0, f'{filename} failed:\n{res.stdout[-3000:]}'

            result = json.loads((job_dir / 'result.json').read_text(encoding='utf-8'))
            assert result['return_code'] == 0, result
            plates_info = []
            for idx, plate in enumerate(result['sliced_plates'], 1):
                gcode_path = job_dir / f'plate_{idx}.gcode'
                gcode = gcode_path.read_text(encoding='utf-8', errors='replace')
                for setting in ('enable_support = 0',
                                'filament_type = ' + expected_type,
                                'printer_model = Bambu Lab X2D',
                                'wall_loops = 4',
                                'wall_generator = arachne',
                                'sparse_infill_density = 15%',
                                'sparse_infill_pattern = gyroid',
                                'layer_height = 0.2'):
                    assert '; ' + setting in gcode, (filename, idx, setting)
                times = plate['feature_type_times']
                support_s = sum(v for k, v in times.items() if k.startswith('Support'))
                warning = plate.get('warning_message', '')
                assert support_s == 0, (filename, idx, support_s)
                assert not warning, (filename, idx, warning)
                plates_info.append({
                    'plate': idx,
                    'seconds': round(plate['total_predication']),
                    'filament_g': round(sum(f['total_used_g'] for f in plate['filaments']), 2),
                })

            exported = job_dir / filename
            assert exported.is_file(), f'Missing exported 3mf: {exported}'
            target = DEST / filename
            target.write_bytes(exported.read_bytes())
            size_mb = round(target.stat().st_size / 1048576, 2)
            summary[filename] = {
                'size_mb': size_mb,
                'filament': filament_name,
                'parts': stls,
                'plates': plates_info,
            }
            print('  OK:', json.dumps(summary[filename], ensure_ascii=False), flush=True)

    print('EXPORT_3MF_DONE', flush=True)
    print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
