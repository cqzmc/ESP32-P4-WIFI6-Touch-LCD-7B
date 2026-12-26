"""Portable fingerprints shared by build, checks and packaging."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]
MODEL_SOURCES = ('build_design.py', 'speaker.py', 'stand.py', 'wall_mount.py', 'interface.py',
                 'primitives.py', 'parameters.json', 'screen_geometry.py', 'side_controls.py', 'wire_route.py')


def hashes(paths):
    return {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(paths)}


def model_sources():
    return hashes([ROOT / 'cad' / name for name in MODEL_SOURCES])


def stl_inputs():
    return hashes(list((ROOT / 'output/current/STL').glob('*.stl')))
