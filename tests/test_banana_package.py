# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

spec=importlib.util.spec_from_file_location('packager',Path(__file__).resolve().parents[1]/'tools/make_banana_release.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class BananaPackageTests(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory()
        self.addCleanup(self.d.cleanup)
        p=Path(self.d.name)
        self.u=p/'upstream.zip'; self.l=p/'lib32'; self.n=p/'notices'; self.o=p/'out.zip'
        self.l.mkdir(); self.n.mkdir()
        for f in ('Package-sources.txt','Test.copyright.txt'):
            (self.n/f).write_text('license fixture')
        with zipfile.ZipFile(self.u,'w') as z:
            for n in m.BIN | m.DATA:
                z.writestr(m.GAME+n,b'fixture')
            z.writestr(m.GAME+'gamedata/irrelevant.bin',b'data fixture')
        self.save=m.UPSTREAM_SHA
        self.addCleanup(setattr,m,'UPSTREAM_SHA',self.save)
        m.UPSTREAM_SHA=hashlib.sha256(self.u.read_bytes()).hexdigest()
        self.header=b'\x7fELF\x01\x01'+bytes(12)+b'\x28\x00'
        for f in m.BASE:
            (self.l/f).write_bytes(self.header)
        self.s=self.l/'SHA256SUMS'
        self.s.write_text(''.join(hashlib.sha256(self.header).hexdigest()+'  '+n+'\n' for n in sorted(m.BASE)))

    def build(self):
        m.build(self.u,self.l,self.n,self.o)

    def test_data_excluded_and_scripts_executable(self):
        self.build()
        with zipfile.ZipFile(self.o) as z:
            self.assertIsNone(z.testzip())
            self.assertNotIn(m.GAME+'gamedata/irrelevant.bin',z.namelist())
            self.assertEqual((z.getinfo('Dragons Crown.sh').external_attr>>16)&0o777,0o755)

    def test_changed_library_rejected(self):
        (self.l/'libc.so.6').write_bytes(b'x')
        with self.assertRaises(ValueError):
            self.build()

    def test_bad_manifest_path_rejected(self):
        with self.s.open('a') as f:
            f.write(('0'*64)+'  ../libescape.so\n')
        with self.assertRaises(ValueError):
            self.build()

    def test_pin_rejects_wrong_upstream(self):
        m.UPSTREAM_SHA='0'*64
        with self.assertRaises(ValueError):
            self.build()


if __name__=='__main__':
    unittest.main()

