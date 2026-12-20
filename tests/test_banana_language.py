# SPDX-License-Identifier: GPL-3.0-or-later
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

WRAPPER = Path(__file__).resolve().parents[1] / 'packaging/dragonscrown/dragonscrown/dcrt-banana'

def sfo(title):
    value = title.encode() + b'\0'
    return struct.pack('<4sIIII', b'\0PSF', 0x101, 36, 48, 1) + struct.pack('<HHIII', 0, 0x204, len(value), 12, 0) + b'TITLE_ID\0\0\0\0' + value.ljust(12, b'\0')

class BananaLanguageTests(unittest.TestCase):
    def launch(self, title=None, settings=None, language=None, external=False):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'banana').mkdir()
            w = p/'dcrt-banana'
            w.write_bytes(WRAPPER.read_bytes())
            loader = p/'banana/armhf-run.sh'
            loader.write_text('#!/bin/sh\nprintf "picked=<%s>\\n" "${DCRT_LANG-unset}"\nprintf "args=<%s>\\n" "$@"\n')
            loader.chmod(0o755)
            app0 = p/('external' if external else 'gamedata')
            (app0/'sce_sys').mkdir(parents=True)
            if title:
                (app0/'sce_sys/param.sfo').write_bytes(sfo(title))
            cfg = p/'settings.txt'
            if settings is not None:
                cfg.write_bytes(settings)
            save = p/'save-file'
            save.write_bytes(b'unchanged save')
            env = {k:v for k,v in os.environ.items() if k not in ('DCRT_LANG','DCRT_APP0')}
            if language is not None:
                env['DCRT_LANG'] = language
            if external:
                env['DCRT_APP0'] = str(app0)
            r = subprocess.run(['sh', str(w), '--run', 'gamedata/eboot.bin'], cwd=p, env=env, check=True, capture_output=True, text=True)
            self.assertEqual(save.read_bytes(), b'unchanged save')
            self.assertEqual(cfg.read_bytes() if cfg.exists() else None, settings)
            self.assertIn('args=<--run>\nargs=<gamedata/eboot.bin>', r.stdout)
            return r.stdout
    def test_asia_default_even_with_commented_line(self):
        self.assertIn('picked=<korean>', self.launch('PCSH00050', b'# language=chinese\r\nperformance=1\r\n'))
    def test_new_asia_install(self):
        self.assertIn('picked=<korean>', self.launch('PCSH00050'))
    def test_explicit_setting_passes_through(self):
        self.assertIn('picked=<unset>', self.launch('PCSH00050', b'language=chinese\r\n'))
    def test_explicit_env_takes_priority(self):
        self.assertIn('picked=<english>', self.launch('PCSH00050', language='english'))
    def test_empty_file_setting_does_not_disable_default(self):
        self.assertIn('picked=<korean>', self.launch('PCSH00050', b'language=\r\n'))
    def test_other_regions_and_missing_metadata_not_overridden(self):
        for title in (None, 'PCSE00019', 'PCSB00408'):
            self.assertIn('picked=<unset>', self.launch(title))
    def test_external_app0(self):
        self.assertIn('picked=<korean>', self.launch('PCSH00050', external=True))

if __name__ == '__main__':
    unittest.main()
