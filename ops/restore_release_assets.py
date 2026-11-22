#!/usr/bin/env python3
"""Restore original BeforeStep files from free Release attachments, never LFS."""
import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.parse
import urllib.request
import zipfile

DEFAULT_MANIFEST = (
    'https://github.com/codezzzsleep/next-zenith-beforestep/releases/download/'
    'lfs-archive-20261122/lfs-release-manifest-v2.json'
)


def digest(path):
    result = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(4 * 1024 * 1024):
            result.update(block)
    return result.hexdigest()


def read_manifest(value):
    if value.startswith(('http://', 'https://')):
        if not value.startswith('https://github.com/codezzzsleep/next-zenith-beforestep/releases/download/'):
            raise ValueError('Manifest must come from the BeforeStep Release attachments')
        with urllib.request.urlopen(value, timeout=60) as response:
            return json.load(response)
    return json.loads(Path(value).read_text())


def destination(root, relative):
    value = Path(relative)
    if value.is_absolute() or '..' in value.parts:
        raise ValueError('Unsafe repository path: ' + relative)
    result = root.joinpath(value).resolve()
    if not result.is_relative_to(root):
        raise ValueError('Destination escapes the repository: ' + relative)
    return result


def is_pointer(path):
    if path.stat().st_size > 2048:
        return False
    return path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1\n')


def archive_path(location, cache, local_packages):
    name = location['assetName']
    if Path(name).name != name:
        raise ValueError('Unsafe attachment name')
    expected = location.get('archiveSha256')
    if local_packages:
        target = local_packages / name
        if not target.is_file():
            raise FileNotFoundError('Local archive missing: ' + name)
    else:
        url = location.get('url')
        prefix = 'https://github.com/codezzzsleep/next-zenith-beforestep/releases/download/'
        if not url or not url.startswith(prefix):
            raise ValueError('Asset URL is not a BeforeStep Release attachment')
        target = cache / name
        if not target.exists():
            cache.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(name + '.partial')
            print('Downloading Release attachment: ' + name, flush=True)
            try:
                with urllib.request.urlopen(url, timeout=120) as response, temporary.open('wb') as output:
                    while block := response.read(4 * 1024 * 1024):
                        output.write(block)
                if expected and digest(temporary) != expected:
                    raise ValueError('Downloaded archive SHA-256 differs: ' + name)
                os.replace(temporary, target)
            finally:
                if temporary.exists():
                    temporary.unlink()
    if expected and digest(target) != expected:
        raise ValueError('Archive SHA-256 differs: ' + name)
    return target


