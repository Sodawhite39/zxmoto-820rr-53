from pathlib import Path
import sys
sys.path.insert(0,'src')
from wheels import gauges,parts,WORK
import pack
gauges()
pack.parts=parts
pack.KIT=WORK/'quick'/'kit'
pack.WORK=WORK/'quick'/'work'
for p in [pack.KIT/'parts',pack.KIT/'plates',pack.WORK]:p.mkdir(parents=True,exist_ok=True)
pack.build()
for p in (pack.KIT/'parts').glob('*.stl'): assert p.read_bytes()==(Path('kit/parts')/p.name).read_bytes()
