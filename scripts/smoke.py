"""Exercise an LPK's own fully embedded service on a disposable Docker runner."""
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tarfile
import tempfile
import time


def run(*args, **kwargs):
    return subprocess.check_output(args, text=True, timeout=90, **kwargs).strip()


volume = 'bitbit-qa-' + secrets.token_hex(8)
image = volume + ':check'
host = 'bitbit.qa.heiyu.space'
admin = secrets.token_hex(32)


def start():
    global port
    # Only the variable name, never the secret, is in argv or the job log.
    run('docker', 'run', '-d', '--pull=never', '--name', volume, '--read-only',
        '-v', volume + ':/data', '-p', '127.0.0.1::8080', '-e', 'SQLITE_TMPDIR=/data',
        '-e', 'BITBIT_DOMAIN=' + host, '-e', 'BITBIT_SECURE_COOKIE=1',
        '-e', 'BITBIT_ADMIN_USER=admin', '-e', 'BITBIT_ADMIN_PASSWORD', image,
        env=dict(os.environ, BITBIT_ADMIN_PASSWORD=admin))
    port = int(run('docker', 'port', volume, '8080/tcp').rsplit(':', 1)[1])
    for _ in range(60):
        if subprocess.call(['docker', 'exec', volume, '/bitbit', 'healthcheck'], stderr=subprocess.DEVNULL) == 0:
            return
        time.sleep(0.5)
    raise RuntimeError('Service not ready')


def request(method, path, data=None, cookie='', expected=200):
    headers = {'Host': host, 'X-Bitbit': '1', 'Cookie': cookie}
    if isinstance(data, dict):
        headers['Content-Type'] = 'application/json'
        data = json.dumps(data).encode()
    conn = HTTPConnection('127.0.0.1', port, timeout=10)
    try:
        conn.request(method, '/api/' + path, data, headers)
        response = conn.getresponse()
        if response.status != expected:
            raise SystemExit(f'{method} {path}: expected {expected}, got {response.status}')
        if path == 'login':
            value = response.getheader('Set-Cookie')
            if not {'HttpOnly', 'Secure', 'SameSite=Strict'} <= set(value.split('; ')):
                raise SystemExit('Insecure session')
            return value.split(';')[0]
        return response.read()
    finally:
        conn.close()


with tempfile.TemporaryDirectory() as tmp:
    with tarfile.open(sys.argv[1]) as archive:
        images = [f for f in archive if f.name.removeprefix('./').startswith('images/')]
        archive.extractall(tmp, members=images, filter='data')
    run('skopeo', 'copy', f'oci:{tmp}/images:bitbit', 'docker-daemon:' + image)
    if run('docker', 'image', 'inspect', '-f', '{{.Os}}/{{.Architecture}} {{.Config.User}}', image) != 'linux/amd64 10001:10001':
        raise SystemExit('Unexpected image platform or user')
    run('docker', 'volume', 'create', volume)
    try:
        start()
        owner = request('POST', 'login', {'user': 'admin', 'secret': admin})
        member = {'user': 'member', 'secret': secrets.token_hex(32)}
        request('POST', 'users', member, owner)
        other = request('POST', 'login', member)
        path = 'file?path=hello.bin'
        payload = secrets.token_bytes(262145)
        request('PUT', path, payload, owner)
        request('GET', path, cookie=other, expected=404)
        run('docker', 'rm', '-f', volume)
        admin = secrets.token_hex(32)  # A new deployment value must not override existing users.
        start()
        if request('GET', path, cookie=owner) != payload:
            raise SystemExit('File changed after restart')
        request('GET', path, cookie=other, expected=404)
        print('LPK image OK: linux/amd64 10001:10001, heiyu.space, secure sessions, user isolation, '
              '262145 bytes identical after container replacement')
    finally:
        subprocess.run(['docker', 'rm', '-f', volume], stdout=subprocess.DEVNULL)
        run('docker', 'volume', 'rm', volume)
        run('docker', 'image', 'rm', image)
