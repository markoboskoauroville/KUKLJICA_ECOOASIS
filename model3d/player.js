/* Kukljica EcoOasis: 3D model of the land, the player of section #model3d.
   The model is built in Blender from real data only (BLENDER_PROJECTS/KUKLJICA_LAND tools/export_web.py):
   DGU elevation + DGU orthophoto 2021/22 for the land, EU-DEM further out. three.js r187, self-hosted in model3d/three.
   Loads when the section comes near the screen (or on the Open button): the small preview first, then the full model.
   Controls stay asleep until the visitor presses Open, so a page scroll or a swipe is never caught by the model. */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const BASE = new URL('./', import.meta.url).href;
const box = document.getElementById('m3d');
const stage = box.querySelector('.m3dstage');
const veil = box.querySelector('.m3dveil');
const openBtn = document.getElementById('m3dopen');
const bar = box.querySelector('.m3dload i');
const loadBox = box.querySelector('.m3dload');
const tools = box.querySelector('.m3dtools');
const compass = box.querySelector('.m3dnorth');
const msg = box.querySelector('.m3dmsg');

let renderer, scene, camera, controls, model, gltf, started = false, active = false, visible = false, dirty = true;
const ground = [];                       // terrain meshes for the under-ground check
// sun: 22 September 09:30 CEST at the land, azimuth 119 deg true (+0.88 deg grid convergence), 28 deg up (PROJECT.txt)
const AZ = THREE.MathUtils.degToRad(119 + 0.88), ALT = THREE.MathUtils.degToRad(28);
const SUN = new THREE.Vector3(Math.sin(AZ) * Math.cos(ALT), Math.sin(ALT), -Math.cos(AZ) * Math.cos(ALT));
// first view: from the sea south-west of the land, looking north-east up over it to Čelinjak
const HOME = { target: new THREE.Vector3(40, 15, -10), pos: new THREE.Vector3(-820, 620, 900) };

function hasGL() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); }
  catch (e) { return false; }
}

function progress(p) { bar.style.width = Math.round(p * 100) + '%'; }

function setup() {
  const coarse = matchMedia('(pointer: coarse)').matches;
  renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, coarse ? 1.5 : 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  stage.appendChild(renderer.domElement);
  scene = new THREE.Scene();
  const sky = new THREE.Color(0xc9d6e2);
  scene.background = sky;
  scene.fog = new THREE.Fog(sky, 9000, 26000);
  camera = new THREE.PerspectiveCamera(40, 1, 2, 60000);
  camera.position.copy(HOME.pos);
  scene.add(new THREE.HemisphereLight(0xe8eef5, 0x4a4a3c, 1.55));
  const sun = new THREE.DirectionalLight(0xfff1dc, 1.35);
  sun.position.copy(SUN).multiplyScalar(5000);
  scene.add(sun);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(HOME.target);
  controls.enableDamping = true; controls.dampingFactor = 0.08;
  controls.screenSpacePanning = false;          // pan slides over the ground, like a map
  controls.minDistance = 60; controls.maxDistance = 14000;
  controls.maxPolarAngle = THREE.MathUtils.degToRad(84);
  controls.zoomToCursor = true;
  controls.enabled = false;
  controls.addEventListener('change', () => { dirty = true; });
  controls.update();
  new ResizeObserver(resize).observe(stage);
  resize();
  renderer.setAnimationLoop(frame);
}

function resize() {
  const w = stage.clientWidth, h = stage.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix(); dirty = true;
}

const ray = new THREE.Raycaster(), down = new THREE.Vector3(0, -1, 0), probe = new THREE.Vector3();
function keepAbove() {
  // the target stays over the model and near the ground; the camera never goes under the terrain
  const t = controls.target;
  t.x = THREE.MathUtils.clamp(t.x, -6500, 6500); t.z = THREE.MathUtils.clamp(t.z, -6500, 6500);
  t.y = THREE.MathUtils.clamp(t.y, 0, 120);
  if (camera.position.y < 400 && ground.length) {
    probe.set(camera.position.x, 2000, camera.position.z);
    ray.set(probe, down); ray.far = 4000;
    const hit = ray.intersectObjects(ground, false)[0];
    const floor = Math.max(hit ? hit.point.y : 0, 0) + 12;
    if (camera.position.y < floor) camera.position.y = floor;
  } else if (camera.position.y < 12) camera.position.y = 12;
}

