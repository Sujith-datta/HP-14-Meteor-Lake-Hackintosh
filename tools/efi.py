"""Prepare a separate OpenCore EFI for review. Python 3.9+, standard library."""
import argparse
import os
from pathlib import Path
import plistlib
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'OC/config.plist'
# Only these OpenCore trees are eligible. Never copy a whole ESP or extra loaders.
TREES = {'acpi', 'drivers', 'kexts', 'tools', 'resources'}
PRIVATE = {
    'mlb', 'rom', 'systemuuid', 'systemserialnumber', 'boardserialnumber',
    'chassisserialnumber', 'boardsn', 'systemid', 'hardwareuuid', 'serialnumber',
    'systemsku', 'chassisassettag', 'boardassettag', 'assettag', 'systemserial',
    'firmwareserialnumber', 'hwmlb', 'hwrom', 'systemserialnumberdata',
    'passwordhash', 'passwordsalt', 'appleticket', 'appleid', 'prevlangkbduser',
    'networkssid', 'ssid', 'psk', 'wifiname', 'networkpassword', 'bssid', 'macaddress', 'ethernetaddress', 'wifiaddress',
    'systemuuiddata', 'systemuuidstring', 'computername', 'hostname',
    'username', 'owner', 'systemserialnumberstring', 'systemmacaddress',
}
BLOCK = {'.key', '.p12', '.pem', '.pfx', '.cer', '.crt', '.der', '.auth',
         '.log', '.zip', '.7z', '.rar', '.bak', '.old', '.dmp', '.nvram',
         '.img', '.dmg', '.iso', '.bat', '.cmd', '.exe', '.ps1', '.sh', '.py'}
GROUPS = [
    ('ACPI', 'Add', 'ACPI', 'Path'), ('Kernel', 'Add', 'Kexts', 'BundlePath'),
    ('UEFI', 'Drivers', 'Drivers', 'Path'), ('Misc', 'Tools', 'Tools', 'Path')
]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def linked(path):
    return path.is_symlink() or bool(getattr(path.lstat(), 'st_file_attributes', 0) & 0x400)


def relative_path(name):
    require(isinstance(name, str) and name, 'Empty component path')
    parts = name.replace('\\', '/').split('/')
    for part in parts:
        require(part and not part.startswith('.') and part[-1] not in '. '
                and not re.search(r'[<>:"|?*\x00-\x1f]', part)
                and not re.fullmatch(r'(?i)(con|aux|prn|nul|com\d|lpt\d)(\..*)?', part),
                'Unsafe or hidden path in EFI')
    return Path(*parts)


def read_plist(path):
    try:
        return plistlib.loads(path.read_bytes())
    except Exception as err:
        raise ValueError('Unreadable plist in ' + path.name) from err


def scrub(obj):
    if isinstance(obj, list):
        return [scrub(x) for x in obj]
    if not isinstance(obj, dict):
        return obj
    out = {}
    for key, val in obj.items():
        norm = re.sub('[^a-z0-9]', '', key.lower())
        if norm in PRIVATE or any(t in norm for t in ('password', 'passphrase', 'privatekey', 'wifipsk', 'accesstoken', 'secretkey')):
            if norm == 'enablepassword':
                require(val is False, 'Password-protected OpenCore. Keep this EFI private.')
            elif val is not None:
                val = type(val)()
        out[key] = scrub(val)
    return out


def check_config(cfg):
    require(isinstance(cfg, dict) and all(isinstance(cfg.get(k),dict) for k in
            ('ACPI','Kernel','UEFI','Misc','PlatformInfo')), 'Expected an OpenCore config.plist')
    security = cfg['Misc'].get('Security', {})
    require(isinstance(security,dict) and security.get('Vault','Optional') == 'Optional',
            'Vaulted configuration. Keep this EFI private. No changes made.')
    require(scrub(cfg) == cfg, 'Personal fields are still populated in config.plist')


