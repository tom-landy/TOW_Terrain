import * as T from 'three';
import FILLERS from './fillers.json';
import TRAYS from './trays.json';
import TOMB_KINGS from './army.json';
import WOOD_ELVES from './wood_elves.json';
import { mergeGeometries, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const BASE = 25, FILES = 6, RANKS = 5, N = 112, GAP = 0.15;
const RIM = new T.Color(0x4a3a2d);      // dark painted sides
const LINEAR = Float32Array.from({ length: 256 }, (_, i) => new T.Color().setRGB(i / 255, 0, 0, T.SRGBColorSpace).r);
const colours = (bytes, n) => Float32Array.from({ length: n * 3 }, (_, i) => LINEAR[bytes[i]]);
const $ = id => document.getElementById(id);
const stage = $('stage');
const number = (r, f) => (r - 1) * FILES + (f - 1) % FILES + 1;    // files 7 and 8 repeat 1 and 2
const UNITS = { 20: [5, 4], 30: [6, 5], 40: [8, 5] };
const NAMES = { king: 'Fallen king', scarab: 'Scarab altar', scarab_right: 'Scarab altar (files 6 and 7)', grave: 'Grave stone',
  jackal: 'Jackal statue', coffins: 'Coffins', columns: 'Broken columns', beast: 'Beast skeleton', throne: 'Throne room',
  hauled: 'Jackal on a sledge', kings_coffin: "King's coffin", cart: 'Treasure cart', crossroads: 'Crossroads', well: 'Village well',
  well_right: 'Village well (files 6 and 7)', cottage: 'Ruined cottage',
  kings_coffin_45: "King's coffin at 45°", cart_45: 'Treasure cart at 45°', hauled_45: 'Jackal on a sledge at 45°',
  well_turned: 'Village well, turned', crossroads_turned: 'Crossroads, turned', jackal_turned: 'Jackal statue, turned', grave_turned: 'Grave stone, turned',
  sphinx: 'Sphinx', cobra: 'Cobra statue', barge: 'River barge', graveyard: 'Village graveyard', scarecrow: 'Scarecrow and haystack',
  fountain: 'Town fountain', great_oak: 'Hollow oak', fallen_tree: 'Fallen tree', standing_stones: 'Standing stones',
  charcoal_hut: "Charcoal burner's hut", tree_14: 'Bare oak', tree_17: 'Tall pine', tree_20: 'Twisted tree', tree_21: 'Dead trunk',
  tree_25: 'Young pine', tree_29: 'Birches',
  falcon: 'Falcon statue', cat: 'Temple cat', giant_hand: 'Giant hand', embalmer: "Embalmer's table", chapel: 'Ruined chapel',
  camp: 'Abandoned camp', smithy: 'Smithy', barrels: 'Beer barrels', palm_14: 'Palm', obelisk_17: 'Small obelisk',
  fire_21: 'Fire bowl', coffin_25: 'Standing coffin', lamp_14: 'Lantern', apple_17: 'Apple tree', notice_21: 'Notice board',
  chimney_25: 'Lone chimney' };
// For each setting: the grounds to pick from, and [filler, label, smallest unit, models it replaces]
const THEMES = {
  desert: {
    grounds: [['mixed', 'Mixed sand'], ['straight', 'Straight ripples'], ['crescent', 'Curved ripples'], ['wide', 'Wide waves'], ['smooth', 'Smooth sand'],
      ['paving', 'Temple paving'], ['mud', 'Dried mud'], ['rock', 'Bare rock'], ['ruins', 'Fallen temple'], ['bones', 'Old bones']],
    first: ['coffins'],
    fillers: [
      ['', 'No filler', 20, 0], ['grave', 'Grave stone', 20, 4], ['grave_turned', 'Grave stone, turned', 20, 4], ['scarab', 'Scarab altar', 20, 4],
      ['jackal', 'Jackal statue', 20, 4], ['jackal_turned', 'Jackal statue, turned', 20, 4], ['cobra', 'Cobra statue', 20, 4],
      ['falcon', 'Falcon statue', 20, 4], ['cat', 'Temple cat', 20, 4], ['giant_hand', 'Giant hand', 20, 4], ['embalmer', "Embalmer's table", 20, 6],
      ['coffins', 'Coffins', 20, 6], ['king', 'Fallen king', 20, 6], ['sphinx', 'Sphinx', 30, 6],
      ['barge', 'River barge', 30, 8], ['beast', 'Beast skeleton', 30, 8], ['columns', 'Broken columns', 30, 8],
      ['jackal+scarab_right', 'Jackal and scarab', 40, 8], ['cobra+scarab_right', 'Cobra and scarab', 40, 8], ['sphinx+scarab_right', 'Sphinx and scarab', 40, 10],
      ['coffins+scarab_right', 'Coffins and scarab', 40, 10],
      ['king+scarab_right', 'Fallen king and scarab', 40, 10], ['falcon+scarab_right', 'Falcon and scarab', 40, 8], ['cat+scarab_right', 'Temple cat and scarab', 40, 8],
      ['giant_hand+scarab_right', 'Giant hand and scarab', 40, 8], ['embalmer+scarab_right', "Embalmer's table and scarab", 40, 10], ['throne', 'Throne room', 40, 12],
      ['palm_14+obelisk_17+fire_21', 'Palm, obelisk and fire bowl', 20, 3], ['palm_14+obelisk_17+fire_21+coffin_25', 'All four single pieces', 30, 4],
      ['palm_14', 'Palm only', 20, 1], ['obelisk_17', 'Small obelisk only', 20, 1], ['fire_21', 'Fire bowl only', 20, 1], ['coffin_25', 'Standing coffin only', 30, 1]],
  },
  empire: {
    grounds: [['track', 'Dirt track'], ['lane', 'Country lane'], ['meadow', 'Meadow'], ['field', 'Ploughed field'], ['farmyard', 'Farmyard'], ['stream', 'Stream crossing'], ['flags', 'Old stone road'], ['street', 'Town street'], ['burnt', 'Burnt village']],
    first: ['kings_coffin'],
    fillers: [
      ['', 'No filler', 20, 0], ['crossroads', 'Crossroads', 20, 4], ['crossroads_turned', 'Crossroads, turned', 20, 4],
      ['well', 'Village well', 20, 4], ['well_turned', 'Village well, turned', 20, 4],
      ['scarecrow', 'Scarecrow and haystack', 20, 4], ['fountain', 'Town fountain', 20, 4], ['smithy', 'Smithy', 20, 4], ['barrels', 'Beer barrels', 20, 4],
      ['graveyard', 'Village graveyard', 20, 6], ['chapel', 'Ruined chapel', 20, 6], ['camp', 'Abandoned camp', 20, 6],
      ['kings_coffin', "King's coffin", 20, 6], ['cart', 'Treasure cart', 20, 6], ['hauled', 'Jackal on a sledge', 30, 6],
      ['kings_coffin_45', "King's coffin at 45°", 30, 7], ['hauled_45', 'Jackal on a sledge at 45°', 30, 7],
      ['cart_45', 'Treasure cart at 45°', 30, 8], ['cottage', 'Ruined cottage', 30, 7], ['crossroads+well_right', 'Crossroads and well', 40, 8],
      ['smithy+well_right', 'Smithy and well', 40, 8],
      ['barrels+well_right', 'Beer barrels and well', 40, 8], ['chapel+well_right', 'Ruined chapel and well', 40, 10], ['camp+well_right', 'Abandoned camp and well', 40, 10],
      ['graveyard+well_right', 'Village graveyard and well', 40, 10],
      ['kings_coffin+well_right', "King's coffin and well", 40, 10], ['cart+well_right', 'Treasure cart and well', 40, 10],
      ['hauled+well_right', 'Jackal on a sledge and well', 40, 10], ['cottage+well_right', 'Ruined cottage and well', 40, 11],
      ['kings_coffin_45+well_right', "King's coffin at 45° and well", 40, 11], ['cart_45+well_right', 'Treasure cart at 45° and well', 40, 12],
      ['lamp_14+apple_17+notice_21', 'Lantern, apple tree and notice board', 20, 3], ['lamp_14+apple_17+notice_21+chimney_25', 'All four single pieces', 30, 4],
      ['lamp_14', 'Lantern only', 20, 1], ['apple_17', 'Apple tree only', 20, 1], ['notice_21', 'Notice board only', 20, 1], ['chimney_25', 'Lone chimney only', 30, 1]],
  },
  woods: {
    grounds: [['forest', 'Forest floor'], ['path', 'Forest path']],
    first: ['tree_14+tree_17+tree_21', 'tree_14+tree_17+tree_21+tree_25+tree_29', 'tree_14+tree_17+tree_21+tree_25+tree_29+tree_20'],
    fillers: [
      ['', 'No trees', 20, 0], ['tree_14+tree_17+tree_21', 'Three trees', 20, 3], ['tree_14+tree_17+tree_21+tree_25+tree_29', 'Five trees', 30, 5],
      ['tree_14+tree_17+tree_21+tree_25+tree_29+tree_20', 'Six trees', 40, 6],
      ['great_oak', 'Hollow oak', 20, 4], ['standing_stones', 'Standing stones', 20, 4], ['charcoal_hut', "Charcoal burner's hut", 20, 4],
      ['fallen_tree', 'Fallen tree', 20, 6], ['great_oak+tree_25+tree_29', 'Hollow oak and two trees', 30, 6],
      ['standing_stones+tree_25+tree_29', 'Standing stones and two trees', 30, 6], ['charcoal_hut+tree_25+tree_29', "Charcoal burner's hut and two trees", 30, 6],
      ['fallen_tree+tree_25+tree_29', 'Fallen tree and two trees', 30, 8],
      ['great_oak+tree_25+tree_29+tree_20', 'Hollow oak and three trees', 40, 7],
      ['tree_14', 'Bare oak only', 20, 1], ['tree_17', 'Tall pine only', 20, 1], ['tree_21', 'Dead trunk only', 20, 1],
      ['tree_25', 'Young pine only', 30, 1], ['tree_29', 'Birches only', 30, 1], ['tree_20', 'Twisted tree only', 40, 1]],
  },
};
const theme = () => document.querySelector('input[name=theme]:checked').value;

const get = async u => {
  const r = await fetch(u);
  if (!r.ok) throw new Error(u + ' ' + r.status);
  return r.arrayBuffer();
};

// One closed solid from a grid of heights. Skirts keep their own normals so edges stay crisp.
function baseGeometry(h, rgb) {
  const at = i => GAP / 2 + (BASE - GAP) * i / (N - 1) - BASE / 2;
  const p = [], ix = [], col = Array.from(colours(rgb, N * N));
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
    for (let q = 0; q < 4; q++) RIM.toArray(col, col.length);
    ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new T.Float32BufferAttribute(col, 3));
  g.setIndex(ix);
  g.computeVertexNormals();
  return g;
}

