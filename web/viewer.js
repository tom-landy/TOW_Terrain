import * as T from 'three';
import FILLERS from './fillers.json';
import TRAYS from './trays.json';
import { mergeGeometries, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

const BASE = 25, FILES = 6, RANKS = 5, N = 112, GAP = 0.15;
const SAND = new T.Color(0xcfa873), STONE = new T.Color(0xd9d0bd);
const BARE = { track: new T.Color(0x7d5d3f), field: new T.Color(0x6b4a31), street: new T.Color(0x85837d),
  paving: new T.Color(0xb3a78d), mud: new T.Color(0x8a6a4c), rock: new T.Color(0xa87345), forest: new T.Color(0x5f452c), path: new T.Color(0x6b4e33),
  lane: new T.Color(0x7d5d3f), meadow: new T.Color(0x7d5d3f), stream: new T.Color(0x8a7355), farmyard: new T.Color(0x6e5038), flags: new T.Color(0x7d5d3f), burnt: new T.Color(0x4e4a47),
  ruins: new T.Color(0xc49a64), bones: new T.Color(0xc49a64) }, GRASS = new T.Color(0x6d7a38);
// Stones, water, straw, slabs, bricks and bones
const SECOND = { meadow: new T.Color(0x9c9a92), stream: new T.Color(0x587d80), farmyard: new T.Color(0xc2a052), flags: new T.Color(0x9b978c), burnt: new T.Color(0x9c5238), ruins: new T.Color(0xc9bda0), bones: new T.Color(0xe6dcc2) };
// Sand colour, or the ground where it shows: earth or cobbles, and grass
const groundAt = (c, d, ground, bare, grass) => c.copy(SAND).lerp(d.copy(ground || SAND).lerp(GRASS, grass / 255), bare / 255);
const colourAt = (c, d, style, bare, grass, extra) => {
  groundAt(c, d, BARE[style], 255, grass);
  if (extra) c.lerp(SECOND[style], extra / 255);
  return c.lerp(SAND, 1 - bare / 255);
};
const BARK = new T.Color(0x82786a), NEEDLES = new T.Color(0x4f6238);
FILLERS.tree_17.pine = 41;
FILLERS.tree_25.pine = 38;
FILLERS.apple_17.pine = 40;
FILLERS.palm_14.pine = 46;   // height where the needles start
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
function baseGeometry(h, bare, grass, extra, style) {
  const at = i => GAP / 2 + (BASE - GAP) * i / (N - 1) - BASE / 2;
  const p = [], ix = [], col = [], c = new T.Color(), d = new T.Color();
  const paint = (i, side) => colourAt(c, d, style, bare[i], grass[i], side ? 0 : extra[i] || 0).toArray(col, col.length);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { p.push(at(i), at(j), h[j * N + i] / 1000); paint(j * N + i); }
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
    for (const q of [a, b, b, a]) paint(q[1] * N + q[0], true);
    ix.push(n, n + 1, n + 2, n, n + 2, n + 3);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new T.Float32BufferAttribute(col, 3));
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
  const bare = new Uint8Array(buf, 8 + nf * 12 + nv * 7, nv);
  const grass = new Uint8Array(buf, 8 + nf * 12 + nv * 8, nv), d = new T.Color();
  for (let i = 0; i < nv; i++) groundAt(c, d, BARE[info.style], bare[i], grass[i]).lerp((info.style !== 'forest' || info === FILLERS.standing_stones) && !info.pine ? STONE : info.pine && p[i * 3 + 2] > info.pine ? NEEDLES : BARK, stone[i] / 255).toArray(col, i * 3);
  let g = new T.BufferGeometry();
  g.setAttribute('color', new T.BufferAttribute(col, 3));
  g.setAttribute('position', new T.BufferAttribute(p, 3));
  g.setIndex(new T.BufferAttribute(f, 1));
  g.translate(-info.files * BASE / 2, -info.ranks * BASE / 2, 0);
  g = g.toNonIndexed();                 // flat shading reads as cut stone
  g.computeVertexNormals();
  return g;
}