def restore_one(root, row, stream):
    target = destination(root, row['path'])
    if target.exists():
        if target.is_file() and digest(target) == row['sha256']:
            return 'already_present'
        if not target.is_file() or not is_pointer(target):
            raise ValueError('Existing modified file preserved: ' + row['path'])
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(prefix='.release-restore-', dir=target.parent)
    temporary = Path(temporary_name)
    observed = hashlib.sha256()
    count = 0
    try:
        with os.fdopen(handle, 'wb') as output:
            while block := stream.read(4 * 1024 * 1024):
                observed.update(block)
                count += len(block)
                output.write(block)
        if count != row['bytes'] or observed.hexdigest() != row['sha256']:
            raise ValueError('Original file SHA-256/size differs: ' + row['path'])
        os.replace(temporary, target)
        return 'restored'
    finally:
        if temporary.exists():
            temporary.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--manifest', default=DEFAULT_MANIFEST)
    parser.add_argument('--path', action='append', default=[], help='Restore this file or directory; repeat as needed')
    parser.add_argument('--core', action='store_true', help='Restore LFS entries from assets/manifest.json')
    parser.add_argument('--preset', choices=['quickstart'], help='Restore the resources used by the documented quickstart')
    parser.add_argument('--all-available', action='store_true', help='Restore all migrated files and report all pending files')
    parser.add_argument('--list', action='store_true', help='Print availability without downloading any archive')
    parser.add_argument('--cache', type=Path, default=Path.home() / '.cache' / 'beforestep-release-assets')
    parser.add_argument('--local-packages', type=Path, help='Use already-downloaded archives instead of network access')
    args = parser.parse_args(argv)
    root = args.root.resolve()
    manifest = read_manifest(args.manifest)
    if manifest.get('repository') != 'codezzzsleep/next-zenith-beforestep':
        raise ValueError('Manifest repository differs')
    if manifest.get('schema') != 1:
        raise ValueError('Unsupported manifest schema')
    rows = manifest['files']
    if len({row['path'] for row in rows}) != len(rows):
        raise ValueError('Manifest has duplicate file paths')
    wanted = set()
    if args.core:
        core = json.loads((root / 'assets/manifest.json').read_text())
        wanted.update(item['path'] for item in core['entries'])
    patterns = list(args.path)
    if args.preset == 'quickstart':
        patterns.extend(['site/*', 'assets/runtime-*.tar.gz', 'assets/candidates/595*/tex_mesh.glb', 'evidence/reviews/beforestep_r1/lux/original_b/*', 'evidence/web-assets/*'])
    if patterns or args.core:
        selected = [row for row in rows if row['path'] in wanted or any(fnmatch.fnmatchcase(row['path'], value) or row['path'].startswith(value.rstrip('/') + '/') for value in patterns)]
    elif args.all_available or args.list:
        selected = rows
    else:
        parser.error('Choose --core, --preset quickstart, --path, --all-available or --list')
    available = [row for row in selected if row.get('releaseLocation')]
    pending = [row['path'] for row in selected if not row.get('releaseLocation')]
    report = {'sourceCommit': manifest['sourceCommit'], 'selectedFiles': len(selected), 'availableFiles': len(available), 'pendingFiles': pending, 'restored': 0, 'alreadyPresent': 0, 'lfsRequests': 0}
    if args.list:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    by_archive = {}
    direct = []
    for row in available:
        location = row['releaseLocation']
        if location['kind'] in ('release_archive', 'prepared_archive'):
            by_archive.setdefault(location['assetName'], []).append(row)
        elif location['kind'] == 'existing_release_asset':
            direct.append(row)
        else:
            raise ValueError('Unsupported release location')
    for group in by_archive.values():
        remaining = []
        for row in group:
            target = destination(root, row['path'])
            if target.is_file() and digest(target) == row['sha256']:
                report['alreadyPresent'] += 1
            else:
                if target.exists() and (not target.is_file() or not is_pointer(target)):
                    raise ValueError('Existing modified file preserved: ' + row['path'])
                remaining.append(row)
        if not remaining:
            continue
        location = remaining[0]['releaseLocation']
        path = archive_path(location, args.cache, args.local_packages)
        with zipfile.ZipFile(path) as archive:
            for row in remaining:
                location = row['releaseLocation']
                if location['member'] != 'objects/' + row['sha256']:
                    raise ValueError('Archive member identity differs')
                with archive.open(location['member']) as stream:
                    result = restore_one(root, row, stream)
                report['restored' if result == 'restored' else 'alreadyPresent'] += 1
    for row in direct:
        target = destination(root, row['path'])
        if target.is_file() and digest(target) == row['sha256']:
            report['alreadyPresent'] += 1
            continue
        if target.exists() and (not target.is_file() or not is_pointer(target)):
            raise ValueError('Existing modified file preserved: ' + row['path'])
        url = row['releaseLocation']['url']
        if not url.startswith('https://github.com/codezzzsleep/next-zenith-beforestep/releases/download/'):
            raise ValueError('Unexpected direct attachment URL')
        with urllib.request.urlopen(url, timeout=120) as stream:
            result = restore_one(root, row, stream)
        report['restored' if result == 'restored' else 'alreadyPresent'] += 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if pending else 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        raise SystemExit(str(error))