// A piece of the army display: a grid of heights with sides, centred
function pieceGeometry(buf, i) {
  const { nx, ny, w, d } = i, n = nx * ny, h = new Uint16Array(buf, i.at, n), rgb = colours(new Uint8Array(buf, i.at + n * 2, n * 3), n);
  const ring = [];
  for (let a = 0; a < nx; a++) ring.push(a);
  for (let b = 1; b < ny; b++) ring.push(b * nx + nx - 1);
  for (let a = nx - 2; a >= 0; a--) ring.push((ny - 1) * nx + a);
  for (let b = ny - 2; b >= 0; b--) ring.push(b * nx);
  const p = new Float32Array((n + ring.length * 2) * 3), col = new Float32Array(p.length), ix = new Uint32Array((nx - 1) * (ny - 1) * 6 + (ring.length - 1) * 6);
  const X = k => ((k % nx) / (nx - 1) - 0.5) * (w - 0.2) * SMALL, Y = k => (Math.floor(k / nx) / (ny - 1) - 0.5) * (d - 0.2) * SMALL, Z = k => h[k] / 1000 * SMALL;
  col.set(rgb);
  let q = 0;
  for (let k = 0; k < n; k++) p.set([X(k), Y(k), Z(k)], k * 3);
  for (let b = 0; b < ny - 1; b++) for (let a = 0; a < nx - 1; a++) {
    const k = b * nx + a;
    ix.set([k, k + 1, k + nx + 1, k, k + nx + 1, k + nx], q);
    q += 6;
  }
  ring.forEach((k, j) => {
    const at = n + j * 2;
    p.set([X(k), Y(k), 0, X(k), Y(k), Z(k)], at * 3);
    RIM.toArray(col, at * 3);
    RIM.toArray(col, at * 3 + 3);
    if (j < ring.length - 1) { ix.set([at, at + 2, at + 3, at, at + 3, at + 1], q); q += 6; }
  });
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(p, 3));
  g.setAttribute('color', new T.BufferAttribute(col, 3));
  g.setIndex(new T.BufferAttribute(ix, 1));
  g.computeVertexNormals();
  return g;
}