function trayGeometry(buf, style, tray) {
  const [nv, nf] = new Uint32Array(buf, 0, 2), at = 8 + nf * 12;
  const p = Float32Array.from(new Uint16Array(buf, at, nv * 3), v => v / 250);
  const [extra, bare, grass] = [6, 7, 8].map(k => new Uint8Array(buf, at + nv * k, nv));
  const col = new Float32Array(nv * 3), c = new T.Color(), d = new T.Color();
  for (let i = 0; i < nv; i++) colourAt(c, d, style, bare[i], grass[i], extra[i]).toArray(col, i * 3);
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(p, 3));
  g.setAttribute('color', new T.BufferAttribute(col, 3));
  g.setIndex(new T.BufferAttribute(new Uint32Array(buf, 8, nf * 3), 1));
  g.translate(-tray.width / 2, -tray.depth / 2, 0);
  return toCreasedNormals(g, 0.9);      // smooth sand, crisp pockets
}

// The unit menu's skirmish choices, and what each tray is called
const TRAY_NAMES = { 10: 'Skirmish tray', spaced: 'Wide skirmish tray', 12: 'Skirmish tray for 12' };
const trayStl = (kind, sand) => `stl/tray/skirmish_tray_${kind === '10' ? '' : kind + '_'}${sand}.stl`;
const trayKind = () => $('unit').value.split('_')[1];
const onTray = () => TRAYS[trayKind()];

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

// Joins the needed bases into one STL, spaced out on edge ready to print.
async function makePlate(bases, sand = $('sand').value) {
  const need = [...new Set(bases.map(b => b.n))];
  const files = new Map(await Promise.all(need.map(async n => [n, await get(stlOf(n, sand))])));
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
  $('plate').textContent = `Download these ${p.bases.length} bases as one plate`;
}