def allowed(rel):
    p = rel.as_posix().lower()
    if p in ('boot/bootx64.efi', 'oc/opencore.efi', 'oc/config.plist'):
        return True
    if len(rel.parts) < 3 or rel.parts[0].lower() != 'oc':
        return False
    group = rel.parts[1].lower()
    if group not in TREES or rel.suffix.lower() in BLOCK:
        return False
    if group == 'kexts':
        return rel.parts[2].lower().endswith('.kext') and len(rel.parts) > 3
    if group == 'resources':
        return rel.suffix.lower() in {'.icns', '.png', '.wav', '.mp3', '.bin', '.lbl', '.l2x', '.hex', '.ttf', '.bmp', '.otf'}
    return len(rel.parts) == 3 and rel.suffix.lower() == ('.aml' if group == 'acpi' else '.efi')


def files(root, strict=False):
    require(not linked(root) and root.is_dir(), 'Choose a regular EFI folder')
    seen = set()
    def walk(d):
        for f in sorted(d.iterdir()):
            rel = f.relative_to(root)
            if not strict and (f.name.startswith('.') or
                    (len(rel.parts)==1 and f.name.lower() not in ('boot','oc')) or
                    (len(rel.parts)==2 and f.is_dir() and f.name.lower() not in TREES)):
                continue
            require(not linked(f), 'Link or junction found in EFI')
            relative_path(rel.as_posix())
            folded = rel.as_posix().casefold()
            require(folded not in seen, 'Duplicate names differing only by case')
            seen.add(folded)
            if f.is_dir():
                yield from walk(f)
            elif f.is_file() and allowed(rel):
                yield rel
            elif strict:
                raise ValueError('Unexpected file under EFI. Review the folder.')
    yield from walk(root)


def component_rows(efi, cfg):
    for section, key, group, field in GROUPS:
        entries = cfg[section].get(key, [])
        require(isinstance(entries,list), 'Invalid ' + section + '/' + key)
        for row in entries:
            if isinstance(row,str) and group == 'Drivers':
                row = {'Path':row, 'Enabled': True}
            require(isinstance(row,dict) and isinstance(row.get('Enabled'),bool),
                    'Invalid entry under ' + section + '/' + key)
            if not row['Enabled']:
                continue
            item = relative_path(row.get(field))
            path = efi / 'OC' / group / item
            version = '—'
            if group == 'Kexts':
                info = path / relative_path(row.get('PlistPath') or 'Contents/Info.plist')
                require(info.is_file(), 'Missing kext plist for ' + str(item))
                meta = read_plist(info)
                require(isinstance(meta,dict), 'Invalid kext metadata')
                version = str(meta.get('CFBundleShortVersionString') or meta.get('CFBundleVersion') or '—')
                if row.get('ExecutablePath'):
                    binary = path / relative_path(row['ExecutablePath'])
                    require(binary.is_file() and binary.stat().st_size, 'Missing kext executable for ' + str(item))
            else:
                require(path.is_file() and path.stat().st_size, 'Missing or empty ' + group + '/' + str(item))
            yield group, item.as_posix(), version


def audit(efi):
    for rel in files(efi, strict=True):
        if rel.suffix.lower() == '.plist' and rel.as_posix() != CONFIG:
            obj = read_plist(efi/rel)
            require(obj == scrub(obj), 'Possible private data in a companion plist. Review locally.')
    for name in ('BOOT/BOOTx64.efi','OC/OpenCore.efi', CONFIG):
        path = efi / name
        require(path.is_file() and path.stat().st_size, 'Missing or empty ' + name)
    cfg = read_plist(efi / CONFIG)
    check_config(cfg)
    rows = list(component_rows(efi, cfg))
    def safe(value):
        return re.sub(r'[^A-Za-z0-9_. /+()\-]', '_', value)
    header = ['# OpenCore components', '', 'Enabled entries in the reviewed configuration, in load order within each group. Kernel version filters may still apply. Versions come from bundle metadata.', '',
              '| Group | Path | Version |', '| --- | --- | --- |']
    return '\n'.join(header + [f'| {g} | `{safe(p)}` | {safe(v)} |' for g,p,v in rows]) + '\n'