// Points, faces and colours as web/make_data.py writes them
function solid(buf, scale, dx, dy) {
  const [nv, nf] = new Uint32Array(buf, 0, 2), at = 8 + nf * 12;
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(Float32Array.from(new Uint16Array(buf, at, nv * 3), v => v / scale), 3));
  g.setAttribute('color', new T.BufferAttribute(colours(new Uint8Array(buf, at + nv * 6, nv * 3), nv), 3));
  g.setIndex(new T.BufferAttribute(new Uint32Array(buf, 8, nf * 3), 1));
  g.translate(-dx, -dy, 0);
  g.computeVertexNormals();
  return g;
}
const fillerGeometry = (buf, info) => solid(buf, 600, info.files * BASE / 2, info.ranks * BASE / 2);
const trayGeometry = (buf, tray) => toCreasedNormals(solid(buf, 250, tray.width / 2, tray.depth / 2), 0.9);      // smooth sand, crisp pockets

// The unit menu's skirmish choices, and what each tray is called
const TRAY_NAMES = { 10: 'Skirmish tray', spaced: 'Wide skirmish tray', 12: 'Skirmish tray for 12' };
const trayStl = (kind, sand) => `stl/tray/skirmish_tray_${kind === '10' ? '' : kind + '_'}${sand}.stl?v=3`;      // v goes up when the trays change, so nobody gets a saved old one
const trayKind = () => $('unit').value.split('_')[1];
const onTray = () => TRAYS[trayKind()];
// The army display has its own tab and shares the 3D view. It's drawn at 0.3 of its size so the same lights fit.
// Each one: its tab and address, its pieces, where its files are, and what to add to a link when the files change.
const ARMIES = {
  army: { pieces: TOMB_KINGS, v: '?v=2', title: 'Tomb Kings army display', alt: 'The whole army on its trays' },
  wood_elves: { pieces: WOOD_ELVES, v: '', title: 'Wood Elf army display', alt: 'The Wood Elf army on its trays in the forest' },
};
const TABS = ['units', ...Object.keys(ARMIES)];
const openTab = () => TABS.find(t => document.body.classList.contains('on-' + t)) || 'units';
const onArmy = () => openTab() !== 'units', SMALL = 0.3;

// What stands where for the chosen unit: bases still needed, and the fillers.
function plan() {
  if (onTray()) {
    const cells = onTray().spots.map(s => ({ ...s, n: number(s.r, s.f) }));
    return { size: trayKind(), files: onTray().files, ranks: onTray().ranks, fillers: [], cells, bases: cells };
  }
  const size = $('unit').value, [files, ranks] = UNITS[size];
  const fillers = $('filler').value ? $('filler').value.split('+') : [];
  const cells = [];
  for (let r = 1; r <= ranks; r++) for (let f = 1; f <= files; f++) {
    const by = fillers.find(n => {
      const i = FILLERS[n];
      return r >= i.rank && r < i.rank + i.ranks && f >= i.file && f < i.file + i.files
        && !(i.free || []).some(([a, b]) => f === i.file + a && r === i.rank + b);
    });
    cells.push({ r, f, n: number(r, f), by });
  }
  return { size, files, ranks, fillers, cells, bases: cells.filter(c => !c.by) };
}

const stlOf = (n, sand) => `stl/bases/${sand}/base_${String(n).padStart(2, '0')}.stl`;

// Joins the needed bases into one STL, spaced out on edge ready to print. With a tray, that goes flat in front of them.
async function makePlate(bases, sand, tray) {
  const need = [...new Set(bases.map(b => b.n))];
  const [flat, ...got] = await Promise.all([tray && get(trayStl(tray, sand)), ...need.map(n => get(stlOf(n, sand)))]);
  const files = new Map(need.map((n, i) => [n, got[i]]));
  const row = tray ? 12 : 8, back = tray ? (tray === 'spaced' ? 2 * TRAYS[tray].depth + 8 : TRAYS[tray].depth) + 21 : 0;
  const parts = bases.map((b, k) => [files.get(b.n), (k % row) * 15 + (tray ? 6 : 0), Math.floor(k / row) * 32 + back]);
  if (tray) parts.unshift([flat, 0, 0]);
  const total = parts.reduce((s, p) => s + p[0].byteLength - 84, 0);
  const out = new Uint8Array(84 + total), view = new DataView(out.buffer);
  view.setUint32(80, total / 50, true);
  let at = 84;
  for (const [file, ...move] of parts) {
    const start = at;
    out.set(new Uint8Array(file, 84), at);
    at += file.byteLength - 84;
    for (let t = start; t < at; t += 50) for (let c = 0; c < 3; c++) for (let a = 0; a < 2; a++) {
      const p = t + 12 + c * 12 + a * 4;
      view.setFloat32(p, view.getFloat32(p, true) + move[a], true);
    }
  }
  return new Blob([out], { type: 'model/stl' });
}
const traySet = (tray, sand) => makePlate(TRAYS[tray].spots.map(s => ({ n: number(s.r, s.f) })), sand, tray);
const traySetName = (tray, sand) => `skirmish_tray_${tray === '10' ? '' : tray + '_'}${sand}_with_${TRAYS[tray].spots.length}_bases.stl`;

