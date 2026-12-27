// 一次最多跑 4 個，把 tests/test_*.js 全部跑完：node tools/run-tests.js
const fs = require('fs'), path = require('path'); const { spawn } = require('child_process');
const root = path.join(__dirname, '..'), list = fs.readdirSync(path.join(root, 'tests')).filter((f) => /^test_.*\.js$/.test(f)); let bad = 0;
const one = (f) => new Promise((done) => {
  const p = spawn(process.execPath, [path.join('tests', f)], { cwd: root, env: { ...process.env, NODE_PATH: [path.join(root, 'server', 'node_modules'), process.env.NODE_PATH].filter(Boolean).join(path.delimiter) } }); let out = '';
  const timer = setTimeout(() => { out += '\n超過 110 秒'; p.kill(); }, 110000);
  p.stdout.on('data', (d) => { out += d; }); p.stderr.on('data', (d) => { out += d; });
  p.on('close', (code) => { clearTimeout(timer); if (code !== 0) bad++; console.log(code === 0 ? 'OK  ' : 'FAIL', f); if (code !== 0) console.log(out.split('\n').slice(-12).join('\n')); done(); });
});
(async () => { await Promise.all([0, 1, 2, 3].map(async () => { while (list.length) await one(list.shift()); })); console.log(bad ? `${bad} 支失敗` : '全部通過'); process.exit(bad ? 1 : 0); })();
