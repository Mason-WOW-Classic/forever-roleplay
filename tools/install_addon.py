"""Inspect or install ForeverRP using files only; never launch/control the game."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import shutil
import uuid

from provenance import ROOT, check_manifest, digest


def inspect_client(client):
    client = Path(client).resolve(strict=True)
    if not (client / 'Wow.exe').is_file():
        raise ValueError('Choose the Forever client folder containing Wow.exe')
    flavor = (client / '.flavor.info').read_text(encoding='utf-8-sig').splitlines()
    if not flavor or flavor[-1].strip() != 'wowf':
        raise ValueError('This is not a confirmed WoW Forever client (wowf)')
    with (client.parent / '.build.info').open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='|'))
    rows = [{key.split('!')[0]: value for key, value in row.items() if key} for row in rows]
    versions = {row.get('Version', '') for row in rows
                if row.get('Product') == 'wowf' and row.get('Active') == '1'}
    if len(versions) != 1:
        raise ValueError('Cannot identify one active Forever build; update/check Battle.net first')
    version = versions.pop()
    # Reviewed against the 1.60.1 API. Do not relabel a different API as supported.
    if not version.startswith('1.60.1.'):
        raise ValueError('This release supports Forever 1.60.1 (Interface 16001); review newer APIs first')
    target = (client / 'Interface' / 'AddOns' / 'ForeverRP').resolve()
    if not target.is_relative_to(client):
        raise ValueError('The AddOns destination resolves outside the selected client')
    return client, version, target


def install_files(target, sources, backup_root):
    """Back up replaced files, preserve unrelated files and roll back copy errors."""
    target, backup_root = Path(target), Path(backup_root)
    sources = list(sources)
    for relative, source in sources:
        if relative in {'', '.', '..'} or Path(relative).name != relative:
            raise ValueError('Only direct addon files may be installed')
        destination = target / relative
        if destination.is_symlink() or (destination.exists() and not destination.is_file()):
            raise ValueError('Refusing to replace a link or directory: ' + relative)
        if not Path(source).is_file():
            raise ValueError('Missing source: ' + relative)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:8]
    backup = backup_root / stamp
    existed = {name for name, _ in sources if (target / name).exists()}
    if existed:
        backup.mkdir(parents=True)
        for name in existed:
            shutil.copy2(target / name, backup / name)
    target.mkdir(parents=True, exist_ok=True)
    attempted = []
    try:
        for name, source in sources:
            attempted.append(name)
            shutil.copyfile(source, target / name)
            if digest((target / name).read_bytes()) != digest(Path(source).read_bytes()):
                raise OSError('Installed checksum mismatch: ' + name)
    except OSError:
        for name in attempted:
            if name in existed:
                shutil.copy2(backup / name, target / name)
            else:
                (target / name).unlink(missing_ok=True)
        raise
    return backup if existed else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', type=Path, required=True,
                        help='Forever client folder containing Wow.exe, usually World of Warcraft/_forever_')
    parser.add_argument('--install', action='store_true', help='Copy verified files; default is read-only inspection')
    args = parser.parse_args()
    try:
        client, version, target = inspect_client(args.client)
        print('Forever build:', version, '| Interface: 16001')
        print('Addon destination:', target)
        manifest = check_manifest()
        prefix = 'addon/ForeverRP/'
        sources = [(row['path'][len(prefix):], ROOT / row['path'])
                   for row in manifest['files'] if row['path'].startswith(prefix)]
        if not args.install:
            print('Inspection only. Add --install to copy the verified addon files.')
            return
        backup = install_files(target, sources, ROOT / 'dist' / 'install-backups')
        print('Installed and verified', len(sources), 'addon files')
        if backup:
            print('Previous managed files backed up to:', backup)
        print('The game was not launched or controlled. Reload/restart it yourself when ready.')
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
