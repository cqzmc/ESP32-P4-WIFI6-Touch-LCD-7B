"""Run real Bambu CLI slices in the delivered orientation, with supports off.

The independent layer-footprint audit is check_printability.py. This script
checks actual toolpath generation and records settings/input hashes; it does
not assert that an automatic-support heuristic will never add optional support.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,tempfile

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/current'
# The CLI, the bundled profiles and the config location differ per platform.
# BAMBU_APP points at the install directory (Windows) or the .app bundle (macOS).
DEFAULT_APP=(Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Bambu Studio'
             if os.name=='nt' else Path('/Applications/BambuStudio.app'))
APP=Path(os.environ.get('BAMBU_APP',DEFAULT_APP))
if os.name=='nt':
    EXE=APP/'bambu-studio.exe'
    PROFILES=APP/'resources/profiles/BBL'
else:
    EXE=APP/'Contents/MacOS/BambuStudio'
    PROFILES=APP/'Contents/Resources/profiles/BBL'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--p1s-petg',action='store_true',help='Use the earlier P1S / PETG reference')
parser.add_argument('--stand-only',action='store_true',help='Compare one stand without replacing release evidence')
args=parser.parse_args()
machine='Bambu Lab P1S 0.4 nozzle' if args.p1s_petg else 'Bambu Lab X2D 0.4 nozzle'
material='Generic PETG' if args.p1s_petg else 'Bambu PLA Basic @BBL X2D 0.4 nozzle'
process='0.20mm Standard @BBL X1C' if args.p1s_petg else '0.20mm Standard @BBL X2D'
MACHINE=PROFILES/'machine'/f'{machine}.json'


def slicer_version():
    """Read the installed slicer version so the evidence names its own tool."""
    if os.name=='nt':
        import ctypes
        from ctypes import wintypes
        try:
            size=ctypes.windll.version.GetFileVersionInfoSizeW(str(EXE),None)
            buf=ctypes.create_string_buffer(size)
            ctypes.windll.version.GetFileVersionInfoW(str(EXE),None,size,buf)
            ptr=ctypes.c_void_p(); count=wintypes.UINT()
            ctypes.windll.version.VerQueryValueW(buf,'\\',ctypes.byref(ptr),ctypes.byref(count))
            # VS_FIXEDFILEINFO: dwFileVersionMS at offset 8, dwFileVersionLS at 12.
            fixed=ctypes.cast(ptr,ctypes.POINTER(ctypes.c_byte*32)).contents
            ms=ctypes.cast(ctypes.byref(fixed,8),ctypes.POINTER(ctypes.c_uint)).contents.value
            ls=ctypes.cast(ctypes.byref(fixed,12),ctypes.POINTER(ctypes.c_uint)).contents.value
            return '%02d.%02d.%02d.%02d'%(ms>>16,ms&0xffff,ls>>16,ls&0xffff)
        except Exception:
            return 'unknown'
    plist=APP/'Contents/Info.plist'
    if plist.is_file():
        import re
        m=re.search(r'<key>CFBundleShortVersionString</key>\s*<string>([^<]+)</string>',
                    plist.read_text(errors='ignore'))
        if m:
            return m.group(1)
    return 'unknown'

PROCESS={'type':'process','name':'ESP32 current 0.20 support-free audit',
    'inherits':process,'from':'user','instantiation':'true',
    'compatible_printers':[machine],
    'enable_support':'0','bridge_no_support':'1','wall_generator':'arachne','layer_height':'0.2','wall_loops':'4',
    'sparse_infill_density':'15%','sparse_infill_pattern':'gyroid',
    'support_threshold_angle':'45','support_type':'normal(auto)',
    'brim_type':'no_brim','curr_bed_type':'Textured PEI Plate'}
def flatten_filament(name):
    p=PROFILES/'filament'/f'{name}.json'
    item=json.loads(p.read_text())
    parent=item.pop('inherits','')
    base=flatten_filament(parent) if parent else {}
    base.update(item)
    return base
filament=flatten_filament(material)
filament.update(name='ESP32 current '+material+' audit',**{'from':'user'})
report={'revision':'current','slicer':'Bambu Studio '+slicer_version(),
    'reference_printer':machine,'filament':material,'process':process,
    'wall_loops':4,'wall_generator':'arachne','sparse_infill':'15% gyroid',
    'layer_height_mm':.2,'support_enabled':False,'auto_orientation':False,
    'notes':['Reference profile is a verification setup, not a printer-specific G-code deliverable.',
             'Automatic supports can still be suggested for small bridges. Keep supports off.',
             'Geometry is checked separately; this slice is not a physical print test.'],
    'parts':{}}
with tempfile.TemporaryDirectory(prefix='esp32_current_slice_') as td:
    tmp=Path(td);settings=tmp/'process.json';settings.write_text(json.dumps(PROCESS))
    fila=tmp/'filament.json';fila.write_text(json.dumps(filament))
    for stl in sorted((OUT/'STL').glob('stand.stl' if args.stand_only else '*.stl')):
        print('Slice',stl.name,flush=True)
        dest=tmp/stl.stem
        command=[str(EXE),'--datadir',str(tmp/'userdata'),'--load-settings',f'{MACHINE};{settings}',
              '--load-filaments',str(fila),'--load-defaultfila','--load-filament-ids','1',
              '--arrange','1','--orient','0','--slice','0','--outputdir',str(dest),
              '--export-3mf','verification.3mf',str(stl)]
        p=subprocess.run(command,cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                         text=True,errors='replace')
        assert p.returncode==0,p.stdout[-3000:]
        result=json.loads((dest/'result.json').read_text());plate=result['sliced_plates'][0]
        gcode=(dest/'plate_1.gcode').read_text()
        expected_type='PETG' if args.p1s_petg else 'PLA'
        for setting in ('enable_support = 0','filament_type = '+expected_type,
                        'printer_model = '+machine.split(' 0.4')[0], 'wall_loops = 4',
                        'wall_generator = arachne',
                        'sparse_infill_density = 15%', 'sparse_infill_pattern = gyroid',
                        'layer_height = 0.2'):
            assert '; '+setting in gcode,setting
        times=plate['feature_type_times'];support=sum(v for k,v in times.items() if k.startswith('Support'))
        warning=plate.get('warning_message','')
        record={'input_sha256':hashlib.sha256(stl.read_bytes()).hexdigest(),
                'return_code':result['return_code'],'layers':gcode.count('; CHANGE_LAYER'),
                'support_toolpath_seconds':round(support,3),'warning':warning,
                'estimated_seconds':round(plate['total_predication']),
                'estimated_filament_g':round(sum(f['total_used_g'] for f in plate['filaments']),2),
                'bridge_toolpath_seconds':round(times.get('Bridge',0),1),
                'pass':result['return_code']==0 and support==0 and not warning}
        report['parts'][stl.stem]=record
        print(stl.stem,record,flush=True)
        assert record['pass'],record
assert report['parts']
if not args.stand_only:
    (OUT/'verification/slice_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8',newline='\n')
print('SLICE_VERIFIED',flush=True)
