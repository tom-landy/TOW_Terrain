// Draws STL scenes to PNG.  node render.js jobs.json
// jobs: [{ out, w, h, scale, cam, at, fov, light, parts: [[file, x, y, z, colour], ...] }, ...]
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const jobs = JSON.parse(fs.readFileSync(process.argv[2]));
const page_ = `<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type="module">
import * as T from 'three';
import { STLLoader } from '/three/examples/jsm/loaders/STLLoader.js';
window.draw = async j => {
  const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  r.setPixelRatio(devicePixelRatio); r.setSize(j.w, j.h); document.body.replaceChildren(r.domElement);
  r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
  const s = new T.Scene(), at = new T.Vector3(...j.at), sun = new T.DirectionalLight(0xfff0d8, 3);
  s.background = new T.Color(0xe9e6e0);
  s.add(new T.HemisphereLight(0xffffff, 0x8a7a66, 1.5), sun, sun.target);
  sun.position.copy(at).add(new T.Vector3(...j.light)); sun.target.position.copy(at); sun.castShadow = true;
  sun.shadow.mapSize.set(8192, 8192);
  Object.assign(sun.shadow.camera, { left: -150, right: 150, top: 150, bottom: -150, far: 500 });
  sun.shadow.bias = -.0004; sun.shadow.normalBias = .1;
  const c = new T.PerspectiveCamera(j.fov, j.w / j.h, 1, 2000);
  c.up.set(0, 0, 1); c.position.set(...j.cam); c.lookAt(at);
  const floor = new T.Mesh(new T.PlaneGeometry(2000, 2000), new T.MeshStandardMaterial({ color: 0xcfcac0 }));
  floor.position.z = -.05; floor.receiveShadow = true; s.add(floor);
  for (const [f, x, y, z, colour] of j.parts) {
    const o = new T.Mesh(await new STLLoader().loadAsync('/file' + f), new T.MeshStandardMaterial({ color: colour, roughness: .95 }));
    o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; s.add(o);
  }
  r.render(s, c);
};
document.title = 'ready';</script>`;
(async () => {
  const server = http.createServer((q, a) => {
    const u = decodeURIComponent(q.url);
    if (u === '/') return a.setHeader('content-type', 'text/html'), a.end(page_);
    const f = u.startsWith('/three/') ? path.join(__dirname, 'node_modules/three', u.slice(7)) : u.slice(5);
    a.setHeader('content-type', f.endsWith('js') ? 'text/javascript' : 'application/octet-stream');
    fs.createReadStream(f).on('error', () => a.writeHead(404).end()).pipe(a);
  }).listen(0, '127.0.0.1');
  await new Promise(r => server.on('listening', r));
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  try {
    for (const j of jobs) {
      const p = await b.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: j.scale });
      await p.goto(`http://127.0.0.1:${server.address().port}/`);
      await p.waitForFunction(() => document.title === 'ready');
      await p.evaluate(j => window.draw(j), j);
      await p.screenshot({ path: j.out });
      await p.close();
    }
  } finally { await b.close(); server.close(); }
})().catch(e => { console.error(e); process.exit(1); });
