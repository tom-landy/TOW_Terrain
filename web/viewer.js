import * as T from 'three';
import FILLERS from './fillers.json';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const BASE = 25, FILES = 6, RANKS = 5, N = 84, GAP = 0.15;
const SAND = new T.Color(0xcfa873), STONE = new T.Color(0xd9d0bd);
const $ = id => document.getElementById(id);
const stage = $('stage');
const number = (r, f) => (r - 1) * FILES + (f - 1) % FILES + 1;    // files 7 and 8 repeat 1 and 2
const UNITS = { 20: [5, 4], 30: [6, 5], 40: [8, 5] };
const NAMES = { king: 'Fallen king', scarab: 'Scarab altar', scarab_right: 'Scarab altar (files 6 and 7)', grave: 'Grave stone',
  jackal: 'Jackal statue', coffins: 'Coffins', columns: 'Broken columns', beast: 'Beast skeleton', throne: 'Throne room' };
const CHOICES = [
  ['', 'No filler', 20], ['grave', 'Grave stone, 4 models', 20], ['scarab', 'Scarab altar, 4 models', 20],
  ['coffins', 'Coffins, 6 models', 20], ['king', 'Fallen king, 6 models', 20], ['jackal', 'Jackal statue, 4 models', 20],
  ['beast', 'Beast skeleton, 8 models', 30], ['columns', 'Broken columns, 8 models', 30],
  ['coffins+scarab_right', 'Coffins and scarab, 10 models', 40], ['king+scarab_right', 'Fallen king and scarab, 10 models', 40],
  ['jackal+scarab_right', 'Jackal and scarab, 8 models', 40], ['throne', 'Throne room, 12 models', 40],
];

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

function fillerGeometry(buf, info) {
  const [nv, nf] = new Uint32Array(buf, 0, 2);
  const f = new Uint32Array(buf, 8, nf * 3), q = new Uint16Array(buf, 8 + nf * 12, nv * 3);
  const p = new Float32Array(nv * 3);
  for (let i = 0; i < nv * 3; i++) p[i] = q[i] / 600;
  const stone = new Uint8Array(buf, 8 + nf * 12 + nv * 6, nv), col = new Float32Array(nv * 3), c = new T.Color();
  for (let i = 0; i < nv; i++) c.lerpColors(SAND, STONE, stone[i] / 255).toArray(col, i * 3);
  let g = new T.BufferGeometry();
  g.setAttribute('color', new T.BufferAttribute(col, 3));
  g.setAttribute('position', new T.BufferAttribute(p, 3));
  g.setIndex(new T.BufferAttribute(f, 1));
  g.translate(-info.files * BASE / 2, -info.ranks * BASE / 2, 0);
  g = g.toNonIndexed();                 // flat shading reads as cut stone
  g.computeVertexNormals();
  return g;
}

// What stands where for the chosen unit: bases still needed, and the fillers.
function plan() {
  const size = $('unit').value, [files, ranks] = UNITS[size];
  const fillers = $('filler').value ? $('filler').value.split('+') : [];
  const cells = [];
  for (let r = 1; r <= ranks; r++) for (let f = 1; f <= files; f++) {
    const by = fillers.find(n => {
      const i = FILLERS[n];
      return r >= i.rank && r < i.rank + i.ranks && f >= i.file && f < i.file + i.files;
    });
    cells.push({ r, f, n: number(r, f), by });
  }
  return { size, files, ranks, fillers, cells, bases: cells.filter(c => !c.by) };
}

const stlOf = n => `stl/bases/${$('sand').value}/base_${String(n).padStart(2, '0')}.stl`;

// Joins the needed bases into one STL, spaced out on edge ready to print.
async function makePlate(bases) {
  const need = [...new Set(bases.map(b => b.n))];
  const files = new Map(await Promise.all(need.map(async n => [n, await get(stlOf(n))])));
  const total = bases.reduce((s, b) => s + files.get(b.n).byteLength - 84, 0);
  const out = new Uint8Array(84 + total), view = new DataView(out.buffer);
  view.setUint32(80, total / 50, true);
  let at = 84;
  bases.forEach((b, k) => {
    const body = new Uint8Array(files.get(b.n), 84), start = at;
    out.set(body, at);
    at += body.length;
    const move = [(k % 8) * 15, Math.floor(k / 8) * 32];
    for (let t = start; t < at; t += 50) for (let c = 0; c < 3; c++) for (let a = 0; a < 2; a++) {
      const p = t + 12 + c * 12 + a * 4;
      view.setFloat32(p, view.getFloat32(p, true) + move[a], true);
    }
  });
  return new Blob([out], { type: 'model/stl' });
}

function drawMap(p) {
  const map = $('map');
  map.style.setProperty('--files', p.files);
  map.replaceChildren(...[...p.cells].reverse().sort((a, b) => b.r - a.r || a.f - b.f).map(c => {
    const e = document.createElement('span');
    e.textContent = c.n;
    if (c.by) { e.className = 'by'; e.title = NAMES[c.by]; }
    return e;
  }));
  const saved = p.cells.length - p.bases.length;
  $('count').textContent = saved
    ? `Unit of ${p.size}: ${p.bases.length} models, and the filler counts for ${saved}. The shaded numbers are the bases it replaces.`
    : `Unit of ${p.size}: ${p.bases.length} bases.`;
  $('plate').textContent = `Download these ${p.bases.length} bases as one plate`;
}

