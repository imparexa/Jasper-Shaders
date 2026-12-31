#!/usr/bin/env python3
"""Jasper's dependency-free, deterministic multi-platform pack builder (Python 3.9+).

Run python tools/build.py --release from the repository root to build all
three edition ZIPs in dist/ and refresh their packaged checksums.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {'iris', 'optifine', 'macos'}
SOURCE_SUFFIXES = {'.glsl', '.fsh', '.vsh', '.csh', '.gsh'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe_path(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '\\' in name or ':' in name or any(x in ('', '.', '..') for x in name.split('/')):
        raise ValueError('Unsafe path: ' + name)
    return name


def source_bytes(root, name):
    safe_path(name)
    p = root / name
    if p.is_symlink() or not p.resolve().is_relative_to(root.resolve()) or not p.is_file():
        raise ValueError('Missing or unsafe source: ' + name)
    return p.read_bytes()


def render(data, platform, preset_values=None):
    """Strip build directives, leaving selected GLSL bytes exactly as authored."""
    out = []; active = None; seen = set()
    for line in data.splitlines(keepends=True):
        if line.startswith(b'@@JASPER CASE '):
            names = set(line.decode('ascii').strip().split(' ', 2)[2].split(','))
            if not names or not names <= PLATFORMS or seen & names:
                raise ValueError('Invalid or overlapping template CASE')
            seen |= names
            active = platform in names
        elif line.rstrip(b'\r\n') == b'@@JASPER END':
            if active is None:
                raise ValueError('Unmatched template END')
            if platform not in seen:
                raise ValueError('Template CASE group omits platform: ' + platform)
            active = None; seen = set()
        elif line.startswith(b'@@JASPER'):
            raise ValueError('Unknown template directive')
        elif active is None or active:
            out.append(line)
    if active is not None:
        raise ValueError('Unterminated template CASE')
    rendered = b''.join(out)
    if b'{{JASPER:' in rendered:
        if preset_values is None:
            preset_values = json.loads((ROOT / 'config/shared-presets.json').read_text())
        def value(match):
            key = match[1].decode('ascii')
            if key not in preset_values: raise ValueError('Missing shared preset: ' + key)
            token = preset_values[key]
            if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*:[0-9A-Za-z_.+-]+', token):
                raise ValueError('Invalid shared preset token: ' + key)
            return token.encode('ascii')
        rendered = re.sub(rb'\{\{JASPER:([A-Za-z_0-9.]+)\}\}', value, rendered)
        if b'{{JASPER:' in rendered: raise ValueError('Malformed shared preset token')
    return rendered


def assemble(root, config):
    platform = config['platform']
    if platform not in PLATFORMS:
        raise ValueError('Unknown platform')
    expected = {'voxel_lighting': platform == 'iris', 'colored_handheld': platform != 'optifine', 'compute': platform == 'iris'}
    if config['capabilities'] != expected:
        raise ValueError('Capability contract differs from implemented platform')
    files = {}
    for p in sorted((root / 'shaders/shared').rglob('*')):
        if p.is_file():
            name = safe_path(p.relative_to(root / 'shaders/shared').as_posix())
            files[name] = source_bytes(root, p.relative_to(root).as_posix())
    for name, entry in config['files'].items():
        safe_path(name)
        if name in files:
            raise ValueError('Shared/platform output collision: ' + name)
        data = source_bytes(root, entry['source'])
        files[name] = render(data, platform, json.loads((root / 'config/shared-presets.json').read_text())) if entry['template'] else data
    # Iris 1.12 parses "patch" as a tessellation qualifier even in older GLSL.
    # Limit the local rename to the two affected libraries, preserving OptiFine.
    if platform in ('iris', 'macos'):
        for name in ('shaders/lib/ground_mist.glsl', 'shaders/lib/end_volumetrics.glsl'):
            if name in files:
                files[name] = re.sub(rb'\bpatch\b', b'patchWeight', files[name])
    return files


def uncomment(text):
    return re.sub(r'/\*.*?\*/|//[^\n]*', '', text, flags=re.S)


def validate(files, platform):
    errors = []; edges = {}; versions = set(); includes = 0
    def check(ok, message):
        if not ok: errors.append(message)
    check(len({p.casefold() for p in files}) == len(files), 'Case-insensitive filename collision')
    for name in files: safe_path(name)
    for name in ['shaders/shaders.properties', 'shaders/lib/settings.glsl', 'LICENCE']:
        check(name in files, 'Missing required file: ' + name)
    for dim in ['', 'world-1/', 'world1/']:
        for prog in ['gbuffers_terrain', 'gbuffers_water', 'shadow', 'final']:
            for ext in ['vsh', 'fsh']:
                name = 'shaders/' + dim + prog + '.' + ext
                check(name in files, 'Missing entry point: ' + name)
    for name, data in files.items():
        if not name.startswith('shaders/') or Path(name).suffix not in SOURCE_SUFFIXES:
            continue
        text = uncomment(data.decode('utf-8')); edges[name] = []
        check(b'@@JASPER' not in data, 'Unresolved build marker: ' + name)
        for inc in re.findall(r'^\s*#\s*include\s+["<]([^">]+)[">]', text, re.M):
            target = 'shaders/' + inc.lstrip('/') if inc.startswith('/') else (PurePosixPath(name).parent / inc).as_posix()
            safe_path(target); includes += 1
            check(target in files, name + ': missing include ' + target)
            edges[name].append(target)
        stack = []
        for directive in re.findall(r'^\s*#\s*(if|ifdef|ifndef|else|elif|endif)\b', text, re.M):
            if directive in ('if', 'ifdef', 'ifndef'): stack.append(False)
            elif directive == 'endif':
                if stack: stack.pop()
                else: errors.append('Unbalanced #endif: ' + name)
            elif not stack or stack[-1]: errors.append('Invalid conditional branch: ' + name)
            elif directive == 'else': stack[-1] = True
        check(not stack, 'Unclosed GLSL conditional: ' + name)
        found = re.findall(r'^\s*#version\s+(\d+)', text, re.M)
        versions.update(map(int, found))
        if '/lib/' not in name:
            check(bool(found), 'Entry point missing #version: ' + name)
            if name.endswith('.fsh'):
                check(name[:-4] + '.vsh' in files, 'Fragment missing vertex partner: ' + name)
        if platform != 'iris':
            check(not name.endswith('.csh'), 'Compute shader on unsupported platform: ' + name)
            check(not re.search(r'\b(?:imageStore|imageLoad|imageAtomic\w*|[ui]?image[123]D|buffer)\b', text), 'Image/SSBO feature on unsupported platform: ' + name)
            check(all(int(v) <= 330 for v in found), 'GLSL version above preserved platform ceiling: ' + name)
    visiting = set(); done = set()
    def visit(name):
        if name in visiting:
            errors.append('Include cycle: ' + name); return
        if name in done: return
        visiting.add(name)
        for dep in edges.get(name, []): visit(dep)
        visiting.remove(name); done.add(name)
    for name in edges: visit(name)
    props = files.get('shaders/shaders.properties', b'').decode('utf-8')
    for resource in re.findall(r'^\s*(?:customTexture\.[^=]+|texture\.[^=]+)\s*=\s*(\S+)', props, re.M):
        check('shaders/' + resource.lstrip('/') in files, 'Missing texture: ' + resource)
    for program in re.findall(r'^program\.([^=]+)\.enabled=', props, re.M):
        check(any('shaders/' + program + ext in files for ext in ('.csh', '.fsh', '.vsh')), 'Missing configured program: ' + program)
    lighting = files.get('shaders/lib/lighting.glsl', b'')
    if platform == 'iris':
        check(b'voxelLighting(' in lighting and 'iris.features.required=' in props and 'image.voxelMaterial=' in props, 'Iris voxel implementation missing')
        check(any(p.endswith('.csh') for p in files), 'Iris compute passes missing')
    else:
        check(not re.search(r'^\s*(?:iris\.features\.required|image\.)', props, re.M), 'Iris-only resource configuration leaked')
        check(b'voxelLighting(' not in lighting, 'Voxel lighting leaked into fallback')
        check(not any('/voxel_' in p for p in files if p.startswith('shaders/')), 'Voxel module leaked into fallback')
        if platform == 'macos':
            check(b'sourceColor(' in lighting and b'handColor' in lighting, 'Colored handheld implementation missing')
            check('profile.MACOS=' in props, 'Mac performance profile missing')
        else:
            check(b'sourceColor(' not in lighting, 'Colored handheld leaked into OptiFine')
    # Resolve option/profile references without interpreting GLSL numeric branches.
    shadertext = '\n'.join(uncomment(b.decode('utf-8')) for p,b in files.items() if p.startswith('shaders/') and Path(p).suffix in SOURCE_SUFFIXES)
    options = set(re.findall(r'^\s*#define\s+(\w+)', shadertext, re.M)) | set(re.findall(r'\bconst\s+(?:int|float|bool)\s+(\w+)\s*=', shadertext))
    settings_text = files.get('shaders/lib/settings.glsl', b'').decode('utf-8')
    allowed = {k: values.split() for k,values in re.findall(r'^\s*#define\s+(\w+)\s+\S+\s*//\s*\[([^\]]+)\]', settings_text, re.M)}
    allowed.update({k: values.split() for k,values in re.findall(r'const\s+(?:int|float|bool)\s+(\w+)\s*=\s*[^;]+;\s*//\s*\[([^\]]+)\]', settings_text)})
    for screen in re.findall(r'^screen(?:\.\w+)?=(.*)$', props, re.M):
        for token in screen.split():
            if not token.startswith(('[','<')) and token != '*':
                check(token in allowed, 'Unknown screen option: ' + token)
    profiles = {}
    for label, values in re.findall(r'^profile\.(\w+)=(.*)$', props, re.M):
        profiles[label] = values.split()
        for token in values.split():
            option = token.split(':')[0].lstrip('!')
            check(option in options, 'Unknown profile option ' + label + ': ' + option)
            if ':' in token and option in allowed:
                check(token.split(':', 1)[1] in allowed[option], 'Invalid profile value ' + label + ': ' + token)
    if errors: raise ValueError('\n'.join(errors))
    return {'file_count': len(files), 'shader_count': len(edges), 'include_references': includes, 'glsl_versions': sorted(versions), 'profiles': sorted(profiles), 'static_validation': 'passed', 'minecraft_tested': False}


def compare_baseline(root, platform, files):
    baseline = json.loads((root / 'tests/baseline' / (platform + '.json')).read_text())
    actual = {p: digest(b) for p,b in files.items()}
    return {'added': sorted(actual.keys() - baseline.keys()), 'removed': sorted(baseline.keys() - actual.keys()), 'changed': sorted(p for p in actual.keys() & baseline.keys() if actual[p] != baseline[p]), 'identical_files': sum(actual.get(p) == h for p,h in baseline.items())}


def zip_directories(files):
    """Explicit entries matter to loaders that probe a dimension via ZipFile.getEntry."""
    return sorted({str(parent) + '/' for name in files for parent in PurePosixPath(name).parents if str(parent) != '.'})


def validate_zip(path, files):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None or len(z.namelist()) != len(set(z.namelist())):
            raise ValueError('Corrupt or duplicate ZIP entry')
        expected_dirs = set(zip_directories(files))
        actual_dirs = {i.filename for i in z.infolist() if i.is_dir()}
        actual_files = {i.filename for i in z.infolist() if not i.is_dir()}
        if actual_dirs != expected_dirs:
            raise ValueError('Missing or unexpected explicit ZIP directory entries')
        if actual_files != set(files) or any(z.read(n) != b for n,b in files.items()):
            raise ValueError('ZIP round-trip failed')


def write_zip(path, files):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.jasper-', suffix='.zip', dir=path.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in zip_directories(files):
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = (0o40755 << 16) | 0x10
                z.writestr(info, b'')
            for name, data in sorted(files.items()):
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                z.writestr(info, data)
        validate_zip(temp, files)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant', choices=sorted(PLATFORMS), action='append')
    parser.add_argument('--check-baseline', action='store_true', help='Fail if any file differs from the uploaded originals')
    parser.add_argument('--release', action='store_true', help='Regenerate legacy SHA256SUMS for an edited release')
    args = parser.parse_args(argv)
    if args.release and args.check_baseline: parser.error('--release and --check-baseline are mutually exclusive')
    prepared = []
    for platform in args.variant or ['iris', 'optifine', 'macos']:
        config = json.loads((ROOT / 'config' / (platform + '.json')).read_text())
        if config['platform'] != platform: raise ValueError('Config/platform mismatch')
        if not re.fullmatch(r'[0-9][0-9A-Za-z._-]*', config['version']): raise ValueError('Invalid version')
        if not re.fullmatch(r'[A-Za-z0-9_-]+', config['edition']): raise ValueError('Invalid edition')
        files = assemble(ROOT, config)
        report = validate(files, platform)
        if args.release:
            files['SHA256SUMS'] = ''.join(digest(b) + '  ' + p + '\n' for p,b in sorted(files.items()) if p != 'SHA256SUMS').encode()
        delta = compare_baseline(ROOT, platform, files)
        if args.check_baseline and any(delta[k] for k in ('added', 'removed', 'changed')): raise ValueError(platform + ': baseline mismatch')
        report.update(platform=platform, version=config['version'], baseline=delta, sha256={p:digest(b) for p,b in files.items()})
        filename = 'Jasper-Shaders-v' + config['version'] + '-' + config['edition'] + '.zip'
        prepared.append((filename, files, report))
    # All variants pass static validation before any existing build is replaced.
    for filename, files, report in prepared:
        path = ROOT / 'dist' / filename
        write_zip(path, files)
        report['zip_sha256'] = digest(path.read_bytes())
        (ROOT / 'dist' / (report['platform'] + '-validation.json')).write_text(json.dumps(report, indent=2) + '\n')
        print(filename + ': ' + str(len(files)) + ' files; static validation passed; baseline changes=' + str(len(report['baseline']['changed'])))
    return 0

if __name__ == '__main__':
    try: raise SystemExit(main())
    except (ValueError, OSError, KeyError) as exc:
        print('BUILD FAILED: ' + str(exc)); raise SystemExit(1)
