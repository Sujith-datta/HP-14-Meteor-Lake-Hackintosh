"""Offline tests. All fixture binaries are dummy bytes, never boot files."""
from pathlib import Path
import plistlib
import tempfile
import unittest

from tools import efi


class TestEFI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.usb = Path(tmp.name) / 'USB'
        self.src = self.usb / 'EFI'
        self.root = Path(tmp.name) / 'project'
        self.root.mkdir()
        self.review = self.root / 'review' / 'EFI'
        self.cfg = {
            'PlatformInfo': {'Generic': {'MLB':'PRIVATE', 'SystemUUID':'PRIVATE',
                'SystemSerialNumber':'PRIVATE', 'ROM':b'abcdef','SystemProductName':'Fixture'},
                'SMBIOS': {'BoardSerialNumber':'PRIVATE'}},
            'NVRAM': {'Add': {'example': {'HW_MLB':b'PRIVATE','boot-args':'-v'}}},
            'ACPI': {'Add':[dict(Enabled=True,Path='Example.aml')]},
            'Kernel': {'Add':[dict(Enabled=True,BundlePath='Demo.kext',
                PlistPath='Contents/Info.plist',ExecutablePath='Contents/MacOS/Demo')]},
            'UEFI': {'Drivers':['Demo.efi',dict(Enabled=False,Path='Disabled.efi')]},
            'Misc': {'Tools':[dict(Enabled=True,Path='Tool.efi')],
                     'Security':{'EnablePassword':False, 'PasswordHash':b'PRIVATE','Vault':'Optional'}}}
        self.config = self.src / efi.CONFIG
        for file in ['BOOT/BOOTx64.efi','OC/OpenCore.efi','OC/ACPI/Example.aml',
                     'OC/Kexts/Demo.kext/Contents/MacOS/Demo','OC/Drivers/Demo.efi',
                     'OC/Tools/Tool.efi','OC/Resources/Audio/test.wav','Microsoft/Boot/other.efi',
                     'OC/secret.key','OC/config-old.plist','OC/Tools/error.log',
                     'OC/SysReport/info.txt','OC/Kexts/.DS_Store']:
            path = self.src / file
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(b'dummy')
        self.info = self.src/'OC/Kexts/Demo.kext/Contents/Info.plist'
        self.info.write_bytes(plistlib.dumps({'CFBundleVersion':'1.2.3'}))
        self.save()

    def save(self):
        self.config.write_bytes(plistlib.dumps(self.cfg,fmt=plistlib.FMT_BINARY))

    def prepare(self):
        efi.prepare(self.usb,self.root)

    def stopped(self):
        self.save()
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertEqual(list(self.root.iterdir()),[])

    def test_review_and_accept(self):
        snapshot = {p:p.read_bytes() for p in self.src.rglob('*') if p.is_file()}
        self.prepare()
        self.assertEqual(snapshot,{p:p.read_bytes() for p in self.src.rglob('*') if p.is_file()})
        clean = efi.read_plist(self.review/efi.CONFIG)
        self.assertNotIn('PRIVATE',repr(clean))
        self.assertEqual(clean['PlatformInfo']['Generic']['ROM'],b'')
        self.assertEqual(clean['PlatformInfo']['Generic']['SystemProductName'],'Fixture')
        self.assertEqual(clean['NVRAM']['Add']['example']['boot-args'],'-v')
        for rel in ('Microsoft','OC/secret.key','OC/config-old.plist','OC/Tools/error.log','OC/SysReport'):
            self.assertFalse((self.review/rel).exists())
        self.assertTrue((self.review/'OC/Resources/Audio/test.wav').exists())
        report = efi.audit(self.review)
        self.assertIn('1.2.3',report)
        self.assertNotIn('Disabled',report)
        with self.assertRaises(ValueError):
            self.prepare()
        efi.accept(self.root)
        self.assertEqual(efi.audit(self.root/'EFI'),report)
        self.assertEqual((self.root/'COMPONENTS.md').read_text(encoding='utf-8'),report)

    def test_missing_kext_executable(self):
        (self.src/'OC/Kexts/Demo.kext/Contents/MacOS/Demo').unlink()
        self.stopped()

    def test_uppercase_fat_names(self):
        (self.src/'BOOT/BOOTx64.efi').rename(self.src/'BOOT/BOOTX64.EFI')
        self.config.rename(self.src/'OC/CONFIG.PLIST')
        efi.prepare(self.src,self.root)
        self.assertTrue((self.review/'BOOT/BOOTx64.efi').is_file())
        self.assertTrue((self.review/efi.CONFIG).is_file())

    def test_wrong_folder(self):
        with self.assertRaises(ValueError):
            efi.prepare(self.src/'OC',self.root)
        self.assertFalse(self.review.exists())

    def test_missing_boot(self):
        (self.src/'BOOT/BOOTx64.efi').unlink()
        self.stopped()

    def test_protected(self):
        self.cfg['Misc']['Security']['EnablePassword'] = True
        self.stopped()

    def test_vault(self):
        self.cfg['Misc']['Security']['Vault'] = 'Secure'
        self.stopped()

    def test_escape_path(self):
        self.cfg['ACPI']['Add'][0]['Path'] = '../OpenCore.efi'
        self.stopped()

    def test_companion_private_fields(self):
        self.info.write_bytes(plistlib.dumps({'WiFi':{'Password':'PRIVATE'}}))
        self.stopped()

    def test_refuse_original(self):
        self.prepare()
        (self.review/efi.CONFIG).write_bytes(self.config.read_bytes())
        with self.assertRaises(ValueError):
            efi.accept(self.root)

    def test_symlink(self):
        try:
            (self.src/'OC/Drivers/Link.efi').symlink_to(self.config)
        except OSError:
            self.skipTest('No symlink permission')
        self.stopped()

    def test_no_overwrite(self):
        self.prepare()
        (self.root/'EFI').mkdir()
        with self.assertRaises(ValueError):
            efi.accept(self.root)
        self.assertTrue(self.review.is_dir())


if __name__ == '__main__':
    unittest.main()
