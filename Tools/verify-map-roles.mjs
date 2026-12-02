import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

const [chromium, url, profile] = process.argv.slice(2);
const session = JSON.parse(await new Promise((resolve, reject) => {
  let input = '';
  process.stdin.setEncoding('utf8').on('data', chunk => { input += chunk; });
  process.stdin.on('end', () => resolve(input));
  process.stdin.on('error', reject);
}));
const browser = spawn(chromium, [
  '--headless', '--disable-gpu', '--no-first-run', '--remote-debugging-port=0',
  '--user-data-dir=' + profile, '--window-size=1440,860', 'about:blank',
], { stdio: 'ignore' });
let socket;

async function waitFor(read, label) {
  for (let attempt = 0; attempt < 60; attempt++) {
    const result = await read();
    if (result) return result;
    await delay(200);
  }
  throw new Error('Timed out waiting for ' + label);
}

try {
  const port = await waitFor(async () => {
    try {
      return (await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split('\n')[0];
    } catch (error) {
      if (error.code !== 'ENOENT') throw error;
    }
  }, 'Chromium');
  const [page] = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
  socket = new WebSocket(page.webSocketDebuggerUrl);
  await once(socket, 'open');
  let nextID = 0;
  const pending = new Map();
  socket.onmessage = ({ data }) => {
    const reply = JSON.parse(data);
    const handler = pending.get(reply.id);
    if (!handler) return;
    pending.delete(reply.id);
    if (reply.error) handler.reject(new Error(reply.error.message));
    else handler.resolve(reply.result);
  };
  function command(method, params) {
    return new Promise((resolve, reject) => {
      const id = ++nextID;
      pending.set(id, { resolve, reject });
      socket.send(JSON.stringify({ id, method, params }));
    });
  }
  async function evaluate(expression) {
    const result = await command('Runtime.evaluate', { expression, returnByValue: true });
    assert.equal(result.exceptionDetails, undefined, JSON.stringify(result.exceptionDetails));
    return result.result.value;
  }
  const cookie = await command('Network.setCookie', { ...session, url, httpOnly: true, sameSite: 'Strict' });
  assert.equal(cookie.success, true);
  await command('Page.navigate', { url });
  const mapObjects = "[...document.querySelectorAll('.c4-object')]";
  const system = mapObjects + ".find(node => node.getAttribute('aria-label') === 'Typed Map')";
  await waitFor(() => evaluate('Boolean(' + system + ')'), 'the System Context Map');
  await evaluate(system + ".dispatchEvent(new MouseEvent('dblclick', { bubbles: true }))");
  await waitFor(() => evaluate(mapObjects + ".some(node => node.getAttribute('aria-label') === 'Schedule')"),
    'the Containers Map');

  const roles = await evaluate('Object.fromEntries(' + mapObjects + `.map(node => [
    node.getAttribute('aria-label'), {
      symbol: node.querySelector('use').getAttribute('href'),
      role: node.getAttribute('aria-description'),
      faces: document.querySelector(node.querySelector('use').getAttribute('href')).innerHTML
    }
  ]))`);
  const expected = {
    Schedule: ['scheduler', 'Scheduler'], 'Sign-in': ['identityProvider', 'Identity provider'],
    Predictions: ['modelService', 'Inference service'], Events: ['eventStream', 'Event stream'],
    Secrets: ['secretStore', 'Secret store'], Search: ['searchIndex', 'Search index'],
  };
  const navigation = await evaluate("[...document.querySelectorAll('#navigator li')].map(item => item.textContent)");
  const rendered = new Set();
  for (const [name, [symbol, role]] of Object.entries(expected)) {
    assert.equal(roles[name]?.symbol, '#c4-shape-' + symbol, name);
    assert.equal(roles[name].role, role, name);
    assert.ok(navigation.some(item => item.includes(name) && item.includes(role)), name);
    assert.ok(roles[name].faces, name);
    rendered.add(roles[name].faces);
  }
  assert.equal(rendered.size, Object.keys(expected).length);
  async function selectObject(label) {
    await evaluate(mapObjects + ".find(node => node.getAttribute('aria-label') === " +
      JSON.stringify(label) + ").dispatchEvent(new MouseEvent('click', {bubbles:true}))");
    return waitFor(() => evaluate("document.querySelector('#inspector h2')?.textContent === " +
      JSON.stringify(label) + " && document.querySelector('#inspector').innerText"), label + ' Inspector');
  }
  const schedule = await selectObject('Schedule');
  assert.match(schedule, /Owned elements[\s\S]*answer/);
  assert.match(schedule, /Outgoing dependencies[\s\S]*Events/);
  assert.match(schedule, /Sources\/Core\/Fixture.swift/);
  const missing = await selectObject('Sign-in');
  assert.match(missing, /Implementation entry unresolved/);
  assert.doesNotMatch(missing, /Fixture.swift/);
  await selectObject('Schedule');
  await evaluate("[...document.querySelectorAll('#inspector button')].find(item => item.textContent === 'answer').click()");
  await waitFor(() => evaluate("document.querySelector('#view-title').textContent !== 'Containers' && document.body.innerText.includes('answer')"), 'the recorded source declaration');
  console.log('Verified six role icons, owned declarations, outgoing dependencies, unresolved entries and source navigation in the bundled Explorer');
} finally {
  socket?.close();
  if (browser.exitCode === null && browser.signalCode === null) {
    browser.kill();
    await once(browser, 'exit');
  }
}
