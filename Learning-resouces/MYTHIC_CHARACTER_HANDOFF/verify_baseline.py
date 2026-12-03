from pathlib import Path
import hashlib, sys, tempfile
from lxml import etree as E
ROOT=Path(__file__).resolve().parent
B=ROOT/'baseline'
for line in (ROOT/'review'/'SHA256SUMS.txt').read_text().splitlines():
    h,name=line.split('  ',1)
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h, name
print('Baseline checksums OK')
with tempfile.TemporaryDirectory() as temp:
    # Preserve original script; redirect only its output path in memory.
    s=(B/'yama_face_vector.py').read_text().replace("D=Path('/mnt/data')",f'D=Path({temp!r})',1)
    exec(compile(s,str(B/'yama_face_vector.py'),'exec'),{'__name__':'__main__'})
    for n in ['yama_three_quarter_v4.svg','yama_profile_v4.svg','yama_vector_faces_v4.svg']:
        assert (Path(temp)/n).read_bytes()==(B/n).read_bytes(), n
        print(n, 'byte-identical')
sys.path.insert(0,str(B))
import yama_v5_assembly as assembly
for view in ['quarter','profile']:
    svg=assembly.frame(3.6,view)
    assert svg==(B/f'yama_v5_{view}_scene.svg').read_bytes(),view
    assert not E.fromstring(svg).xpath('//*[local-name()="image"]')
    print(view,'V5 byte-identical; no image elements')
