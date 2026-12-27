"""Windows USB picker and opt-in private GitHub publishing. No administrator access."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import zipfile

if __package__:
    from . import efi
else:
    import efi

ROOT = efi.ROOT
NAME = 'HP-14-Meteor-Lake-Hackintosh'
PROJECT = (
    'README.md', 'CONTRIBUTING.md', '.gitignore', '.gitattributes', 'START-HERE.txt',
    'Prepare-EFI.cmd', 'Accept-Reviewed-EFI.cmd', 'Start-Here.cmd',
    'docs/REVIEW.md', 'docs/TESTING.md', 'docs/SOURCES.md', 'docs/INSTALL.md',
    'docs/RELEASE.md', 'tools/efi.py', 'tools/publish.py', 'tests/test_efi.py',
    'tests/test_publish.py', '.github/ISSUE_TEMPLATE/hardware.yml',
    '.github/workflows/checks.yml',
)


def candidates():
    if os.name != 'nt':
        return []
    import ctypes
    system = ctypes.windll.kernel32
    mask = system.GetLogicalDrives()
    found = []
    for i in range(26):
        if mask & (1 << i):
            drive = chr(65 + i) + ':\\'
            if system.GetDriveTypeW(ctypes.c_wchar_p(drive)) == 2:
                src = Path(drive) / 'EFI'
                if (src / efi.CONFIG).is_file() and (src / 'BOOT').is_dir():
                    found.append(src)
    return found


def choose():
    drives = candidates()
    if len(drives) == 1:
        if input(f'Found {drives[0]}. Read this folder? [y/N] ').strip().lower() == 'y':
            return drives[0]
    from tkinter import Tk, filedialog
    app = Tk()
    app.withdraw()
    directory = filedialog.askdirectory(title='Choose the USB EFI folder with BOOT and OC')
    app.destroy()
    if not directory:
        raise SystemExit('Cancelled.')
    return Path(directory)


def review_folder(root):
    stage = root / 'review'
    if os.path.lexists(stage):
        efi.require(stage.is_dir() and not efi.linked(stage)
                    and (stage/'EFI').is_dir(), 'Move the old review folder away first.')
        print('Using the existing review copy. The USB will not be read again.')
    else:
        src = choose().resolve()
        if os.name == 'nt':
            efi.require(src.drive.lower() != root.drive.lower(),
                        'Extract the project to the PC, on a different drive from the pendrive.')
        efi.prepare(src, root)
    efi.audit(stage / 'EFI')
    print('Review the entire copy in', stage)
    print('Read docs/REVIEW.md. Check identifiers, binary files, Wi-Fi details and licences.')
    if os.name == 'nt':
        os.startfile(str(stage))
    return stage / 'EFI'


def export_zip(src, target):
    efi.audit(src)
    with zipfile.ZipFile(target, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for rel in efi.files(src, strict=True):
            archive.write(src / rel, (Path('EFI') / rel).as_posix())
    print('Local copy saved at', target)


def run(folder, *argv, capture=False):
    result = subprocess.run(argv, cwd=folder, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def snapshot(root, src):
    # Create a fresh history from a closed file list. Never push the user's old Git history.
    inventory = efi.audit(src)
    dest = root / 'upload'
    dest.mkdir()
    for name in PROJECT:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        efi.require(not efi.linked(root / name), 'Project file cannot be a link')
        shutil.copyfile(root / name, target)
    for rel in efi.files(src, strict=True):
        target = dest / 'EFI' / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, target)
    efi.require(efi.audit(dest / 'EFI') == inventory, 'The EFI changed during the copy.')
    (dest / 'COMPONENTS.md').write_text(inventory, encoding='utf-8')
    readme = dest / 'README.md'
    text = readme.read_text(encoding='utf-8')
    readme.write_text(text.replace('<!-- inventory -->',
        '[Included EFI](EFI/) · [Enabled components](COMPONENTS.md) · [USB boot steps](docs/INSTALL.md)'), encoding='utf-8')
    run(dest, 'git', 'init', '--template=', '-b', 'main')
    run(dest, 'git', 'add', '--', *PROJECT, 'COMPONENTS.md', 'EFI')
    actual = set(run(dest, 'git', '-c', 'core.quotePath=false', 'ls-files', '-z',
                     capture=True).rstrip('\x00').split('\x00'))
    expected = set(PROJECT) | {'COMPONENTS.md'} | {
        'EFI/' + p.as_posix() for p in efi.files(dest / 'EFI', strict=True)}
    efi.require(actual == expected, 'Git staging differs from the reviewed file list. No upload.')
    run(dest, 'git', '-c', 'user.name=EFI Project', '-c', 'user.email=efi-project@example.invalid',
        '-c', 'commit.gpgsign=false', 'commit', '-q', '-m',
        'Document HP 14 Meteor Lake boot and add reviewed OpenCore files')
    return dest


def github_user():
    for app in ('git', 'gh'):
        efi.require(shutil.which(app), f'Install {app} first. See START-HERE.txt.')
    efi.require(os.environ.get('GH_HOST','github.com') == 'github.com',
                'The launcher only supports github.com.')
    if subprocess.run(['gh','auth','status','--hostname','github.com'],
                      stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
        run(ROOT, 'gh','auth','login','--hostname','github.com','--web','--git-protocol','https')
    login = run(ROOT, 'gh','api','user','--jq','.login',capture=True)
    efi.require(re.fullmatch(r'[A-Za-z0-9-]+',login), 'Could not verify the GitHub account.')
    run(ROOT, 'gh', 'auth', 'setup-git', '--hostname', 'github.com')
    return login


def upload(dest, login):
    slug = login + '/' + NAME
    run(dest, 'gh','repo','create',slug,'--private','--source=.','--remote=origin',
        '--push','--description','HP 14 | Core Ultra 7 155H | macOS Tahoe 26.7.5 boot, no graphics acceleration')
    sha = run(dest, 'git', 'rev-parse','HEAD',capture=True)
    remote = run(dest, 'gh','api','repos/'+slug+'/commits/main','--jq','.sha',capture=True)
    visibility = run(dest, 'gh','api','repos/'+slug,'--jq','.visibility',capture=True)
    efi.require(sha == remote and visibility == 'private',
                'Remote verification failed. Inspect GitHub before trying again.')
    print('Verified private repository at https://github.com/' + slug)


def main():
    print('HP 14 / Intel Meteor Lake - copy and review a USB EFI')
    if (ROOT / 'EFI').exists():
        print('This project already contains an EFI. Use a fresh extraction for another import.')
        return
    src = review_folder(ROOT)
    print('Type ZIP to save a reviewed EFI locally, or GITHUB to publish privately.')
    action = input('Press Enter to stop after review. Your choice: ').strip().upper()
    if action not in ('ZIP','GITHUB'):
        return
    if input('Checked privacy and permission to share every file? Type REVIEWED to proceed: ').strip() != 'REVIEWED':
        return
    if action == 'ZIP':
        export_zip(src, ROOT / 'EFI-reviewed.zip')
        return
    efi.require(not os.path.lexists(ROOT/'upload'), 'An upload folder already exists. See START-HERE.txt.')
    login = github_user()
    print('New PRIVATE repository: https://github.com/' + login + '/' + NAME)
    print('Only reviewed EFI files, generated inventory and the listed project files will be committed.')
    if input('Type UPLOAD to create and push this repository: ').strip() != 'UPLOAD':
        return
    dest = snapshot(ROOT, src)
    upload(dest,login)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, TypeError, OSError, ImportError, EOFError, subprocess.CalledProcessError) as err:
        sys.exit('Stopped: ' + str(err) + '\nCheck START-HERE.txt before retrying.')
