#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a game-data-free BananaOS package from verified runtime inputs."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import stat
import zipfile

UPSTREAM_SHA = 'c7bf14c4a1963290eded3b357b720972eb2fda7f4a10fbd14b5f527660f7bde9'
ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'packaging/dragonscrown'
GAME = 'dragonscrown/'
BIN = {'dcrt','dcrt-glibc2.28','dcrt-etc2-build','dcgl/dcgl-server'}
DATA = {'dcgl/libdcglshim.so','cover.png','screenshot.png','gameinfo.xml','port.json'}
BOOT = {
 'Dragons Crown.sh': PKG/'Dragons Crown.sh',
 GAME+'dcrt-banana': PKG/GAME/'dcrt-banana',
 GAME+'banana/armhf-run.sh': PKG/GAME/'banana/armhf-run.sh',
 GAME+'banana/run-dcgl64.sh': PKG/GAME/'banana/run-dcgl64.sh',
}
LIB = re.compile(r'(?:ld-|lib)[A-Za-z0-9_.+-]+\.so(?:\.[A-Za-z0-9_.+-]+)*')
BASE = {'ld-linux-armhf.so.3','libc.so.6','libpthread.so.0','libSDL2-2.0.so.0','libfreetype.so.6','libasound.so.2'}


def armhf(data):
    return data[:6] == b'\x7fELF\x01\x01' and data[18:20] == b'\x28\x00'


def build(archive, libraries, notices, output):
    if sha256(archive.read_bytes()).hexdigest() != UPSTREAM_SHA:
        raise ValueError('upstream ZIP does not match the pinned v2.0.1 release')
    if output.exists():
        raise FileExistsError(output)
    additions = {name: (f.read_bytes(), 0o755) for name,f in BOOT.items()}
    checks = {}
    for line in (libraries/'SHA256SUMS').read_text().splitlines():
        h, name = line.split()
        if not LIB.fullmatch(name) or name in checks or not re.fullmatch(r'[0-9a-f]{64}',h):
            raise ValueError('untrusted ARM32 manifest entry')
        data = (libraries/name).read_bytes()
        if sha256(data).hexdigest() != h or not armhf(data):
            raise ValueError('invalid ARM32 library: '+name)
        additions[GAME+'banana/lib32/'+name]=(data,0o755)
        checks[name]=h
    if not BASE <= checks.keys():
        raise ValueError('incomplete ARM32 runtime')
    for f in sorted(notices.iterdir()):
        if f.is_file() and re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.+-]+\.txt',f.name):
            additions[GAME+'licenses/armhf/'+f.name]=(f.read_bytes(),0o644)
    if len([x for x in additions if x.startswith(GAME+'licenses/armhf/')]) < 2:
        raise ValueError('missing ARM32 source and license notices')
    additions[GAME+'BANANAOS.md']=((PKG/'BANANAOS.md').read_bytes(),0o644)
    additions[GAME+'banana/lib32/SHA256SUMS']=((libraries/'SHA256SUMS').read_bytes(),0o644)
    additions[GAME+'gamedata/README.txt']=(b'No game data ships in this package.\nUse your own compatible game files in this folder.\n',0o644)
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError('corrupted upstream ZIP')
        for n in z.namelist():
            if n.startswith(GAME):
                rel=n[len(GAME):]
                if rel in BIN|DATA or re.fullmatch(r'licenses/LICENSE\.[A-Za-z0-9_.+-]+\.txt',rel):
                    additions[n]=(z.read(n),0o755 if rel in BIN else 0o644)
    if not {GAME+n for n in BIN|DATA} <= additions.keys():
        raise ValueError('incomplete upstream ZIP')
    with zipfile.ZipFile(output, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for n,(data,mode) in sorted(additions.items()):
            i=zipfile.ZipInfo(n, (2026,12,19,0,0,0))
            i.external_attr=(stat.S_IFREG|mode)<<16
            i.create_system=3
            z.writestr(i,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        assert {n for n in z.namelist() if '/gamedata/' in n}=={GAME+'gamedata/README.txt'}
    print(f'{sha256(output.read_bytes()).hexdigest()}  {output.name}')


if __name__ == '__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('upstream_zip','armhf_libraries','armhf_notices','output'):
        p.add_argument(n,type=Path)
    build(*vars(p.parse_args()).values())