function frame(now) {
  if (!visible) return;
  if (tour) tourStep(now);
  if (controls.enabled || dirty) {
    controls.update();
    keepAbove();
  }
  if (!dirty) return;
  dirty = false;
  renderer.render(scene, camera);
  const a = Math.atan2(camera.position.x - controls.target.x, camera.position.z - controls.target.z);
  compass.style.transform = `rotate(${a}rad)`;
}

function dress(root) {
  ground.length = 0;
  root.traverse(o => {
    if (o.name === 'outline_702ha' || (o.parent && o.parent.name === 'outline_702ha' && o.isLine)) {
      if (o.isLine) {
        o.material = new THREE.LineBasicMaterial({ color: 0xff7a2a, fog: false });
        o.renderOrder = 5; o.userData.outline = true;
      }
    }
    if (o.isMesh) {
      const m = o.material;
      if (m.map) {
        m.alphaTest = 0.5; m.transparent = false; m.depthWrite = true;   // white no-data of the photo -> sea below
        m.map.anisotropy = renderer.capabilities.getMaxAnisotropy();
      }
      m.metalness = 0; m.roughness = 1;
      if (/^terrain_(core|mid)/.test(o.name) || /^terrain_(core|mid)/.test(o.parent && o.parent.name || '')) ground.push(o);
    }
  });
  const show = document.getElementById('m3doutline').getAttribute('aria-pressed') !== 'false';
  root.traverse(o => { if (o.userData.outline) o.visible = show; });
}

function swap(root) {
  dress(root);
  if (model) {
    scene.remove(model);
    model.traverse(o => {
      if (o.geometry) o.geometry.dispose();
      if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); }
    });
  }
  model = root; scene.add(root); dirty = true;
}

function start() {
  if (started) return;
  started = true;
  if (!hasGL()) { msg.hidden = false; loadBox.hidden = true; return; }
  setup();
  const draco = new DRACOLoader().setDecoderPath(BASE + 'three/addons/libs/draco/');
  const loader = gltf = new GLTFLoader().setDRACOLoader(draco);
  loadBox.hidden = false; progress(0);
  const get = (file, part, done) => loader.load(BASE + file, g => done(g.scene),
    e => { if (e.total) progress(part[0] + (part[1] - part[0]) * e.loaded / e.total); },
    err => { console.warn('model3d', file, err); loadBox.hidden = true; });
  get('kukljica_land_prev.glb', [0, 0.08], root => {
    swap(root); box.classList.add('ready');
    get('kukljica_land_full.glb', [0.08, 1], full => { swap(full); loadBox.hidden = true; box.classList.add('full'); });
  });
}

function activate() {
  start();
  active = true;
  if (controls) controls.enabled = true;
  veil.hidden = true; tools.hidden = false;
  box.classList.add('live');
}