function setChoices() {
  $('filler').closest('label').hidden = onTray();
  $('spread-name').textContent = onTray() ? 'Lift the bases out' : 'Spread out';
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
    const p = plan(), b = $('plate');
    b.disabled = true;
    b.textContent = 'Making the plate...';
    try {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(await makePlate(p.bases));
      a.download = `plate_${p.bases.length}_bases_${$('sand').value}_${onTray() ? 'skirmish_tray_' + p.size : 'unit_of_' + p.size}${p.fillers.length ? '_with_' + p.fillers.join('_') : ''}.stl`;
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
    $('t-plate').textContent = `Download its ${TRAYS[$('t-kind').value].spots.length} bases as one plate`;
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
    const b = $('t-plate'), sand = $('t-sand').value;
    b.disabled = true;
    b.textContent = 'Making the plate...';
    try {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(await makePlate(TRAYS[$('t-kind').value].spots.map(s => ({ n: number(s.r, s.f) })), sand));
      a.download = `plate_${TRAYS[$('t-kind').value].spots.length}_bases_${sand}_skirmish_tray.stl`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      trayPicked();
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
  r.setPixelRatio(Math.min(Math.max(devicePixelRatio, 2), 3));       // drawn at double size on an ordinary screen, so edges stay clean
  r.shadowMap.enabled = true;
  const scene = new T.Scene();
  scene.add(new T.HemisphereLight(0xbcd0ea, 0x8a5c36, 1.6));
  const sun = new T.DirectionalLight(0xffe9cb, 3.3);
  sun.position.set(-125, 22, 78);
  const fill = new T.DirectionalLight(0xffe2c0, 0.9);
  fill.position.set(-60, -160, 50);
  sun.castShadow = true;
  sun.shadow.mapSize.setScalar(Math.min(4096, r.capabilities.maxTextureSize));
  Object.assign(sun.shadow.camera, { left: -170, right: 170, top: 170, bottom: -170, far: 480 });
  sun.shadow.normalBias = 0.25;
  scene.add(sun, fill);

  const cam = new T.PerspectiveCamera(32, 1, 2, 1500);
  cam.up.set(0, 0, 1);
  const ctl = new OrbitControls(cam, r.domElement);
  ctl.target.set(0, -4, 12);
  ctl.enablePan = false;
  ctl.enableZoom = false;               // the page must still scroll over the viewer, so zooming is done below
  ctl.touches.TWO = null;
  ctl.maxPolarAngle = 1.45;
  r.domElement.style.touchAction = 'pan-y';

  const mat = () => new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 });
  const shapes = {}, carved = {}, trays = {};
  const sandOf = s => shapes[s] ||= get(`sand/${s}.bin`).then(b => ({ h: new Uint16Array(b, 0, N * N * 30), bare: new Uint8Array(b, N * N * 60, N * N * 30), grass: new Uint8Array(b, N * N * 90, N * N * 30), extra: new Uint8Array(b, N * N * 120), style: s, g: {} }));
  const baseShape = (s, n) => s.g[n] ||= baseGeometry(...[s.h, s.bare, s.grass, s.extra].map(a => a.subarray((n - 1) * N * N, n * N * N)), s.style);
  const trayShape = (k, s) => trays[k + s] ||= get(`trays/${k}_${s}.bin`).then(b => trayGeometry(b, s, TRAYS[k]));
  const fillerShape = n => carved[n] ||= get(`fillers/${n}.bin`).then(b => fillerGeometry(b, FILLERS[n]));

  // Plain 30 mm people, one to a base, for judging scale.
  const limbs = [[1.5, 13, -1.9, 6.5], [1.5, 13, 1.9, 6.5], [3, 10, 0, 18.5], [1.1, 10, -4.4, 18], [1.1, 10, 4.4, 18]].map(([r, h, x, z]) =>
    new T.CylinderGeometry(r, r * 0.9, h, 14).rotateX(Math.PI / 2).translate(x, 0, z));
  const person = mergeGeometries([...limbs, new T.SphereGeometry(2.7, 18, 12).translate(0, 0, 27.3)]);
  const grey = new T.MeshStandardMaterial({ color: 0x9fb0c6, roughness: 0.8 });
  let people = [];
  const populate = () => {
    for (const m of people) scene.remove(m);
    people = $('people').checked ? parts.filter(m => m.userData.stand).map(m => {
      const f = new T.Mesh(person, grey);
      f.position.set(m.position.x, m.position.y, m.position.z + m.userData.stand);
      f.castShadow = f.receiveShadow = true;
      scene.add(f);
      return f;
    }) : [];
  };

  let parts = [], picked = null, turn = 0, aimed = false, zoom = 1, far = 300, down, shownUnit;
  const home = new T.Vector3();
  const draw = () => r.render(scene, cam);
  const place = () => {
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
    if (m) { $('get').href = m.userData.url; $('get').textContent = `Download ${m.userData.name} (STL)`; }
    draw();
  };
  const size = () => {
    const w = stage.clientWidth, h = stage.clientHeight, wide = onTray() ? { 10: 6.5, spaced: 8.4, 12: 7.4 }[trayKind()] : UNITS[$('unit').value][0];
    r.setSize(w, h);
    cam.aspect = w / h;
    const tall = theme() === 'woods' && !onTray();       // leave room for the treetops
    const dir = cam.position.clone().sub(ctl.target);
    home.set(0, -4, tall ? 32 : 12);
    if (zoom === 1) ctl.target.copy(home);
    far = (tall ? 325 : 262) * (0.4 + 0.1 * wide) * Math.max(1, 1.5 / cam.aspect) * (1 + $('spread').value / (onTray() ? 300 : 125));
    if (!aimed) dir.set(-0.42, -1, 0.62);
    aimed = true;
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
  const zoomTo = (z, point) => {
    z = Math.min(Math.max(z, 1), far / 45);
    if (z < 1.02) z = 1;
    const dir = cam.position.clone().sub(ctl.target);
    if (z > zoom && point) ctl.target.sub(point).multiplyScalar(zoom / z).add(point);
    if (z < zoom) ctl.target.lerp(home, 1 - (z - 1) / (zoom - 1));
    zoom = z;
    cam.position.copy(ctl.target).add(dir.setLength(far / z));
    if (z > 1) keepNear();
    ctl.enablePan = z > 1;
    $('zoom-out').disabled = $('zoom-fit').disabled = z === 1;
    $('zoom-in').disabled = z >= far / 45 - 1e-6;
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

  const show = async () => {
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
    pick(null);
    for (const m of parts) { scene.remove(m); m.material.dispose(); }
    parts = next;
    for (const m of parts) { m.castShadow = m.receiveShadow = true; scene.add(m); }
    const unit = $('unit').value + $('filler').value;
    if (unit !== shownUnit) zoomTo(1);    // changing only the ground keeps you where you were
    shownUnit = unit;
    place();
    document.documentElement.dataset.viewer = $('unit').value + (onTray() ? '' : $('filler').value) + $('sand').value;
  };

  r.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  r.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const hit = under(e.clientX, e.clientY);
    pick(hit ? hit.object : null);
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
