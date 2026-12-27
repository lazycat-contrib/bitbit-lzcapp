"""Prepare the single verified release layer. No registry credentials or source checkout."""
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.1.1'
SHA256 = '2f17926b8d21a334a0167689c2608e13e20de7cf5f46e446335ffa2d2e0040de'
BASE = f'bitbit-{VERSION}-linux-amd64'
URL = f'https://github.com/ca-x/bitbit-web/releases/download/v{VERSION}/{BASE}.tar.gz'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(archive, name):
    item = archive.getmember(name)
    require(item.isfile() and 0 < item.size <= 256 << 20, 'Unexpected member')
    return archive.extractfile(item).read()


def prepare(path):
    require(path.stat().st_size <= 256 << 20 and digest(path.read_bytes()) == SHA256,
            'Upstream archive SHA-256 mismatch')
    with tarfile.open(path, mode='r:gz') as bundle:
        build = dict(line.split('=', 1) for line in read(bundle, f'{BASE}/BUILD.txt').decode().splitlines())
        image = read(bundle, f'{BASE}/{BASE}.tar')
    with tarfile.open(fileobj=io.BytesIO(image), mode='r:') as docker:
        entry, = json.loads(read(docker, 'manifest.json'))
        layer, = entry['Layers']
        config = read(docker, entry['Config'])
        raw = read(docker, layer)
    require(build['version'] == VERSION and build['id'] == 'sha256:' + digest(config)
            and entry['RepoTags'] == [f'ghcr.io/ca-x/bitbit:{VERSION}'], 'Wrong image or build')
    meta = json.loads(config)
    runtime = meta['config']
    require((meta['os'], meta['architecture'], runtime['User']) == ('linux', 'amd64', '10001:10001')
            and runtime['Entrypoint'] == ['/bitbit'] and runtime['Cmd'] == ['serve'], 'Unexpected runtime')
    recipe = (ROOT / 'image/Dockerfile').read_text()
    for field in ('version', 'revision'):
        key = 'org.opencontainers.image.' + field
        require(f'{key}="{runtime["Labels"][key]}"' in recipe, 'Dockerfile metadata mismatch')
    if raw.startswith(b'\x1f\x8b'):
        raw = gzip.decompress(raw)
    require(meta['rootfs']['diff_ids'] == ['sha256:' + digest(raw)], 'Layer digest mismatch')
    # The release verifier checks the scratch filesystem. Pass it directly to
    # BuildKit rather than unpacking any upstream file into the checkout.
    (ROOT / 'image/rootfs.tar').write_bytes(raw)
    print(f'Verified Bitbit {VERSION}: archive {SHA256}, layer {digest(raw)}')


if __name__ == '__main__':
    require(re.search(rf'^version: {re.escape(VERSION)}$', (ROOT / 'package.yml').read_text(), re.M)
            and os.getenv('LAZYCAT_VERSION', VERSION) == VERSION, 'Pin the matching upstream version')
    if len(sys.argv) == 2:
        prepare(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'bundle'
            subprocess.run(['curl', '-qfsSL', '--proto', '=https', '--proto-redir', '=https',
                            '--max-filesize', str(256 << 20), '--retry', '3', '--max-time', '150',
                            '-o', str(target), URL], check=True)
            prepare(target)
