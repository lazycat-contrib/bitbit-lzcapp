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
gateway_key = secrets.token_hex(32)


def start(owner_uid=''):
    global port
    # Never put secrets in argv or logs.
    run('docker', 'run', '-d', '--pull=never', '--name', volume, '--read-only',
        '-v', volume + ':/data', '-p', '127.0.0.1::8080', '-e', 'SQLITE_TMPDIR=/data',
        '-e', 'BITBIT_DOMAIN=' + host, '-e', 'BITBIT_SECURE_COOKIE=1',
        '-e', 'BITBIT_ADMIN_USER=admin', '-e', 'BITBIT_ADMIN_PASSWORD',
        '-e', 'BITBIT_LZC_OWNER', '-e', 'BITBIT_LZC_GATEWAY_KEY', image,
        env=dict(os.environ, BITBIT_ADMIN_PASSWORD=admin, BITBIT_LZC_GATEWAY_KEY=gateway_key,
                 BITBIT_LZC_OWNER=owner_uid))
    port = int(run('docker', 'port', volume, '8080/tcp').rsplit(':', 1)[1])
    for _ in range(60):
        if subprocess.call(['docker', 'exec', volume, '/bitbit', 'healthcheck'], stderr=subprocess.DEVNULL) == 0:
            return
        time.sleep(0.5)
    raise RuntimeError('Service not ready')


def request(method, path, data=None, cookie='', expected=(200,), uid=None, client='web'):
    headers = {'Host': host, 'X-Bitbit': '1', 'Cookie': cookie, 'X-Bitbit-Client': client}
    if uid is not None:
        headers.update({'X-Bitbit-Gateway': gateway_key, 'X-Bitbit-Uid': uid,
                        'Sec-Fetch-Site': 'same-origin', 'Origin': 'https://' + host})
    if isinstance(data, dict):
        headers['Content-Type'] = 'application/json'
        data = json.dumps(data).encode()
    conn = HTTPConnection('127.0.0.1', port, timeout=10)
    try:
        conn.request(method, '/api/' + path, data, headers)
        response = conn.getresponse()
        body = response.read()
        if (any(name.lower() in ('x-bitbit-gateway', 'x-bitbit-uid') or gateway_key in value
                for name, value in response.getheaders()) or gateway_key.encode() in body):
            raise SystemExit('Unexpected gateway credentials in HTTP response')
        if response.status not in expected:
            raise SystemExit(f'{method} {path}: expected {expected}, got {response.status}')
        if path in ('login', 'login/lazycat'):
            value = response.getheader('Set-Cookie')
            if response.status != 200:
                if value or 'token' in json.loads(body):
                    raise SystemExit('Rejected sign-in issued a session')
                return
            if not value or not {'HttpOnly', 'Secure', 'SameSite=Strict'} <= set(value.split('; ')):
                raise SystemExit('Insecure session')
            return value.split(';')[0]
        return body
    finally:
        conn.close()


def check_workspaces(session):
    catalog = json.loads(request('GET', 'plugins?target=desktop', cookie=session))
    options = {'entry': 'options', 'scope': 'user', 'schema': 1}
    expected = {'space.heiyu.bitbit.' + name: options if name != 'shared' else None
                for name in ('sync', 'file', 'shared')}
    if (catalog['version'] != 1 or len(catalog['items']) != len(expected)
            or {item['id']: item.get('options') for item in catalog['items']} != expected):
        raise SystemExit('Unexpected desktop plugin catalog or options')


def check_identities(owner_uid, member, path, payload):
    # Opting into the admin mapping must not link a second user implicitly.
    session = request('POST', 'login/lazycat', {}, uid=owner_uid)
    account = json.loads(request('GET', 'me', cookie=session, uid=owner_uid))
    if account['user'] != 'admin' or not account['admin'] or request('GET', path, cookie=session, uid=owner_uid) != payload:
        raise SystemExit('Selected account did not reach the original administrator drive')
    peer = 'other-uid'
    request('GET', 'me', cookie=session, uid=peer, expected=(401,))
    manual = request('POST', 'login', member, uid=peer)
    request('POST', 'login/lazycat', {}, uid=peer, expected=(401,))
    request('POST', 'account/lazycat', {'enabled': True, 'secret': member['secret']}, manual, uid=peer)
    linked = request('POST', 'login/lazycat', {}, uid=peer)
    account = json.loads(request('GET', 'me', cookie=linked, uid=peer))
    if account['user'] != member['user'] or account['admin']:
        raise SystemExit('Personal binding reached the wrong account')
    request('GET', path, cookie=linked, uid=peer, expected=(404,))
    request('GET', 'me', cookie=linked, uid=owner_uid, expected=(401,))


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
        credentials = {'user': 'admin', 'secret': admin}
        request('POST', 'login', credentials, client='desktop/0.1.5', expected=(426,))
        owner = request('POST', 'login', credentials)
        check_workspaces(owner)
        member = {'user': 'member', 'secret': secrets.token_hex(32)}
        request('POST', 'users', member, owner)
        other = request('POST', 'login', member)
        path = 'file?path=hello.bin'
        payload = secrets.token_bytes(262145)
        request('PUT', path, payload, owner)
        request('GET', path, cookie=other, expected=(404,))
        run('docker', 'rm', '-f', volume)
        admin = secrets.token_hex(32)  # A new deployment value must not override existing users.
        start()
        if request('GET', path, cookie=owner) != payload:
            raise SystemExit('File changed after restart')
        request('GET', path, cookie=other, expected=(404,))
        # Even a trusted UID named exactly like the administrator is not an owner by default.
        request('POST', 'login/lazycat', {}, uid='admin', expected=(401,))
        run('docker', 'rm', '-f', volume)
        owner_uid = 'selected-uid'
        start(owner_uid)
        check_identities(owner_uid, member, path, payload)
        print('LPK image OK: linux/amd64 10001:10001, heiyu.space, secure sessions, no implicit owner, '
              'old client 426, 3 workspaces, 2 options, selected admin, opt-in member binding, switched UID isolation, '
              '262145 bytes identical after container replacement')
    finally:
        subprocess.run(['docker', 'rm', '-f', volume], stdout=subprocess.DEVNULL)
        run('docker', 'volume', 'rm', volume)
        run('docker', 'image', 'rm', image)
