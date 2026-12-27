// Exercise the actual request scripts, not a second implementation of the policy.
// Only inspect template expressions as text; never load a deployed manifest or key.
import { execFileSync } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { Script } from 'node:vm';

function check(ok, message) {
  if (!ok) throw new Error(message); // Never include a header, secret or script in errors.
}

const lpk = process.argv[2];
const entries = lpk && execFileSync('tar', ['-tf', lpk], { encoding: 'utf8' }).split('\n');
function read(source, member) {
  if (!lpk) return readFileSync(new URL('../' + source, import.meta.url), 'utf8');
  const names = entries.filter(name => name === member || name === './' + member);
  check(names.length === 1, `Expected one ${member} in the LPK`);
  return execFileSync('tar', ['-xOf', lpk, names[0]], { encoding: 'utf8' });
}
const manifest = read('lzc-manifest.yml', 'manifest.yml');
const deploy = read('lzc-deploy-params.yml', 'deploy_params.yml');
const owner = deploy.match(/^  - id: owner_uid\n((?:    .*\n)+)/m)?.[1] || '';
check(/^    type: lzc_uid$/m.test(owner) && /^    optional: true$/m.test(owner) &&
      !owner.includes('default_value:'), 'Owner must be optional with no implicit selection');
check(manifest.includes(`      - 'BITBIT_LZC_OWNER={{ .U.owner_uid | default "" }}'\n`), 'Missing empty owner fallback');
const keyTemplate = '{{ stable_secret "bitbit-lzc-gateway" | sha256sum }}';
check(manifest.split(keyTemplate).length === 3 && manifest.includes(`      - BITBIT_LZC_GATEWAY_KEY=${keyTemplate}\n`),
      'Expected the same dedicated key in exactly two places');

// The packager preserves these literal blocks. Fail closed on a changed layout.
const app = manifest.split(/^services:/m)[0];
const routes = app.split(/^  injects:/m)[0];
check(routes.includes('    - location: /\n      backend: http://bitbit:8080/\n') &&
      routes.match(/\bbackend:/g)?.length === 1 && routes.includes('      use_backend_host: false\n'),
      'Review API identity forwarding before changing the Bitbit upstream');
const blocks = app.split(/^    - id: /m).slice(1);
check(blocks.map(b => b.split('\n')[0]).join(',') ===
      'bitbit-strip-identity,bitbit-api-identity,bitbit-strip-response-identity,bitbit-file-picker,lazycat-file-bridge',
      'Unexpected inject order');
const [strip, api, response, picker, bridge] = blocks;
const domainParam = "            domain: '{{ .S.AppDomain }}'\n";
check(!app.replace(keyTemplate, '').replaceAll(domainParam, '').includes('{{') &&
      !/\.dump\b|console\.|\.persist\b|\.flow\b|\.net\b|dump_http_headers_when_paths/.test(app) &&
      app.includes('      dump_http_headers_when_5xx: false\n') && !api.includes('ctx.proxy') &&
      api.includes(`            gatewayKey: '${keyTemplate}'\n`) && api.includes(domainParam) && bridge.includes(domainParam),
      'Identity must use request-only parameters, not user credentials, storage or logs');
check(!picker.includes('{{') && picker.includes('on: browser') && picker.includes('auth_required: true') &&
      picker.includes('lzc-file-chooser-inject.js') &&
      picker.includes('fileBridgeRoot: /__lazycat_file_bridge'), 'Missing browser picker');

function rule(block, phase, path, auth) {
  check(block.includes(`\n      on: ${phase}\n      auth_required: ${auth}\n      when: ["${path}*"]\n      do:\n`),
        'Unexpected gateway scope');
  const source = block.match(/^        - src: \|\n((?:            .*\n)+)/m)?.[1];
  check(source && !source.includes('{{') && block.match(/^        - src: /gm)?.length === 1,
        'Expected one literal gateway script');
  return { block, phase, path, auth, script: new Script(`(function () {\n${source}\n})()`) };
}
const rules = [rule(strip, 'request', '/', false), rule(api, 'request', '/api/', true),
               rule(response, 'response', '/api/', false), rule(bridge, 'request', '/__lazycat_file_bridge/', true)];