function setChoices() {
  const size = +$('unit').value, keep = $('filler').value;
  $('filler').replaceChildren(...CHOICES.filter(c => c[2] <= size).map(([v, t]) => new Option(t, v)));
  if ([...$('filler').options].some(o => o.value === keep)) $('filler').value = keep;
}

function setup(onChange) {
  setChoices();
  $('filler').value = 'coffins';
  const change = () => { drawMap(plan()); onChange(); };
  $('unit').addEventListener('change', () => { setChoices(); change(); });
  $('filler').addEventListener('change', change);
  $('sand').addEventListener('change', change);
  $('plate').addEventListener('click', async () => {
    const p = plan(), b = $('plate');
    b.disabled = true;
    b.textContent = 'Making the plate...';
    try {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(await makePlate(p.bases));
      a.download = `plate_${p.bases.length}_bases_${$('sand').value}_unit_of_${p.size}${p.fillers.length ? '_with_' + p.fillers.join('_') : ''}.stl`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      drawMap(plan());
    } catch (e) {
      b.textContent = 'That failed. Try again';
    }
    b.disabled = false;
  });
  drawMap(plan());
  $('planner').hidden = false;
}

async function start(on) {
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setPixelRatio(Math.min(devicePixelRatio, 2));
  r.shadowMap.enabled = true;
  const scene = new T.Scene();
  scene.add(new T.HemisphereLight(0xbcd0ea, 0x8a5c36, 1.6));
  const sun = new T.DirectionalLight(0xffe9cb, 3.3);
  sun.position.set(-125, 22, 78);
  const fill = new T.DirectionalLight(0xffe2c0, 0.9);
  fill.position.set(-60, -160, 50);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -170, right: 170, top: 170, bottom: -170, far: 480 });
  sun.shadow.normalBias = 0.25;
  scene.add(sun, fill);

  const cam = new T.PerspectiveCamera(32, 1, 5, 1500);
  cam.up.set(0, 0, 1);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.target.set(0, -4, 12);
  ctl.enablePan = false;
  ctl.enableZoom = false;               // the page must still scroll over the viewer
  ctl.maxPolarAngle = 1.45;
  r.domElement.style.touchAction = 'pan-y';

  const mat = carved => new T.MeshStandardMaterial(carved ? { vertexColors: true, roughness: 0.95 } : { color: SAND, roughness: 0.95 });
  const shapes = {}, carved = {};
  const sandOf = s => shapes[s] ||= get(`sand/${s}.bin`).then(b => ({ h: new Uint16Array(b), g: {} }));
  const baseShape = (s, n) => s.g[n] ||= baseGeometry(s.h.subarray((n - 1) * N * N, n * N * N));
  const fillerShape = n => carved[n] ||= get(`fillers/${n}.bin`).then(b => fillerGeometry(b, FILLERS[n]));

  let parts = [], picked = null, turn = 0, aimed = false;
  const draw = () => r.render(scene, cam);
  const place = () => {
    const s = 1 + $('spread').value / 100;
    for (const m of parts) m.position.set(m.userData.home[0] * s, m.userData.home[1] * s, 0);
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
    const w = stage.clientWidth, h = stage.clientHeight, wide = UNITS[$('unit').value][0];
    r.setSize(w, h);
    cam.aspect = w / h;
    const d = 262 * (0.4 + 0.1 * wide) * Math.max(1, 1.5 / cam.aspect) * (1 + $('spread').value / 125);
    const dir = cam.position.clone().sub(ctl.target);
    if (!aimed) dir.set(-0.42, -1, 0.62);
    aimed = true;
    cam.position.copy(ctl.target).add(dir.setLength(d));
    cam.updateProjectionMatrix();
    ctl.update();
    draw();
  };
  const show = async () => {
    const p = plan(), mine = ++turn, sand = await sandOf($('sand').value);
    const at = (f, k) => [(f - 1 + k[0] / 2 - p.files / 2) * BASE, (k[2] - 1 + k[1] / 2 - p.ranks / 2) * BASE];
    const next = p.bases.map(c => {
      const m = new T.Mesh(baseShape(sand, c.n), mat());
      m.userData = { name: `base ${c.n}`, url: stlOf(c.n), home: at(c.f, [1, 1, c.r]) };
      return m;
    });
    for (const n of p.fillers) {
      const i = FILLERS[n], m = new T.Mesh(await fillerShape(n), mat(true));
      m.userData = { name: NAMES[n], url: 'stl/' + i.stl, home: at(i.file, [i.files, i.ranks, i.rank]) };
      next.push(m);
    }
    if (mine !== turn) return;          // a newer choice was made while this one loaded
    pick(null);
    for (const m of parts) { scene.remove(m); m.material.dispose(); }
    parts = next;
    for (const m of parts) { m.castShadow = m.receiveShadow = true; scene.add(m); }
    place();
    document.documentElement.dataset.viewer = $('unit').value + $('filler').value + $('sand').value;
  };

  const ray = new T.Raycaster();
  let down;
  r.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  r.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const b = r.domElement.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), cam);
    const hit = ray.intersectObjects(parts)[0];
    pick(hit ? hit.object : null);
  });
  ctl.addEventListener('change', draw);
  $('spread').addEventListener('input', place);
  on.change = () => show().catch(e => console.warn(e));
  await show();
  stage.querySelector('img').remove();
  stage.prepend(r.domElement);
  for (const e of document.querySelectorAll('.view3d')) e.hidden = false;
  size();
  new ResizeObserver(size).observe(stage);
}

// Without WebGL the still picture stays, and choosing a unit still works.
const on = { change() {} };
setup(() => on.change());
start(on).catch(e => console.warn('3D view unavailable:', e));
