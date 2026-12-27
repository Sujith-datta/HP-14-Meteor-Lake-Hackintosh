from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import test_efi
from tools import publish


class TestPublisher(unittest.TestCase):
    def setUp(self):
        fixture = test_efi.TestEFI()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.prepare()
        self.root = fixture.root
        self.src = fixture.review
        for name in publish.PROJECT:
            to = self.root / name
            to.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(publish.ROOT / name, to)

    def test_archive(self):
        archive = self.root/'test.zip'
        publish.export_zip(self.src, archive)
        with zipfile.ZipFile(archive) as z:
            self.assertIn('EFI/BOOT/BOOTx64.efi',z.namelist())
            self.assertNotIn(b'PRIVATE',z.read('EFI/OC/config.plist'))
            self.assertTrue(all(n.startswith('EFI/') for n in z.namelist()))
        with self.assertRaises(FileExistsError):
            publish.export_zip(self.src,archive)

    def test_isolated_upload(self):
        (self.root/'private-note.txt').write_text('PRIVATE')
        dest = publish.snapshot(self.root,self.src)
        self.assertFalse((dest/'private-note.txt').exists())
        self.assertFalse((dest/'review').exists())
        self.assertIn('26.7.5',(dest/'README.md').read_text(encoding='utf-8'))
        self.assertIn('[Included EFI]',(dest/'README.md').read_text(encoding='utf-8'))
        self.assertEqual(publish.run(dest,'git','status','--porcelain',capture=True),'')
        self.assertEqual(publish.run(dest,'git','rev-list','--count','HEAD',capture=True),'1')
        self.assertEqual(publish.run(dest,'git','remote',capture=True),'')
        with self.assertRaises(FileExistsError):
            publish.snapshot(self.root,self.src)

    @patch('tools.publish.run',side_effect=[None,'sha','sha','private'])
    def test_private_destination(self, runner):
        publish.upload(self.root,'test-user')
        cmd = runner.call_args_list[0].args
        self.assertIn('--private',cmd)
        self.assertIn('--push',cmd)
        self.assertIn('test-user/'+publish.NAME,cmd)
        self.assertNotIn('--public',cmd)

    @patch('tools.publish.run',side_effect=[None,'one','two','private'])
    def test_unverified_remote(self, runner):
        with self.assertRaises(ValueError):
            publish.upload(self.root,'test-user')

    @patch('tools.publish.run',side_effect=[None,'sha','sha','public'])
    def test_unexpected_visibility(self, runner):
        with self.assertRaises(ValueError):
            publish.upload(self.root,'test-user')

    def test_unexpected_file_stops_export(self):
        (self.src/'passwords.txt').write_text('PRIVATE')
        with self.assertRaises(ValueError):
            publish.snapshot(self.root,self.src)
        self.assertFalse((self.root/'upload').exists())