function fly(pos, target, ms = 900) {
  const p0 = camera.position.clone(), t0 = controls.target.clone(), t1 = performance.now();
  const step = now => {
    const k = Math.min(1, (now - t1) / ms), e = k * k * (3 - 2 * k);
    camera.position.lerpVectors(p0, pos, e); controls.target.lerpVectors(t0, target, e);
    dirty = true;
    if (k < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function home() { fly(HOME.pos, HOME.target); }

/* ---------------- gardens: one at a time, loaded on the first click (model3d/gardens/<id>.glb, gardens.json) ---------------- */
const gardens = {};            // id -> THREE.Group once loaded
let gindex = null, current = '';
const vision = box.querySelector('.m3dvision');
const gname = document.getElementById('m3dgname'), gd1 = document.getElementById('m3dgd1'), gd2 = document.getElementById('m3dgd2');
const txt = k => { try { const l = document.documentElement.lang === 'hr' ? 'hr' : 'en'; return (T[l] && T[l][k]) || ''; } catch (e) { return ''; } };
function label(id) {
  const set = (el, k) => { if (k) { el.dataset.i18n = k; el.textContent = txt(k); } else { delete el.dataset.i18n; el.textContent = ''; } };
  if (id) { set(gname, 'g.' + id); set(gd1, 'g.' + id + '.d1'); set(gd2, 'g.' + id + '.d2'); }
  else { set(gname, ''); set(gd1, 'm3d.pick'); set(gd2, ''); }
}
async function index() {
  if (!gindex) gindex = Object.fromEntries((await (await fetch(BASE + 'gardens/gardens.json')).json()).map(g => [g.id, g]));
  return gindex;
}
function showOnly(id) {
  for (const [k, g] of Object.entries(gardens)) g.visible = k === id;
  vision.hidden = !id; dirty = true;
}
function loadGarden(id) {
  if (gardens[id] || !gltf) return Promise.resolve();
  if (!loadGarden.p) loadGarden.p = {};
  return loadGarden.p[id] || (loadGarden.p[id] = new Promise(res => gltf.load(BASE + 'gardens/' + id + '.glb', g => {
    gardens[id] = g.scene; scene.add(g.scene); showOnly(current); res();
  }, undefined, err => { console.warn('model3d garden', id, err); res(); })));
}
async function pick(id, opt = {}) {
  current = id;
  document.querySelectorAll('#m3dmenu button[data-g]').forEach(b => b.classList.toggle('on', b.dataset.g === id));
  label(id);
  if (!opt.tour) { stopTour(); activate(); }
  if (!gltf) return;                      // no WebGL here
  showOnly(id);
  if (!id) { if (!opt.tour) home(); return; }
  if (!opt.tour) {
    const info = (await index())[id];
    const r = info.radius, d = THREE.MathUtils.clamp(r * 2.7 + 28, 55, 320), el = THREE.MathUtils.degToRad(36);
    const az = THREE.MathUtils.degToRad(info.view_from);
    const target = new THREE.Vector3(...info.focus);
    const pos = target.clone().add(new THREE.Vector3(Math.sin(az) * Math.cos(el) * d, Math.sin(el) * d, -Math.cos(az) * Math.cos(el) * d));
    fly(pos, target, 1200);
  }
  loadGarden(id);
}

/* ---------------- the tour: a slow orbit (60 s a turn) while the layers switch on one after another ----------------
   Every button in #m3dmenu with data-tour="<kind>:<id>" is one step, in menu order; TOUR_KINDS says how to show a kind.
   A later "trees" menu joins the same tour by giving its buttons data-tour="t:<id>" and adding TOUR_KINDS.t. */
const TOUR_KINDS = { g: id => pick(id, { tour: true }) };
const TOUR = { centre: new THREE.Vector3(-21, 12, -8), radius: 300, height: 195, turn: 60000, step: 4000 };
const tourBtn = document.getElementById('m3dtour'), tourName = box.querySelector('.m3dtourname');
let tour = null;
function tourStep(now) {
  if (!tour.t0) { tour.t0 = now; tour.a0 = Math.atan2(camera.position.x - TOUR.centre.x, camera.position.z - TOUR.centre.z); }
  const t = now - tour.t0, a = tour.a0 + 2 * Math.PI * t / TOUR.turn, ease = Math.min(1, t / 2500);
  const want = new THREE.Vector3(TOUR.centre.x + Math.sin(a) * TOUR.radius, TOUR.height, TOUR.centre.z + Math.cos(a) * TOUR.radius);
  camera.position.lerp(want, ease < 1 ? 0.05 : 1); controls.target.lerp(TOUR.centre, ease < 1 ? 0.05 : 1);
  dirty = true;
  const k = Math.floor(t / TOUR.step);
  if (k !== tour.k) {
    tour.k = k;
    if (k < tour.steps.length) {
      const [kind, id] = tour.steps[k].split(':'); TOUR_KINDS[kind](id);
      tourName.textContent = txt((kind === 'g' ? 'g.' : kind + '.') + id); tourName.hidden = false;
    } else if (k === tour.steps.length) { pick('', { tour: true }); tourName.hidden = true; }
    else stopTour();
  }
}
function startTour() {
  activate(); if (!gltf) return;
  tour = { steps: [...document.querySelectorAll('#m3dmenu [data-tour]')].map(b => b.dataset.tour), k: -1 };
  tour.steps.forEach(s => { const [kind, id] = s.split(':'); if (kind === 'g') loadGarden(id); });
  controls.enabled = false; tourBtn.setAttribute('aria-pressed', 'true');
}
function stopTour() {
  if (!tour) return;
  tour = null; tourName.hidden = true; tourBtn.setAttribute('aria-pressed', 'false');
  if (controls) controls.enabled = active;
}
tourBtn.addEventListener('click', () => tour ? stopTour() : startTour());
['pointerdown', 'wheel', 'touchstart'].forEach(ev => stage.addEventListener(ev, () => { if (tour) { stopTour(); dirty = true; } }, { passive: true }));
document.querySelectorAll('#m3dmenu button[data-g]').forEach(b => b.addEventListener('click', () => pick(b.dataset.g)));

function fullscreen(el = box, after = resize) {
  const doc = document;
  const on = doc.fullscreenElement || doc.webkitFullscreenElement || el.classList.contains('fs');
  if (on) {
    if (doc.fullscreenElement) doc.exitFullscreen(); else if (doc.webkitFullscreenElement) doc.webkitExitFullscreen();
    el.classList.remove('fs'); document.body.classList.remove('m3dlock');
  } else if (el.requestFullscreen) el.requestFullscreen().catch(() => { el.classList.add('fs'); document.body.classList.add('m3dlock'); });
  else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
  else { el.classList.add('fs'); document.body.classList.add('m3dlock'); }   // iPhone: no element fullscreen
  setTimeout(after, 120);
}

openBtn.addEventListener('click', activate);
document.getElementById('m3dreset').addEventListener('click', () => { if (controls) home(); });
document.getElementById('m3dfull').addEventListener('click', () => fullscreen());
document.getElementById('m3doutline').addEventListener('click', e => {
  const b = e.currentTarget, show = b.getAttribute('aria-pressed') === 'false';
  b.setAttribute('aria-pressed', show ? 'true' : 'false');
  if (model) model.traverse(o => { if (o.userData.outline) o.visible = show; });
  dirty = true;
});
document.addEventListener('fullscreenchange', () => setTimeout(resize, 60));
document.addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll('.m3d.fs').forEach(el => fullscreen(el, () => window.dispatchEvent(new Event('resize')))); });

new IntersectionObserver(es => {
  for (const e of es) {
    visible = e.isIntersecting;
    if (visible) { dirty = true; start(); }
  }
}, { rootMargin: '250px 0px' }).observe(box);

window.__m3d = { get model() { return model; }, get camera() { return camera; }, get controls() { return controls; },
                 get ready() { return box.classList.contains('full'); }, activate, pick,
                 get gardensLoaded() { return Object.keys(gardens); }, startTour, get touring() { return !!tour; } };

/* ================= the bunja pair (#bp3d): a second, small scene of the same module =================
   model3d/bunja_pair.glb, built by BLENDER_PROJECTS/KUKLJICA_BUNJA_PAIR tools/build_pair.py (vision: planned, not built).
   Nodes the player uses: living_roof, energy_roof, solar_panels (hidden by "Open roof"), the parts of the legend
   (PARTS) and the empties hs_<part> (the numbered dots). Loads when the panel comes near the screen or on a click. */
const pairBox = document.getElementById('bp3d');
if (pairBox) pairPlayer(pairBox);

function pairPlayer(pbox) {
  const stage = pbox.querySelector('.m3dstage'), veil = pbox.querySelector('.m3dveil'), tools = pbox.querySelector('.m3dtools');
  const loadBox = pbox.querySelector('.m3dload'), bar = pbox.querySelector('.m3dload i'), msg = pbox.querySelector('.m3dmsg');
  const hots = pbox.querySelector('.bphots'), roofBtn = document.getElementById('bproof');
  const name = document.getElementById('bpname'), text = document.getElementById('bptext');
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  // three.js axes: x east, y up, z south (Blender y = -z here)
  const VIEWS = {
    both:    { pos: V(15, 12.5, 19), target: V(0.5, 0.6, 0) },
    living:  { pos: V(1.2, 5.2, 10.5), target: V(-4.6, 1.8, -2.2) },
    energy:  { pos: V(0.8, 5.0, 4.6), target: V(5, 1.9, -3.8) },
  };
  const ROOF = ['living_roof', 'energy_roof', 'solar_panels'];
  const PARTS = {
    solar:   { nodes: ['solar_panels'], roof: false, pos: V(3.6, 8.6, 5.0), target: V(5, 3.0, -3.6) },
    battery: { nodes: ['battery_rack'], roof: true, pos: V(3.4, 8.4, 0.2), target: V(5.4, 0.8, -4.3) },
    gutter:  { nodes: ['gutter'], roof: false, pos: V(12.0, 5.2, 5.0), target: V(4.8, 2.0, -3.4) },
    cistern: { nodes: ['cistern', 'water_pipes'], roof: false, pos: V(14.5, 8.5, 14.0), target: V(6.0, -1.0, 4.6) },
    living:  { nodes: ['living_interior', 'living_rafters'], roof: true, pos: V(-2.0, 12.5, 6.0), target: V(-4.6, 0.8, -2.6) },
    terrace: { nodes: ['living_terrace'], roof: false, pos: V(0.6, 4.8, 12.0), target: V(-4.6, 0.9, 1.4) },
  };
  let renderer, scene, camera, controls, root, started = false, visible = false, active = false, dirty = true, current = '';
  const nodes = {}, anchors = {}, dots = {};

  function setup() {
    const coarse = matchMedia('(pointer: coarse)').matches;
    renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, coarse ? 1.5 : 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.NoToneMapping;
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
    stage.appendChild(renderer.domElement);
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0xc9d6e2);
    camera = new THREE.PerspectiveCamera(38, 1, 0.1, 400);
    camera.position.copy(VIEWS.both.pos);
    scene.add(new THREE.HemisphereLight(0xeef3f8, 0x6a6352, 1.9));
    const sun = new THREE.DirectionalLight(0xfff1dc, 2.0);
    sun.position.copy(SUN).multiplyScalar(40);        // the same sun as the land
    sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
    Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 100 });
    scene.add(sun);
    controls = new OrbitControls(camera, renderer.domElement);
    controls.target.copy(VIEWS.both.target);
    controls.enableDamping = true; controls.dampingFactor = 0.08;
    controls.minDistance = 3; controls.maxDistance = 55;
    controls.maxPolarAngle = THREE.MathUtils.degToRad(86);
    controls.enabled = false;
    controls.addEventListener('change', () => { dirty = true; });
    controls.update();
    new ResizeObserver(resize).observe(stage);
    resize();
    renderer.setAnimationLoop(frame);
  }
  function resize() {
    const w = stage.clientWidth, h = stage.clientHeight;
    if (!w || !h || !renderer) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); dirty = true;
  }
  const v = new THREE.Vector3();
  function placeDots() {
    const w = stage.clientWidth, h = stage.clientHeight;
    for (const [k, a] of Object.entries(anchors)) {
      v.copy(a).project(camera);
      const d = dots[k], show = v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05;
      d.hidden = !show;
      if (show) d.style.transform = `translate(${((v.x + 1) / 2 * w).toFixed(1)}px,${((1 - v.y) / 2 * h).toFixed(1)}px)`;
    }
  }
  function frame() {
    if (!visible) return;
    if (controls.enabled || dirty) {
      controls.update();
      const t = controls.target;
      t.x = THREE.MathUtils.clamp(t.x, -12, 12); t.z = THREE.MathUtils.clamp(t.z, -12, 12); t.y = THREE.MathUtils.clamp(t.y, -2, 6);
    }
    if (!dirty) return;
    dirty = false;
    renderer.render(scene, camera);
    placeDots();
  }
  function fly(pos, target, ms = 1000) {
    const p0 = camera.position.clone(), t0 = controls.target.clone(), t1 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t1) / ms), e = k * k * (3 - 2 * k);
      camera.position.lerpVectors(p0, pos, e); controls.target.lerpVectors(t0, target, e); dirty = true;
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  function setRoof(open) {
    roofBtn.setAttribute('aria-pressed', open ? 'true' : 'false');
    roofBtn.dataset.i18n = open ? 'bp.roofc' : 'bp.roof'; roofBtn.textContent = txt(roofBtn.dataset.i18n);
    for (const n of ROOF) if (nodes[n]) nodes[n].visible = !open;
    dirty = true;
  }
  const glow = new THREE.Color(0xff7a2a);
  function highlight(list) {
    for (const n of Object.values(nodes)) n.traverse(o => {
      if (!o.isMesh || !o.userData.base) return;
      o.material = o.userData.base;
    });
    for (const id of list) if (nodes[id]) nodes[id].traverse(o => {
      if (!o.isMesh) return;
      if (!o.userData.base) o.userData.base = o.material;
      if (!o.userData.lit) { o.userData.lit = o.userData.base.clone(); o.userData.lit.emissive = glow.clone(); o.userData.lit.emissiveIntensity = 0.12; }
      o.material = o.userData.lit;
    });
    dirty = true;
  }
  function describe(key) {
    const set = (el, k) => { if (k) { el.dataset.i18n = k; el.textContent = txt(k); } else { delete el.dataset.i18n; el.textContent = ''; } };
    if (key) { set(name, 'bp.' + (key === 'living' ? 'livingroom' : key)); set(text, 'bp.' + (key === 'living' ? 'livingroom' : key) + '.d'); }
    else { set(name, ''); set(text, 'bp.pick'); }
  }
  function selectPart(key) {
    activate();
    current = current === key ? '' : key;
    document.querySelectorAll('#bplegend button').forEach(b => b.classList.toggle('on', b.dataset.h === current));
    for (const [k, d] of Object.entries(dots)) d.classList.toggle('on', k === current);
    describe(current);
    if (!root) return;
    if (!current) { highlight([]); return; }
    const p = PARTS[current];
    setRoof(p.roof); highlight(p.nodes); fly(p.pos, p.target, 1200);
  }
  function view(id) {
    activate();
    document.querySelectorAll('#bpmenu button[data-v]').forEach(b => b.classList.toggle('on', b.dataset.v === id));
    if (root) fly(VIEWS[id].pos, VIEWS[id].target, 1100);
  }
  function start() {
    if (started) return;
    started = true;
    if (!hasGL()) { msg.hidden = false; return; }
    setup();
    const loader = new GLTFLoader().setDRACOLoader(new DRACOLoader().setDecoderPath(BASE + 'three/addons/libs/draco/'));
    loadBox.hidden = false; bar.style.width = '0';
    loader.load(BASE + 'bunja_pair.glb', g => {
      root = g.scene;
      root.traverse(o => {
        if (o.name) nodes[o.name] = nodes[o.name] || o;
        if (o.isMesh) {
          o.castShadow = true; o.receiveShadow = true;
          const m = o.material; m.metalness = Math.min(m.metalness, 0.35);
          if (m.map) m.map.anisotropy = renderer.capabilities.getMaxAnisotropy();
        }
      });
      root.updateMatrixWorld(true);
      for (const k of Object.keys(PARTS)) {
        const e = root.getObjectByName('hs_' + k);
        if (!e) continue;
        anchors[k] = e.getWorldPosition(new THREE.Vector3());
        const d = document.createElement('button'); d.type = 'button';
        d.textContent = Object.keys(PARTS).indexOf(k) + 1;
        d.addEventListener('click', ev => { ev.stopPropagation(); selectPart(k); });
        hots.appendChild(d); dots[k] = d;
      }
      scene.add(root); loadBox.hidden = true; pbox.classList.add('ready', 'full'); dirty = true;
      if (roofBtn.getAttribute('aria-pressed') === 'true') setRoof(true);
      if (current) { const c = current; current = ''; selectPart(c); }
    }, e => { if (e.total) bar.style.width = Math.round(100 * e.loaded / e.total) + '%'; },
    err => { console.warn('bunja pair', err); loadBox.hidden = true; });
  }
  function activate() {
    start();
    active = true;
    if (controls) controls.enabled = true;
    veil.hidden = true; tools.hidden = false; pbox.classList.add('live');
  }
  document.getElementById('bpopen').addEventListener('click', activate);
  document.getElementById('bpreset').addEventListener('click', () => { if (controls) view('both'); });
  document.getElementById('bpfull').addEventListener('click', () => fullscreen(pbox, resize));
  roofBtn.addEventListener('click', () => { activate(); setRoof(roofBtn.getAttribute('aria-pressed') !== 'true'); });
  document.querySelectorAll('#bpmenu button[data-v]').forEach(b => b.addEventListener('click', () => view(b.dataset.v)));
  document.querySelectorAll('#bplegend button').forEach(b => b.addEventListener('click', () => selectPart(b.dataset.h)));
  document.addEventListener('fullscreenchange', () => setTimeout(resize, 60));
  new IntersectionObserver(es => {
    for (const e of es) { visible = e.isIntersecting; if (visible) { dirty = true; start(); } }
  }, { rootMargin: '200px 0px' }).observe(pbox);
  window.__bp = { get ready() { return pbox.classList.contains('full'); }, activate, selectPart, view, setRoof,
                  get camera() { return camera; }, get controls() { return controls; }, get nodes() { return Object.keys(nodes); } };
}