def canonical(rel):
    # FAT volumes may report BOOTX64.EFI, while CI runs on a case-sensitive disk.
    for path in ('BOOT/BOOTx64.efi', 'OC/OpenCore.efi', CONFIG):
        if rel.as_posix().casefold() == path.casefold():
            return Path(path)
    for group in ('ACPI', 'Drivers', 'Kexts', 'Tools', 'Resources'):
        if rel.parts[1].casefold() == group.casefold():
            return Path('OC', group, *rel.parts[2:])
    raise ValueError('Unexpected OpenCore path')


def prepare(source, root=ROOT):
    require(not linked(source), 'Select the USB folder directly')
    src = source.resolve()
    require(src.is_dir(), 'Select the folder containing BOOT and OC')
    if (src / 'EFI').is_dir():
        src = src / 'EFI'
    require(not linked(src), 'Choose the EFI folder directly')
    require(any(p.name.casefold() == 'oc' for p in src.iterdir()),
            'Choose the EFI folder containing OC/config.plist')
    dst = root / 'review'
    require(not os.path.lexists(dst), 'Move the previous review folder elsewhere first.')
    require(src.resolve() != root and src.resolve() not in root.parents,
            'Extract this project outside the USB EFI folder.')
    with tempfile.TemporaryDirectory(dir=root, prefix='.prepare-') as tmp:
        stage = Path(tmp)
        efi = stage / 'EFI'
        for rel in files(src):
            target = efi / canonical(rel)
            target.parent.mkdir(parents=True, exist_ok=True)
            if target == efi / CONFIG:
                clean = scrub(read_plist(src / rel))
                check_config(clean)
                target.write_bytes(plistlib.dumps(clean, sort_keys=False))
            else:
                shutil.copyfile(src / rel, target)
        (stage / 'COMPONENTS.md').write_text(audit(efi),encoding='utf-8')
        stage.rename(dst)
    print('Prepared review/EFI and review/COMPONENTS.md. Read docs/REVIEW.md before sharing.')


def accept(root=ROOT):
    stage = root / 'review'
    require(stage.is_dir() and not linked(stage), 'Prepare the review copy first.')
    report = audit(stage / 'EFI')
    require(not any(os.path.lexists(root / f) for f in ('EFI','COMPONENTS.md')),
            'Existing project EFI or inventory. Refusing to overwrite.')
    (root / 'COMPONENTS.md').write_text(report, encoding='utf-8')
    try:
        (stage / 'EFI').rename(root / 'EFI')
    except OSError:
        (root / 'COMPONENTS.md').unlink()
        raise
    print('Moved the reviewed copy into the repository. No commit or upload was made.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', type=Path, metavar='EFI')
    mode.add_argument('--choose', action='store_true')
    mode.add_argument('--accept', action='store_true', help='Move reviewed files to project root')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.choose:
        from tkinter import Tk, filedialog
        window = Tk()
        window.withdraw()
        selected = filedialog.askdirectory(title='Choose the USB EFI folder containing BOOT and OC')
        window.destroy()
        if not selected:
            return
        args.prepare = Path(selected)
    if args.prepare:
        prepare(args.prepare)
    elif args.accept:
        accept()
    elif os.path.lexists(ROOT / 'EFI'):
        inventory = audit(ROOT / 'EFI')
        require((ROOT/'COMPONENTS.md').read_text(encoding='utf-8') == inventory, 'Inventory mismatch')
        print('EFI layout, selected privacy fields and enabled component paths passed.')
    else:
        require(not (ROOT/'COMPONENTS.md').exists(), 'Inventory without EFI')
        print('Documentation only. No EFI present for validation.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, ImportError, OverflowError) as err:
        raise SystemExit('Stopped: ' + str(err))