function drawMap(p) {
  const map = $('map');
  map.style.setProperty('--files', p.files);
  const t = onTray();
  map.className = t ? 'tray' : '';
  map.style.aspectRatio = t ? `${t.width} / ${t.depth}` : '';
  map.replaceChildren(...[...p.cells].reverse().sort((a, b) => b.r - a.r || a.f - b.f).map(c => {
    const e = document.createElement('span');
    e.textContent = c.n;
    if (t) Object.assign(e.style, { width: `${2500 / t.width}%`, left: `${50 + (c.x - 12.5) / t.width * 100}%`, bottom: `${50 + (c.y - 12.5) / t.depth * 100}%` });
    if (c.by) { e.className = 'by'; e.title = NAMES[c.by]; }
    return e;
  }));
  const saved = p.cells.length - p.bases.length;
  $('count').textContent = t ? `${TRAY_NAMES[trayKind()]}: ${p.bases.length} models. Each row looks through the gaps in the row in front.` : saved
    ? `Unit of ${p.size}: ${p.bases.length} models, and the ${p.fillers.length > 1 ? 'fillers count' : 'filler counts'} for ${saved}. The shaded numbers are the bases ${p.fillers.length > 1 ? 'they replace' : 'it replaces'}.`
    : `Unit of ${p.size}: ${p.bases.length} bases.`;
  $('plate').textContent = t ? `Download the tray and its ${p.bases.length} bases` : `Download these ${p.bases.length} bases as one plate`;
}

const nameSpread = () => { $('spread-name').textContent = onArmy() ? 'Pull the trays apart' : onTray() ? 'Lift the bases out' : 'Spread out'; };

function setChoices() {
  $('filler').closest('label').hidden = onTray();
  nameSpread();
  const size = +$('unit').value || 30, keep = $('filler').options.length ? $('filler').value : null, t = THEMES[theme()];
  const fits = t.fillers.filter(c => c[2] <= size);
  $('filler').replaceChildren(...fits.map(([v, name, , n]) => new Option(n ? `${name}, ${n} model${n > 1 ? 's' : ''}` : name, v)));
  $('filler').value = fits.some(c => c[0] === keep) ? keep : t.first.filter(v => fits.some(c => c[0] === v)).pop();
}

// Empire fillers are cut for different grounds, so picking one also picks the bases it matches.
function matchGround() {
  const f = $('filler').value.split('+')[0];
  if (theme() === 'empire' && f) $('sand').value = FILLERS[f].style;
}

function setTheme() {
  const t = theme();
  $('sand').replaceChildren(...THEMES[t].grounds.map(([v, name]) => new Option(name, v)));
  setChoices();
  for (const e of document.querySelectorAll('[data-theme]')) e.hidden = e.dataset.theme !== t;
}

// The filler list further down the page.
function setFilters(show) {
  const cards = [...document.querySelectorAll('#cards li')], picks = ['f-from', 'f-unit', 'f-size'].map($);
  const apply = () => {
    const [from, unit, size] = picks.map(p => p.value);
    let n = 0;
    for (const c of cards) {
      const d = c.dataset;
      c.hidden = !((!from || d.from.split(' ').includes(from)) && (!unit || +d.min <= +unit) && (!size || d.models === size));
      n += !c.hidden;
    }
    $('found').textContent = n ? `Showing ${n} of ${cards.length}.` : 'No filler matches all three. Try a different size.';
    $('clear').hidden = !picks.some(p => p.value);
  };
  for (const p of picks) p.addEventListener('change', apply);
  $('clear').addEventListener('click', () => { for (const p of picks) p.value = ''; apply(); $('f-from').focus(); });
  for (const c of cards) c.querySelector('button').addEventListener('click', () => show(c.dataset));
  $('filters').hidden = false;
  for (const c of cards) c.querySelector('button').hidden = false;
  apply();
}

const toStage = () => stage.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });

