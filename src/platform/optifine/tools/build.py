#!/usr/bin/env python3
"""Check source structure, write manifests, and build the installable source ZIP."""
import hashlib, re, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'shaders'

def included(path,chain=()):
    assert path.is_file(),f'Missing {path}'
    assert path not in chain,f'Include cycle {path}'
    text=path.read_text()
    assert text.strip(),f'Empty source {path}'
    for rel in re.findall(r'^\s*#include\s+"([^"]+)"',text,re.M):
        q=S/rel.lstrip('/') if rel.startswith('/') else path.parent/rel
        included(q,chain+(path,))

def files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.zip'])

def main():
    for name in ['README.md','LICENCE','ARCHITECTURE.md','VALIDATION.md','shaders/shaders.properties','shaders/block.properties']:
        assert (ROOT/name).is_file(),name
    programs=[p for p in S.rglob('*.vsh') if p.parent.name!='lib']
    assert len(programs)==72
    for p in programs:
        for q in [p,p.with_suffix('.fsh')]:
            assert q.read_text().startswith('#version 330 compatibility')
            included(q)
    for p in S.rglob('*.fsh'):
        if p.parent.name!='lib':assert p.with_suffix('.vsh').is_file()
    # Expose every legal numerical setting once; reject unresolved menu/profile tokens.
    formats=(S/'lib/deferred.fsh').read_text()
    assert not re.search(r'^\s*#define\s+RGBA16F\b',formats,re.M), 'Do not macro-expand Iris format tokens'
    for index in (0,1,2,4):
        assert f'const int colortex{index}Format = RGBA16F;' in formats
    text=(S/'lib/settings.glsl').read_text()
    options={k:values.split() for k,values in re.findall(r'^#define (\w+) \S+ // \[([^\]]+)\]',text,re.M)}
    options.update({k:values.split() for k,values in re.findall(r'^const (?:int|float) (\w+) = [^;]+; // \[([^\]]+)\]',text,re.M)})
    properties=(S/'shaders.properties').read_text()
    combined='\n'.join(p.read_text() for p in (S/'lib').iterdir())
    for key in options:assert len(re.findall(r'\b'+re.escape(key)+r'\b',combined))>1 or key in ['shadowMapResolution','shadowDistance'],key
    for line in re.findall(r'^screen(?:\.\w+)?=(.*)',properties,re.M):
        for token in line.split():
            if token.startswith('['):assert 'screen.'+token[1:-1]+'=' in properties
            elif not token.startswith('<'):assert token in options,token
    for line in re.findall(r'^profile\.\w+=(.*)',properties,re.M):
        for token in line.split():
            key,val=token.split(':');assert val in options[key],token
    tree=ROOT/'FILE_TREE.md';checksum=ROOT/'SHA256SUMS'
    # Tree includes generated files themselves, using an exhaustive indented list.
    tree.touch();checksum.touch()
    entries=[p.relative_to(ROOT) for p in files()]
    lines=['# Complete project file tree','','All paths below are relative to the archive root. `shaders/` is directly at that root.','']
    def branch(parent,depth):
        children=sorted({Path(*p.parts[:depth+1]) for p in entries if p.parts[:depth]==parent.parts},key=lambda x:(x.name.find('.')>=0,x.name))
        for child in children:
            isdir=any(len(p.parts)>depth+1 and p.parts[:depth+1]==child.parts for p in entries)
            lines.append('  '*depth+'- '+child.name+('/' if isdir else ''))
            if isdir:branch(child,depth+1)
    branch(Path(),0)
    tree.write_text('\n'.join(lines)+'\n')
    checksum.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in files() if p!=checksum))
    archive=ROOT.parent/'Jasper-shaders-v1.4-OptiFine-Edition.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for directory in sorted({parent for p in files() for parent in p.relative_to(ROOT).parents if parent != Path('.')}):
            info=zipfile.ZipInfo(directory.as_posix()+'/',(2026,10,28,0,0,0))
            info.external_attr=(0o40755 << 16) | 0x10
            z.writestr(info,b'')
        for p in files():
            info=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),(2026,10,26,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            z.writestr(info,p.read_bytes(),compresslevel=9)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert 'shaders/final.fsh' in z.namelist()
        assert not any(n.startswith('Jasper-shaders/') for n in z.namelist())
        names=z.namelist();assert len(names)==len(set(names))
        print(f'{len(names)} files; {sum(z.getinfo(n).file_size for n in names)} source bytes; {archive.stat().st_size} ZIP bytes')
    print('SHA256 '+hashlib.sha256(archive.read_bytes()).hexdigest())
    print(archive)
if __name__=='__main__':main()
