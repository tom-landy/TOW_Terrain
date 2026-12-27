import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const BASE = 25, FILES = 6, RANKS = 5, N = 84, GAP = 0.15;
const $ = id => document.getElementById(id);
const stage = $('stage');
const underFiller = (r, f) => (r === 2 || r === 3) && f >= 2 && f <= 4;

const get = async u => {
  const r = await fetch(u);
  if (!r.ok) throw new Error(u + ' ' + r.status);
  return r.arrayBuffer();
};

// One closed solid from a grid of heights. Skirts keep their own normals so edges stay crisp.
function baseGeometry(h) {
  const at = i => GAP / 2 + (BASE - GAP) * i / (N - 1) - BASE / 2;
  const p = [], ix = [];
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) p.push(at(i), at(j), h[j * N + i] / 1000);
  for (let j = 0; j < N - 1; j++) for (let i = 0; i < N - 1; i++) {
    const a = j * N + i;
    ix.push(a, a + 1, a + N + 1, a, a + N + 1, a + N);
  }
  const ring = [];
  for (let i = 0; i < N; i++) ring.push([i, 0]);
  for (let j = 1; j < N; j++) ring.push([N - 1, j]);
  for (let i = N - 2; i >= 0; i--) ring.push([i, N - 1]);
  for (let j = N - 2; j >= 0; j--) ring.push([0, j]);
  for (let k = 0; k < ring.length - 1; k++) {
    const [a, b] = [ring[k], ring[k + 1]], n = p.length / 3;
    const za = h[a[1] * N + a[0]] / 1000, zb = h[b[1] * N + b[0]] / 1000;
    p.push(at(a[0]), at(a[1]), 0, at(b[0]), at(b[1]), 0, at(b[0]), at(b[1]), zb, at(a[0]), at(a[1]), za);
    ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  g.setIndex(ix);
  g.computeVertexNormals();
  return g;
}

function fillerGeometry(buf) {
  const [nv, nf] = new Uint32Array(buf, 0, 2);
  const f = new Uint32Array(buf, 8, nf * 3), q = new Uint16Array(buf, 8 + nf * 12, nv * 3);
  const p = new Float32Array(nv * 3);
  for (let i = 0; i < nv * 3; i++) p[i] = q[i] / 800;
  let g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(p, 3));
  g.setIndex(new T.BufferAttribute(f, 1));
  g.translate(-37.5, -25, 0);
  g = g.toNonIndexed();                 // flat shading reads as cut stone
  g.computeVertexNormals();
  return g;
}

async function start() {
  const [hb, fb] = await Promise.all([get('bases.bin'), get('filler.bin')]);
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.shadowMap.enabled = true;
  const scene = new T.Scene();
  scene.add(new T.HemisphereLight(0xbcd0ea, 0x8a5c36, 1.6));
  const sun = new T.DirectionalLight(0xffdfae, 3.4);
  sun.position.set(-125, 22, 78);
  const fill = new T.DirectionalLight(0xffe2c0, 0.9);
  fill.position.set(-60, -160, 50);
  scene.add(fill);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -130, right: 130, top: 130, bottom: -130, far: 400 });
  sun.shadow.normalBias = 0.25;
  scene.add(sun);

  const cam = new T.PerspectiveCamera(32, 1, 5, 1500);
  cam.up.set(0, 0, 1);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.target.set(0, -4, 14);
  ctl.enablePan = false;
  ctl.enableZoom = false;               // the page must still scroll over the viewer
  ctl.maxPolarAngle = 1.45;
  r.domElement.style.touchAction = 'pan-y';

  const mat = () => new T.MeshStandardMaterial({ color: 0xd9ae6c, roughness: 0.95 });
  const parts = [], heights = new Uint16Array(hb);
  for (let k = 0; k < RANKS * FILES; k++) {
    const rank = Math.floor(k / FILES) + 1, file = k % FILES + 1;
    const m = new T.Mesh(baseGeometry(heights.subarray(k * N * N, (k + 1) * N * N)), mat());
    m.userData = {
      name: `Rank ${rank}, file ${file}`, url: `stl/bases/base_rank${rank}_file${file}.stl`,
      under: underFiller(rank, file), home: [(file - 3.5) * BASE, (rank - 3) * BASE],
    };
    parts.push(m);
  }
  const filler = new T.Mesh(fillerGeometry(fb), mat());
  filler.userData = { name: 'Unit filler', url: 'stl/filler_75x50_fallen_king.stl', filler: true, home: [-12.5, -12.5] };
  parts.push(filler);
  for (const m of parts) { m.castShadow = m.receiveShadow = true; scene.add(m); }

  let picked = null;
  const draw = () => r.render(scene, cam);
  const layout = () => {
    const s = 1 + $('spread').value / 100, on = $('filler').checked;
    for (const m of parts) {
      const u = m.userData;
      m.position.set(u.home[0] * s, u.home[1] * s, 0);
      m.visible = u.filler ? on : !(on && u.under);
    }
    if (picked && !picked.visible) pick(null);
    size();
  };
  const pick = m => {
    if (picked) picked.material.emissive.set(0);
    picked = m;
    if (m) m.material.emissive.set(0x4a2408);
    $('hint').hidden = !!m;
    $('get').hidden = !m;
    if (m) { $('get').href = m.userData.url; $('get').textContent = `Download ${m.userData.name} (STL)`; }
    draw();
  };
  const size = () => {
    const w = stage.clientWidth, h = stage.clientHeight;
    r.setSize(w, h);
    cam.aspect = w / h;
    // keep the whole unit in frame on narrow screens
    const d = 262 * Math.max(1, 1.5 / cam.aspect) * (1 + $('spread').value / 125);
    const dir = cam.position.clone().sub(ctl.target);
    if (dir.length() < 1 || !size.done) dir.set(-0.42, -1, 0.62);
    size.done = true;
    cam.position.copy(ctl.target).add(dir.setLength(d));
    cam.updateProjectionMatrix();
    ctl.update();
    draw();
  };

  const ray = new T.Raycaster();
  let down;
  r.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  r.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const b = r.domElement.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), cam);
    const hit = ray.intersectObjects(parts.filter(m => m.visible))[0];
    pick(hit ? hit.object : null);
  });
  ctl.addEventListener('change', draw);
  $('spread').addEventListener('input', layout);
  $('filler').addEventListener('change', layout);
  new ResizeObserver(size).observe(stage);
  stage.querySelector('img').remove();
  stage.prepend(r.domElement);
  $('controls').hidden = false;
  layout();
  document.documentElement.dataset.viewer = 'ready';
}

// Without WebGL or the data files the still picture simply stays.
start().catch(e => console.warn('3D view unavailable:', e));