function setup(onChange) {
  setTheme();
  const change = () => { drawMap(plan()); onChange(); };
  for (const e of document.querySelectorAll('input[name=theme]')) e.addEventListener('change', () => {
    setTheme();
    change();
    $('f-from').value = theme();
    $('f-from').dispatchEvent(new Event('change'));
  });
  setFilters(d => {
    document.querySelector(`input[name=theme][value=${d.from.split(' ')[0]}]`).checked = true;
    if (!(+$('unit').value >= +d.min)) $('unit').value = d.min;
    setTheme();
    $('filler').value = d.filler;
    matchGround();
    change();
    toStage();
  });
  $('unit').addEventListener('change', () => { setChoices(); change(); });
  $('filler').addEventListener('change', () => { matchGround(); change(); });
  $('sand').addEventListener('change', change);
  $('plate').addEventListener('click', async () => {
    const p = plan(), b = $('plate'), sand = $('sand').value, tray = onTray() && trayKind();
    b.disabled = true;
    b.textContent = 'Making the plate...';
    try {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(await (tray ? traySet(tray, sand) : makePlate(p.bases, sand)));
      a.download = tray ? traySetName(tray, sand) : `plate_${p.bases.length}_bases_${sand}_unit_of_${p.size}${p.fillers.length ? '_with_' + p.fillers.join('_') : ''}.stl`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      drawMap(plan());
    } catch (e) {
      b.textContent = 'That failed. Try again';
    }
    b.disabled = false;
  });
  // the skirmish tray takes bases 1 to 5 and 7 to 11
  const trayPicked = () => {
    $('t-get').href = trayStl($('t-kind').value, $('t-sand').value);
    $('t-plate').textContent = `Download the tray and its ${TRAYS[$('t-kind').value].spots.length} bases`;
  };
  $('t-kind').addEventListener('change', trayPicked);
  $('t-sand').addEventListener('change', trayPicked);
  $('t-sand').dispatchEvent(new Event('change'));
  $('t-show').hidden = false;
  $('t-show').addEventListener('click', () => {
    const sand = $('t-sand').value, t = Object.keys(THEMES).find(k => THEMES[k].grounds.some(g => g[0] === sand));
    document.querySelector(`input[name=theme][value=${t}]`).checked = true;
    $('unit').value = 'skirmish_' + $('t-kind').value;
    setTheme();
    $('sand').value = sand;
    change();
    toStage();
  });
  $('t-plate').hidden = false;
  $('t-plate').addEventListener('click', async () => {
    const b = $('t-plate'), sand = $('t-sand').value, tray = $('t-kind').value;
    b.disabled = true;
    b.textContent = 'Making the plate...';
    try {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(await traySet(tray, sand));
      a.download = traySetName(tray, sand);
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      trayPicked();
    } catch (e) {
      b.textContent = 'That failed. Try again';
    }
    b.disabled = false;
  });
  // The two tabs. The address says which one is open, so it can be linked to.
  const kept = { units: false, army: true };        // whether the figures are shown, kept for each tab
  const tab = first => {
    const was = openTab(), now = TABS.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'units', army = ARMIES[now];
    if (now === was && !first) return;
    if (!first) kept[was === 'units' ? was : 'army'] = $('people').checked;
    document.body.classList.toggle('army', !!army);
    for (const t of TABS) {
      document.body.classList.toggle('on-' + t, t === now);
      if (t === now) $('tab-' + t).setAttribute('aria-current', 'page');
      else $('tab-' + t).removeAttribute('aria-current');
    }
    $('people').checked = kept[army ? 'army' : 'units'];
    $('spread').value = 0;
    nameSpread();
    const still = stage.querySelector('img');
    if (still && (army || !first)) Object.assign(still, army ? { src: `preview/${now}.jpg`, alt: army.alt } : { src: 'preview/bases_with_filler.jpg', alt: 'A unit of 30 desert bases with the coffins filler in the middle' });
    document.title = army ? army.title : 'Tomb Kings bases and unit fillers';
    if (!first) { scrollTo(0, 0); onChange(); }
  };
  tab(true);
  addEventListener('hashchange', () => tab());
  drawMap(plan());
  $('planner').hidden = false;
}

