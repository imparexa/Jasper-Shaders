from pathlib import Path
import hashlib,zipfile,re,json
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'shaders'
def check(p,seen=()):
 assert p.is_file() and p not in seen,p
 for name in re.findall(r'^\s*#include\s+"([^"]+)"',p.read_text(),re.M):
  check(S/name.lstrip('/') if name.startswith('/') else p.parent/name,seen+(p,))
for p in S.rglob('*'):
 if p.suffix in ('.vsh','.fsh'):check(p)
 if p.suffix in ('.vsh','.fsh','.glsl','.properties'):
  assert not re.search(r'\b(?:CUSTOM_IMAGES|COMPUTE_SHADERS|imageAtomicMax|imageStore|imageLoad|uimage3D|image3D|sampler3D|MC_OS_MAC)\b',p.read_text()),p
assert not list(S.rglob('*.csh'))
assert not re.search(r'^(?:iris.features\.|image\.|bufferObject\.)',(S/'shaders.properties').read_text(),re.M)
report=json.loads((ROOT/'macos-validation-results.json').read_text())
assert report['total_program_links']==1800
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='SHA256SUMS')
(ROOT/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files))
files.append(ROOT/'SHA256SUMS')
archive=ROOT.parent/'Jasper-shaders-v1.5-Mac-Only.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in files:z.write(p,p.relative_to(ROOT))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert 'shaders/shaders.properties' in z.namelist()
 assert not any(n.endswith('.csh') for n in z.namelist())
print(archive,archive.stat().st_size,'bytes; CRC, includes and Mac-only source audit passed')
