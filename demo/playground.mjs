// Try the toolkit without installing it: search every skill, and test the real safety hooks.
//   node demo/playground.mjs        then open http://localhost:4327
// Commands you type are only checked by the guard. They are never run. Credit: MASHWOOD CREATIONS
import http from 'node:http'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.dirname(here), PORT = Number(process.env.PORT || 4327);
const read = (dir, kind) => fs.readdirSync(path.join(root, dir)).map((n) => { const f = kind === 'skill' ? path.join(root, dir, n, 'SKILL.md') : path.join(root, dir, n); const t = fs.readFileSync(f, 'utf8'); return { kind, name: n.replace(/\.md$/, ''), use: (t.match(/^description:\s*(.+)$/m) || [, ''])[1].replace(/^["']|["']$/g, '').replace('$ARGUMENTS', 'your request') }; });
const tools = [...read('skills', 'skill'), ...read('agents', 'agent'), ...read('commands', 'command')];
const hook = (file, input) => { const r = spawnSync(process.execPath, [path.join(root, 'scripts/hooks', file)], { input: JSON.stringify({ tool_input: input }), encoding: 'utf8' }); return r.stdout ? JSON.parse(r.stdout) : null; };
const guard = (command) => { const o = hook('guard-bash.js', { command })?.hookSpecificOutput; return o ? { verdict: o.permissionDecision, why: o.permissionDecisionReason } : { verdict: 'allow', why: 'Nothing risky found. It would run.' }; };
const scan = (text) => { const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'mash-')), 'config.js'); fs.writeFileSync(f, text); const o = hook('secret-scan.js', { file_path: f }); fs.rmSync(path.dirname(f), { recursive: true }); return o ? { verdict: 'deny', why: o.reason.replace(f, 'config.js') } : { verdict: 'allow', why: 'No secrets found.' }; };
const send = (r, code, type, body) => { r.writeHead(code, { 'content-type': type, 'x-content-type-options': 'nosniff' }); r.end(body); };
http.createServer((q, r) => {
  if (q.method === 'GET' && q.url === '/') return send(r, 200, 'text/html; charset=utf-8', fs.readFileSync(path.join(here, 'playground.html')));
  if (q.method === 'GET' && q.url === '/tools') return send(r, 200, 'application/json', JSON.stringify(tools));
  if (q.method === 'POST' && (q.url === '/guard' || q.url === '/scan')) { let b = ''; q.on('data', (d) => { b += d; if (b.length > 20000) q.destroy(); }); q.on('end', () => send(r, 200, 'application/json', JSON.stringify((q.url === '/guard' ? guard : scan)(b)))); return; }
  send(r, 404, 'text/plain', 'Not found');
}).listen(PORT, '127.0.0.1', () => console.log(`Playground: http://localhost:${PORT}`));