async function start(on) {
  const r = new T.WebGLRenderer({ antialias: true, alpha: true });
  r.setClearColor(0, 0);
  r.setPixelRatio(Math.min(Math.max(devicePixelRatio, 2), 3));       // drawn at double size on an ordinary screen, so edges stay clean
  r.shadowMap.enabled = true;
  r.toneMapping = T.ACESFilmicToneMapping;
  r.toneMappingExposure = 1.05;
  const scene = new T.Scene();
  const light = (colour, strength, reach) => {
    const l = new T.DirectionalLight(colour, strength);
    l.castShadow = true;
    l.shadow.mapSize.setScalar(Math.min(reach, r.capabilities.maxTextureSize));
    Object.assign(l.shadow.camera, { left: -170, right: 170, top: 170, bottom: -170, near: 20, far: 620 });
    l.shadow.normalBias = 0.2;
    l.shadow.bias = -0.0004;
    scene.add(l);
    return l;
  };
  // A low warm sun and a blue sky. While the view moves the sky is a plain wash of light. When it stops,
  // it's drawn many times with the sun and sky light coming from slightly different places, and averaged.
  // That gives soft shadows, and dark corners where little sky gets in.
  const SUN = new T.Vector3(-105, -38, 62).setLength(300), SKY = 0xb4cdf5;
  const sun = light(0xffe6c4, 5.0, 4096), sky = light(SKY, 0, 1024);
  sun.position.copy(SUN);
  const hemi = new T.HemisphereLight(SKY, 0x6b4a30, 1.0);
  const rim = new T.DirectionalLight(0x9fc0ff, 0.9);
  rim.position.set(105, 160, 70);
  scene.add(hemi, rim);
  const table = new T.Mesh(new T.PlaneGeometry(900, 900), new T.ShadowMaterial({ opacity: 0.55, color: 0x050a14 }));
  table.position.z = -0.1;
  table.receiveShadow = true;
  scene.add(table);

  const cam = new T.PerspectiveCamera(32, 1, 2, 1500);
  cam.up.set(0, 0, 1);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.target.set(0, -4, 12);
  ctl.enablePan = false;
  ctl.enableZoom = false;               // the page must still scroll over the viewer, so zooming is done below
  ctl.touches.TWO = null;
  ctl.maxPolarAngle = 1.45;
  r.domElement.style.touchAction = 'pan-y';

  // Painted look: slight patches of light and dark, and a fine grain
  const grainy = m => {
    m.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;')
        .replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vAt;
float hash3(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float bumps(vec3 x) {
  vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(hash3(i), hash3(i + vec3(1,0,0)), f.x), mix(hash3(i + vec3(0,1,0)), hash3(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash3(i + vec3(0,0,1)), hash3(i + vec3(1,0,1)), f.x), mix(hash3(i + vec3(0,1,1)), hash3(i + vec3(1,1,1)), f.x), f.y), f.z);
}`).replace('#include <color_fragment>', `#include <color_fragment>
float patchy = bumps(vAt * .17) * .6 + bumps(vAt * .5) * .4;
diffuseColor.rgb *= mix(.76, 1.14, patchy) * mix(.84, 1.12, bumps(vAt * 5.));`);
    };
    return m;
  };
  const mat = () => grainy(new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.92 }));
  const shapes = {}, carved = {}, trays = {};
  const sandOf = s => shapes[s] ||= get(`sand/${s}.bin`).then(b => ({ h: new Uint16Array(b, 0, N * N * 30), rgb: new Uint8Array(b, N * N * 60), g: {} }));
  const baseShape = (s, n) => s.g[n] ||= baseGeometry(s.h.subarray((n - 1) * N * N, n * N * N), s.rgb.subarray((n - 1) * N * N * 3, n * N * N * 3));
  const trayShape = (k, s) => trays[k + s] ||= get(`trays/${k}_${s}.bin?v=3`).then(b => trayGeometry(b, TRAYS[k]));
  const armyShapes = {}, stands = {};
  // Riders, chariots and so on, for the bigger bases
  const standIns = async n => Object.fromEntries(await Promise.all([...new Set(ARMIES[n].pieces.flatMap(i => i.big.map(b => b[3])))].map(async k =>
    [k, stands[k] ||= solid(await get(`stands/${k}.bin`), 480, 50, 65).translate(0, 0, -1).scale(SMALL, SMALL, SMALL)])));
  const armyParts = n => armyShapes[n] ||= Promise.all([get(`${n}.bin${ARMIES[n].v}`), get('person_small.bin'), standIns(n)]).then(([b, m, big]) => ({
    big,
    ground: ARMIES[n].pieces.map(i => pieceGeometry(b, i)), man: solid(m, 600, 8, 5).scale(SMALL, SMALL, SMALL),
    trees: ARMIES[n].pieces.map(i => (i.trees || []).map(t => solid(b.slice(t.at, t.at + t.size), 600, 0, 0).scale(SMALL, SMALL, SMALL).translate(t.x * SMALL, t.y * SMALL, t.z * SMALL))),
  })).catch(e => { armyShapes[n] = null; throw e; });
  const fillerShape = n => carved[n] ||= get(`fillers/${n}.bin`).then(b => fillerGeometry(b, FILLERS[n]));

  // Plain 30 mm people, one to a base, for judging scale.
  const person = await get('person.bin').then(b => solid(b, 600, 8, 5));
  const grey = new T.MeshStandardMaterial({ color: 0x959ba4, roughness: 0.5 });
  let people = [], crowd = null;
    const populate = () => {
    for (const m of people) { scene.remove(m); if (m.isInstancedMesh) m.dispose(); }
    people = [];
    if (onArmy()) {                       // everyone in one go, because there are so many
      if (!$('people').checked || !crowd) return;
      const at = k => parts.flatMap(m => m.userData.piece[k].map(([x, y, z, what]) => [m.position.x + x * SMALL, m.position.y + y * SMALL, z * SMALL, what]));
      const big = at('big');
      for (const [shape, spots] of [[crowd.man, at('stands')], ...Object.entries(crowd.big).map(([k, g]) => [g, big.filter(b => b[3] === k)])]) {
        const m = new T.InstancedMesh(shape, grey, spots.length);
        spots.forEach(([x, y, z], i) => m.setMatrixAt(i, new T.Matrix4().makeTranslation(x, y, z)));
        m.castShadow = m.receiveShadow = true;
        scene.add(m);
        people.push(m);
      }
      return;
    }
    people = $('people').checked ? parts.filter(m => m.userData.stand).map(m => {
      const f = new T.Mesh(person, grey);
      f.position.set(m.position.x, m.position.y, m.position.z + m.userData.stand);
      f.castShadow = f.receiveShadow = true;
      scene.add(f);
      return f;
    }) : [];
  };

  let parts = [], picked = null, turn = 0, aimed = null, zoom = 1, far = 300, down, shownUnit;
  const home = new T.Vector3();

  // Averaging while the view is still
  const FRAMES = 48, still = matchMedia('(prefers-reduced-data: reduce)').matches ? 0 : FRAMES;
  const buffer = () => new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, depthBuffer: true });
  const one = buffer(), sum = new T.WebGLRenderTarget(1, 1, { type: T.FloatType, depthBuffer: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
  const averaging = r.extensions.has('EXT_color_buffer_float') && r.extensions.has('EXT_float_blend') && still;
  const quad = (fragmentShader, uniforms, options) => {
    const m = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms, fragmentShader, depthTest: false, depthWrite: false,
      vertexShader: 'varying vec2 at; void main() { at = uv; gl_Position = vec4(position.xy, 0., 1.); }', ...options }));
    m.frustumCulled = false;
    return m;
  };
  const adder = quad('varying vec2 at; uniform sampler2D map; void main() { gl_FragColor = texture2D(map, at); }', { map: { value: one.texture } },
    { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, toneMapped: false });
  const shower = quad(`varying vec2 at; uniform sampler2D map; uniform float n;
void main() {
  vec4 c = texture2D(map, at) / n;
  gl_FragColor = vec4(c.rgb / max(c.a, 1e-4), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * c.a, c.a);
}`, { map: { value: sum.texture }, n: { value: 1 } }, { blending: T.NoBlending });
  const flat = new T.Camera();
  const spread = (i, base) => { let f = 1, v = 0; for (i++; i; i = Math.floor(i / base)) { f /= base; v += f * (i % base); } return v; };      // evenly scattered numbers
  let count = 0, waiting = 0;
  const lightsAt = i => {
    if (i < 0) {                          // moving: one sun, plain sky
      sun.position.copy(SUN);
      sky.intensity = 0;
      sky.castShadow = false;
      hemi.intensity = 1.0;
      return;
    }
    const a = spread(i, 2) * 2 * Math.PI, d = Math.sqrt(spread(i, 3)) * 16;       // the sun as a small disc
    const side = new T.Vector3(0, 0, 1).cross(SUN).normalize(), up = SUN.clone().cross(side).normalize();
    sun.position.copy(SUN).addScaledVector(side, Math.cos(a) * d).addScaledVector(up, Math.sin(a) * d);
    const z = 0.3 + 0.7 * spread(i, 5), b = spread(i, 7) * 2 * Math.PI, k = Math.sqrt(1 - z * z);     // and any part of the sky
    sky.position.set(k * Math.cos(b), k * Math.sin(b), z).multiplyScalar(300);
    sky.intensity = 1.5;
    sky.castShadow = true;
    hemi.intensity = 0.25;
  };
  let began = 0, onScreen = true;
  new IntersectionObserver(e => { onScreen = e[e.length - 1].isIntersecting; if (onScreen && count < still) draw(); }).observe(stage);
  const settle = () => {
    if (!onScreen) return;
    if (!count) began = performance.now();
    const w = r.domElement.width, h = r.domElement.height;
    if (!count) {
      one.setSize(w, h);
      sum.setSize(w, h);
      r.setRenderTarget(sum);
      r.clear();
    }
    lightsAt(count);
    cam.setViewOffset(w, h, spread(count, 2) - 0.5, spread(count, 3) - 0.5, w, h);       // a different part of each pixel, for clean edges
    r.setRenderTarget(one);
    r.clear();
    r.render(scene, cam);
    cam.clearViewOffset();
    r.setRenderTarget(sum);
    r.autoClear = false;
    r.render(adder, flat);
    r.autoClear = true;
    r.setRenderTarget(null);
    count++;
    if (count >= 12) {                    // enough to look smooth
      shower.material.uniforms.n.value = count;
      r.render(shower, flat);
    }
    const slow = count >= 16 && performance.now() - began > 3000;        // good enough for a slow phone
    if (count < still && !slow) waiting = requestAnimationFrame(settle);
    else { count = still; document.documentElement.dataset.settled = 'yes'; }
  };
  const draw = () => {
    cancelAnimationFrame(waiting);
    clearTimeout(waiting);
    count = 0;
    delete document.documentElement.dataset.settled;
    lightsAt(-1);
    r.render(scene, cam);
    if (averaging) waiting = setTimeout(settle, 140);
  };
  const place = () => {
    if (onArmy()) {
      const s = 1 + $('spread').value / 150;
      for (const m of parts) m.position.set(m.userData.home[0] * s, m.userData.home[1] * s, 0);
      populate();
      return size();
    }
    const s = onTray() ? 1 : 1 + $('spread').value / 100;
    for (const m of parts) m.position.set(m.userData.home[0] * s, m.userData.home[1] * s, onTray() && m.userData.stand ? onTray().floor + $('spread').value * 0.5 : 0);
    populate();
    size();
  };
  const pick = m => {
    if (picked) picked.material.emissive.set(0);
    picked = m;
    if (m) m.material.emissive.set(0x4a2408);
    $('hint').hidden = !!m;
    $('get').hidden = !m;
    if (m) { $('get').href = m.userData.url; $('get').textContent = m.userData.label || `Download ${m.userData.name} (STL)`; }
    draw();
  };
  const size = () => {
    const w = stage.clientWidth, h = stage.clientHeight, wide = onArmy() ? 7 : onTray() ? { 10: 6.5, spaced: 8.4, 12: 7.4 }[trayKind()] : UNITS[$('unit').value][0];
    r.setSize(w, h);
    cam.aspect = w / h;
    const tall = !onArmy() && theme() === 'woods' && !onTray();       // leave room for the treetops
    const dir = cam.position.clone().sub(ctl.target);
    home.set(0, -4, openTab() === 'wood_elves' ? 9 : onArmy() ? 2 : tall ? 32 : 12);
    if (zoom === 1) ctl.target.copy(home);
    far = (tall ? 325 : 262) * (0.4 + 0.1 * wide) * Math.max(onArmy() ? 0.8 : 1, 1.5 / cam.aspect) * (1 + $('spread').value / (onArmy() ? 170 : onTray() ? 300 : 125));
    if (aimed !== onArmy()) dir.set(...(onArmy() ? [-0.32, -1, 0.78] : [-0.42, -1, 0.62]));
    aimed = onArmy();
    cam.position.copy(ctl.target).add(dir.setLength(far / zoom));
    cam.updateProjectionMatrix();
    ctl.update();
    draw();
  };

  // Zoom. 1 shows the whole unit. Zooming in keeps the point under the cursor or fingers where it is.
  const ray = new T.Raycaster();
  const under = (x, y) => {
    const b = r.domElement.getBoundingClientRect();
    ray.setFromCamera(new T.Vector2((x - b.left) / b.width * 2 - 1, 1 - (y - b.top) / b.height * 2), cam);
    return ray.intersectObjects(parts)[0];
  };
  const keepNear = () => {                // don't lose the unit off the edge of the view
    const box = new T.Box3();
    for (const m of parts) box.expandByObject(m);
    const move = box.clampPoint(ctl.target, new T.Vector3()).sub(ctl.target);
    ctl.target.add(move);
    cam.position.add(move);
  };
  const nearest = () => onArmy() ? 20 : 45;
  const zoomTo = (z, point) => {
    z = Math.min(Math.max(z, 1), far / nearest());
    if (z < 1.02) z = 1;
    const dir = cam.position.clone().sub(ctl.target);
    if (z > zoom && point) ctl.target.sub(point).multiplyScalar(zoom / z).add(point);
    if (z < zoom) ctl.target.lerp(home, 1 - (z - 1) / (zoom - 1));
    zoom = z;
    cam.position.copy(ctl.target).add(dir.setLength(far / z));
    if (z > 1) keepNear();
    ctl.enablePan = z > 1;
    $('zoom-out').disabled = $('zoom-fit').disabled = z === 1;
    $('zoom-in').disabled = z >= far / nearest() - 1e-6;
    ctl.update();
    draw();
  };
  const step = k => {
    if (k > 1 && picked && picked.userData.name !== 'the tray') {      // go to the piece that was clicked
      const c = new T.Box3().setFromObject(picked).getCenter(new T.Vector3()).sub(ctl.target);
      ctl.target.add(c);
      cam.position.add(c);
      return zoomTo(zoom * k);
    }
    const b = r.domElement.getBoundingClientRect(), hit = under(b.left + b.width / 2, b.top + b.height / 2);
    zoomTo(zoom * k, hit && hit.point);
  };
  $('zoom-in').addEventListener('click', () => step(1.5));
  $('zoom-out').addEventListener('click', () => step(1 / 1.5));
  $('zoom-fit').addEventListener('click', () => zoomTo(1));
  const zoomAt = (z, x, y) => { const hit = z > zoom && under(x, y); zoomTo(z, hit ? hit.point : null); };
  r.domElement.addEventListener('wheel', e => {                       // a trackpad pinch arrives as Ctrl + scroll
    if (!e.ctrlKey && !e.metaKey) return;
    e.preventDefault();
    const by = e.deltaY * (e.deltaMode ? 16 : 1);
    zoomAt(zoom * Math.exp(-Math.max(-60, Math.min(60, by)) * 0.006), e.clientX, e.clientY);
  }, { passive: false });
  let pinch = null;
  const fingers = t => ({ d: Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY), x: (t[0].clientX + t[1].clientX) / 2, y: (t[0].clientY + t[1].clientY) / 2 });
  r.domElement.addEventListener('touchstart', e => {
    if (e.touches.length !== 2) return;
    if (e.cancelable) e.preventDefault();
    pinch = fingers(e.touches);
    down = null;
  }, { passive: false });
  r.domElement.addEventListener('touchmove', e => {
    if (!pinch || e.touches.length !== 2) return;
    if (e.cancelable) e.preventDefault();
    const now = fingers(e.touches);
    if (zoom > 1) {                       // two fingers also slide the view
      const mm = 2 * far / zoom * Math.tan(cam.fov * Math.PI / 360) / stage.clientHeight;
      const move = new T.Vector3().setFromMatrixColumn(cam.matrix, 0).multiplyScalar((pinch.x - now.x) * mm)
        .addScaledVector(new T.Vector3().setFromMatrixColumn(cam.matrix, 1), (now.y - pinch.y) * mm);
      ctl.target.add(move);
      cam.position.add(move);
      cam.updateMatrixWorld();
    }
    zoomAt(zoom * now.d / pinch.d, now.x, now.y);
    pinch = now;
  }, { passive: false });
  for (const n of ['touchend', 'touchcancel']) r.domElement.addEventListener(n, () => { pinch = null; });
  if (!('ontouchstart' in window)) {      // a trackpad pinch in Safari on a Mac
    let from = 1;
    r.domElement.addEventListener('gesturestart', e => { e.preventDefault(); from = zoom; });
    r.domElement.addEventListener('gesturechange', e => { e.preventDefault(); zoomAt(from * e.scale, e.clientX, e.clientY); });
  }

  const swap = (next, unit) => {
    pick(null);
    for (const m of parts) { scene.remove(m); m.material.dispose(); }
    parts = next;
    for (const m of parts) { m.castShadow = m.receiveShadow = true; scene.add(m); }
    if (unit !== shownUnit) zoomTo(1);    // changing only the ground keeps you where you were
    shownUnit = unit;
    place();
  };
  const showArmy = async () => {
    const name = openTab(), { pieces, v } = ARMIES[name], mine = ++turn, { ground, man, big, trees } = await armyParts(name);
    if (mine !== turn) return;
    crowd = { man, big };
    swap(pieces.map((i, k) => {
      const m = new T.Mesh(ground[k], mat());
      m.userData = { name: i.id, piece: i, home: [i.x * SMALL, i.y * SMALL], url: i.id[0] === 'S' ? `stl/${name}/${i.id}.stl${v}` : `stl/${name}/tray_${i.id}.zip${v}`,
        label: i.who ? `Download tray ${i.id} and its bases (${i.who.replaceAll(' + ', ', ')})` : i.trees ? `Download ${i.id} and its trees` : `Download scenery ${i.id}` };
      for (const g of trees[k]) {
        const t = new T.Mesh(g, m.material);
        t.castShadow = t.receiveShadow = true;
        m.add(t);
      }
      return m;
    }), name);
    document.documentElement.dataset.viewer = name;
  };
  const show = async () => {
    if (onArmy()) return showArmy();
    const p = plan(), mine = ++turn, sand = await sandOf($('sand').value);
    const at = (f, k) => [(f - 1 + k[0] / 2 - p.files / 2) * BASE, (k[2] - 1 + k[1] / 2 - p.ranks / 2) * BASE];
    const next = p.bases.map(c => {
      const m = new T.Mesh(baseShape(sand, c.n), mat());
      m.userData = { name: `base ${c.n}`, url: stlOf(c.n, $('sand').value), home: onTray() ? [c.x, c.y] : at(c.f, [1, 1, c.r]), stand: sand.h[(c.n - 1) * N * N + N * N / 2 + N / 2] / 1000 };
      return m;
    });
    if (onTray()) {
      const kind = trayKind(), style = $('sand').value, m = new T.Mesh(await trayShape(kind, style), mat());
      m.userData = { name: 'the tray', url: trayStl(kind, style), home: [0, 0] };
      next.push(m);
    }
    for (const n of p.fillers) {
      const i = FILLERS[n], m = new T.Mesh(await fillerShape(n), mat());
      m.userData = { name: NAMES[n], url: 'stl/' + i.stl, home: at(i.file, [i.files, i.ranks, i.rank]) };
      next.push(m);
    }
    if (mine !== turn) return;          // a newer choice was made while this one loaded
    swap(next, $('unit').value + $('filler').value);
    document.documentElement.dataset.viewer = $('unit').value + (onTray() ? '' : $('filler').value) + $('sand').value;
  };

  r.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  r.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const hit = under(e.clientX, e.clientY);
    pick(hit ? parts.find(m => m === hit.object || m === hit.object.parent) : null);
  });
  ctl.addEventListener('change', () => { if (zoom > 1) keepNear(); draw(); });
  $('spread').addEventListener('input', place);
  $('people').addEventListener('change', () => { populate(); draw(); });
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

// Pictures open full size. Click again to see every pixel, and once more to shrink it.
const large = $('large'), shown = large.querySelector('img');
document.addEventListener('click', e => {
  const a = e.target.closest('a.big');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  shown.src = a.href;
  shown.alt = a.firstElementChild.alt;
  large.className = '';
  large.showModal();
});
large.addEventListener('click', e => {
  if (e.target !== shown) return large.close();
  const b = shown.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
  if (large.classList.toggle('zoom')) large.scrollTo(shown.offsetWidth * x - innerWidth / 2, shown.offsetHeight * y - innerHeight / 2);
});
large.addEventListener('close', () => shown.removeAttribute('src'));