const domain = 'bitbit.qa.heiyu.space';
const origin = 'https://' + domain;
const gatewayKey = randomBytes(32).toString('hex');
const site = { 'Sec-Fetch-Site': 'same-origin' };
function run({ uid = 'member', host = domain, path = '/api/file', method = 'GET', headers = site,
               key = gatewayKey, phase = 'request' } = {}) {
  const values = new Map();
  const supplied = phase === 'request' ? { Cookie: 'bitbit=private', 'X-Bitbit': '1', ...headers } : headers;
  for (const [name, value] of Object.entries({ ...supplied, 'x-BITBIT-gateway': ['bad', 'bad'],
                                              'X-Bitbit-UID': ['admin', 'bad'] })) {
    values.set(name.toLowerCase(), [value].flat());
  }
  const getValues = name => values.get(name.toLowerCase()) || [];
  const get = name => getValues(name)[0];
  let proxy, status;
  const ctx = {
    safe_uid: uid, request: { host, path, method },
    headers: { get, getValues, del: name => values.delete(name.toLowerCase()),
               set: (name, value) => values.set(name.toLowerCase(), [value]) },
    response: { send: code => { status = code; } },
    proxy: { to: (target, opts) => { proxy = { target, ...opts }; } },
  };
  for (const rule of rules) {
    if (phase !== rule.phase || !path.startsWith(rule.path) || (rule.auth && !uid)) continue;
    ctx.params = rule.block === api ? { domain, gatewayKey: key } : rule.block === bridge ? { domain } : {};
    rule.script.runInNewContext({ ctx }, { timeout: 100 });
    if (proxy || status) break;
  }
  if (phase === 'request' && path.startsWith('/api/')) {
    check(get('Cookie') === supplied.Cookie && get('X-Bitbit') === supplied['X-Bitbit'], 'Manual session changed');
  }
  return { get, getValues, proxy, status };
}

for (const options of [{}, { uid: 'other', host: domain + ':443' },
                       { method: 'HEAD' }, { headers: { ...site, 'Sec-Fetch-Dest': 'image' } },
                       { method: 'POST', headers: { Origin: origin } },
                       { method: 'PUT', headers: { ...site, Origin: origin } }]) {
  const { get, getValues, proxy, status } = run(options);
  check(!proxy && !status && get('X-Bitbit-Gateway') === gatewayKey && get('X-Bitbit-Uid') === (options.uid || 'member') &&
        getValues('X-Bitbit-Uid').length === 1 && getValues('X-Bitbit-Gateway').length === 1, 'Wrong trusted identity');
}
for (const options of [
  { uid: '' }, { uid: null }, { uid: ' ' }, { uid: 'bad\r\nuid' }, { uid: 12 },
  { key: '' }, { key: gatewayKey.slice(1) }, { key: 'z'.repeat(64) }, { key: [gatewayKey] },
  { headers: {} }, { method: 'POST' }, { method: 'PUT' }, { host: domain + '.invalid' },
  { host: domain + ':8443' }, { headers: { Origin: 'null' } }, { headers: { Origin: 'http://' + domain } },
  { headers: { ...site, Origin: origin + '.invalid' } }, { headers: { Origin: [origin, origin] } },
  { headers: { Origin: origin, 'Sec-Fetch-Site': 'cross-site' } }, { headers: { 'Sec-Fetch-Site': 'same-site' } },
  { headers: { 'Sec-Fetch-Site': ['same-origin', 'cross-site'] } },
  { path: '/' }, { path: '/api' }, { path: '/api-v2/file' }, { path: '/health' },
  { path: '/__lazycat_file_bridge/shared/test', uid: '' },
]) {
  const { getValues, proxy, status } = run(options);
  check(!proxy && !status && !getValues('X-Bitbit-Gateway').length && !getValues('X-Bitbit-Uid').length,
        'Untrusted request must reach the normal login path without identity headers');
}
for (const uid of ['', 'member']) {
  const { get, getValues } = run({ uid, phase: 'response', headers: { 'Set-Cookie': 'bitbit=private' } });
  check(!getValues('X-Bitbit-Gateway').length && !getValues('X-Bitbit-Uid').length &&
        get('Set-Cookie') === 'bitbit=private', 'Unsafe API response');
}
for (const [options, expected] of [[{ headers: { Origin: origin + '.invalid' } }, 403],
                                   [{ method: 'POST' }, 405], [{ path: '/__lazycat_file_bridge/%2e%2e/a' }, 400]]) {
  const { status, proxy } = run({ path: '/__lazycat_file_bridge/shared/test', ...options });
  check(!proxy && status === expected, 'Invalid request reached the file service');
}
for (const method of ['GET', 'HEAD', 'PUT']) {
  const { get, proxy } = run({ method, path: '/__lazycat_file_bridge/shared/test', headers: {
    ...site, Owner: 'other', Cookie: 'bitbit=private; lazycat=session', Authorization: 'private', 'X-Bitbit': '1',
  } });
  check(proxy?.target === 'https://file.qa.heiyu.space' && proxy.path === '/files/home/shared/test' &&
        get('Owner') === 'other' && get('Cookie') === 'lazycat=session' && !get('Authorization') &&
        !get('X-Bitbit') && !get('X-Bitbit-Gateway') && !get('X-Bitbit-Uid'), 'Unsafe file bridge');
}
console.log('Gateway OK: optional owner, API identity, manual fallback, response cleanup and isolated file picker');
