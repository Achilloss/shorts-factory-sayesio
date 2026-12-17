// Shared Pixar-style 3D toolkit for the story episodes: renderer + post, materials, people, props.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
export {THREE};

export const W = 1080, H = 1920;
export const v3 = (x, y, z) => new THREE.Vector3(x, y, z);
export const E = x => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
export const R1 = (t, a, d) => E((t - a) / d);
export const lerpV = (a, b, k) => a.clone().lerp(b, k);
export const back = (t, a, d) => { const x = Math.min(Math.max((t - a) / d, 0), 1); const c = 1.7; return x <= 0 ? 0 : 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; };

// ------------------------------------------------------------------ renderer / post
export function setup() {
  const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
  renderer.setSize(W, H); renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x120c09);
  const cam = new THREE.PerspectiveCamera(40, W / H, 0.03, 40);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, cam));
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.22, 0.5, 0.95);
  composer.addPass(bloom);
  const bokeh = new BokehPass(scene, cam, {focus: 1.0, aperture: 0.0045, maxblur: 0.008});
  composer.addPass(bokeh);
  composer.addPass(new OutputPass());
  const grade = new ShaderPass({
    uniforms: {tDiffuse: {value: null}, t: {value: 0}, sepia: {value: 0}, fade: {value: 0}, cool: {value: 0}},
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float t, sepia, fade, cool; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
      void main(){
        vec3 c = texture2D(tDiffuse, vUv).rgb;
        vec2 q = vUv - 0.5; q.x *= 0.5625; float v = 1.0 - dot(q, q) * 2.4;
        c = mix(c, c * vec3(1.04, 1.0, 0.94), 0.6);
        c = mix(c, c * vec3(0.9, 0.98, 1.1), cool);
        float l = dot(c, vec3(0.299, 0.587, 0.114));
        vec3 sp = vec3(l * 1.08 + 0.04, l * 0.92 + 0.02, l * 0.7);
        c = mix(c, sp, sepia * 0.85);
        c *= mix(0.72 - sepia * 0.15, 1.0, v);
        c += (h(vUv * 900.0 + t) - 0.5) * (0.012 + sepia * 0.04);
        c *= 1.0 - fade;
        gl_FragColor = vec4(c, 1.0);
      }`
  });
  composer.addPass(grade);
  return {renderer, scene, cam, composer, bokeh, bloom, grade};
}

// ------------------------------------------------------------------ materials / meshes
export function mat(color, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({color, roughness: o.rough ?? 0.55, metalness: o.metal ?? 0,
    clearcoat: o.coat ?? 0, clearcoatRoughness: 0.25, sheen: o.sheen ?? 0,
    sheenColor: new THREE.Color(color).multiplyScalar(1.3), sheenRoughness: 0.5});
  if (o.emissive !== undefined) { m.emissive = new THREE.Color(o.emissive); m.emissiveIntensity = o.ei ?? 1; }
  if (o.map) m.map = o.map;
  if (o.side) m.side = o.side;
  if (o.transparent) { m.transparent = true; m.opacity = o.opacity ?? 1; m.depthWrite = o.depthWrite ?? true; }
  return m;
}
export function add(parent, geo, m, x = 0, y = 0, z = 0, shadow = true) {
  const mesh = new THREE.Mesh(geo, m); mesh.position.set(x, y, z);
  mesh.castShadow = shadow; mesh.receiveShadow = true; parent.add(mesh); return mesh;
}
export const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.1, h / 2.1, d / 2.1));
export const sph = (r, ws = 40, hs = 28) => new THREE.SphereGeometry(r, ws, hs);
export const cyl = (rt, rb, h, n = 32, open = false) => new THREE.CylinderGeometry(rt, rb, h, n, 1, open);
export const cap = (r, l, rs = 16) => new THREE.CapsuleGeometry(r, l, 8, rs);
export function group(parent, x = 0, y = 0, z = 0) { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; }

// ------------------------------------------------------------------ canvas helpers
export async function fonts() {
  const f = new FontFace('Caveat', 'url(Caveat.ttf)'); await f.load(); document.fonts.add(f);
}
export function canvasTex(w, h, draw) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'); draw(g, w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.userData = {cv, g}; return t;
}
export function redraw(tex, draw) { const {cv, g} = tex.userData; draw(g, cv.width, cv.height); tex.needsUpdate = true; }
// write-on: reveal `lines` left to right; prog in [0, lines.length]
export function writeOn(g, lines, x, y, size, prog, col = '#1f3f8f', lh = 1.15, font = 'Caveat', align = 'center') {
  g.font = `${size}px ${font}`; g.fillStyle = col; g.textBaseline = 'alphabetic';
  lines.forEach((s, i) => {
    const p = Math.min(Math.max(prog - i, 0), 1); if (p <= 0) return;
    const w = g.measureText(s).width, x0 = align === 'center' ? x - w / 2 : x, yy = y + i * size * lh;
    g.save(); g.beginPath(); g.rect(x0 - 10, yy - size, (w + 20) * p, size * 1.5); g.clip();
    g.fillText(s, x0, yy); g.restore();
  });
}

// child crayon drawings
export function drawingTex(kind, seed) {
  return canvasTex(400, 300, (g) => {
    g.fillStyle = '#fbf6e6'; g.fillRect(0, 0, 400, 300);
    let s = seed * 9301 + 49297; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    const crayon = (col, w, pts) => { for (let k = 0; k < 3; k++) { g.strokeStyle = col; g.globalAlpha = 0.55; g.lineWidth = w;
      g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
      pts.forEach(([x, y], i) => (i ? g.lineTo : g.moveTo).call(g, x + (r() - 0.5) * 4, y + (r() - 0.5) * 4)); g.stroke(); } g.globalAlpha = 1; };
    const scrib = (col, x0, y0, x1, y1) => { g.strokeStyle = col; g.globalAlpha = 0.45; g.lineWidth = 5;
      g.beginPath(); for (let y = y0; y < y1; y += 7) { g.moveTo(x0 + r() * 6, y); g.lineTo(x1 - r() * 6, y + 4); } g.stroke(); g.globalAlpha = 1; };
    const sun = () => { scrib('#ffcc22', 320, 20, 370, 70); for (let a = 0; a < 6.28; a += 0.7) crayon('#ffb000', 4, [[345 + 32 * Math.cos(a), 45 + 32 * Math.sin(a)], [345 + 50 * Math.cos(a), 45 + 50 * Math.sin(a)]]); };
    const stick = (x, y, h, col, hair) => { crayon(col, 5, [[x, y - h * 0.62], [x, y - h * 0.15]]);
      g.strokeStyle = col; g.lineWidth = 5; g.beginPath(); g.arc(x, y - h * 0.75, h * 0.13, 0, 7); g.stroke();
      crayon(col, 5, [[x - h * 0.25, y - h * 0.45], [x + h * 0.25, y - h * 0.45]]);
      crayon(col, 5, [[x - h * 0.15, y], [x, y - h * 0.15], [x + h * 0.15, y]]);
      if (hair) { crayon(hair, 6, [[x - h * 0.14, y - h * 0.8], [x - h * 0.18, y - h * 0.55]]); crayon(hair, 6, [[x + h * 0.14, y - h * 0.8], [x + h * 0.18, y - h * 0.55]]); } };
    crayon('#3fa34d', 8, [[0, 270], [100, 262], [200, 272], [300, 260], [400, 268]]);
    if (kind === 0) {
      sun(); stick(130, 250, 150, '#1f4fb8'); stick(210, 250, 100, '#d23a7a', '#7a3b12');
      crayon('#e33', 4, [[160, 168], [182, 168]]);
      g.fillStyle = '#e0334f'; g.font = 'bold 38px Comic Sans MS, cursive'; g.fillText('ME + DADDY', 70, 60);
      g.beginPath(); g.arc(275, 150, 12, 0, 7); g.arc(293, 150, 12, 0, 7); g.moveTo(264, 156); g.lineTo(284, 182); g.lineTo(304, 156); g.fill();
    } else if (kind === 1) {
      sun(); scrib('#e85d3a', 110, 150, 270, 250); crayon('#b22', 6, [[100, 150], [190, 80], [280, 150], [100, 150]]);
      scrib('#7a4a2a', 170, 195, 205, 250); scrib('#6ac', 125, 165, 160, 195); scrib('#6ac', 220, 165, 255, 195);
    } else if (kind === 2) {
      ['#e33', '#f90', '#fd3', '#3b4', '#39f', '#94d'].forEach((c, i) => { g.strokeStyle = c; g.lineWidth = 9; g.globalAlpha = 0.6;
        g.beginPath(); g.arc(200, 270, 190 - i * 11, Math.PI, 0); g.stroke(); });
      g.globalAlpha = 1;
      for (const x of [80, 200, 320]) { crayon('#3a3', 5, [[x, 270], [x, 205]]); for (let a = 0; a < 6.28; a += 1.05) { g.fillStyle = '#f5a'; g.globalAlpha = 0.7; g.beginPath(); g.arc(x + 15 * Math.cos(a), 195 + 15 * Math.sin(a), 10, 0, 7); g.fill(); } g.globalAlpha = 1; g.fillStyle = '#fc0'; g.beginPath(); g.arc(x, 195, 8, 0, 7); g.fill(); }
    } else {
      sun(); scrib('#7a4a2a', 60, 150, 85, 265); scrib('#2e9e45', 20, 70, 130, 160);
      stick(200, 255, 120, '#1f4fb8'); stick(260, 255, 120, '#b0307a', '#7a3b12'); stick(320, 255, 75, '#d23a7a', '#7a3b12');
    }
  });
}
// a sheet with a picture on the front and its own texture on the back
export function sheet(parent, w, h, front, backTex, tint = 0xd8d0bc) {
  const g = group(parent);
  const f = add(g, new THREE.PlaneGeometry(w, h), mat(tint, {map: front, rough: 0.9}), 0, 0, 0.0005);
  const b = add(g, new THREE.PlaneGeometry(w, h), mat(tint, {map: backTex, rough: 0.9}), 0, 0, -0.0005);
  b.rotation.y = Math.PI;
  return g;
}

// ------------------------------------------------------------------ people
const DEF = {s: 1, pose: 'stand', skin: 0xf2c2a0, hair: 0x3b2418, hairStyle: 'bob', top: 0xc98a3a, bottom: 0x3d4a66,
  shoes: 0x2a1c16, headScale: 1, eye: 0x5b3a22};
export function makePerson(scene, opts) {
  const o = Object.assign({}, DEF, opts);
  const P = {o, root: group(scene)};
  const r = P.root; r.scale.setScalar(o.s);
  const SK = mat(o.skin, {rough: 0.55, sheen: 0.4});
  const TOP = mat(o.top, {rough: 0.85, sheen: 0.5});
  const BOT = mat(o.bottom, {rough: 0.8});
  const SH = mat(o.shoes, {rough: 0.4, coat: 0.5});
  P.TOP = TOP;
  const L = {stand: {torso: 1.18, neck: 1.55, head: 1.78, sh: 1.42}, kneel: {torso: 0.72, neck: 1.07, head: 1.27, sh: 0.92},
    sit: {torso: 0.88, neck: 1.26, head: 1.49, sh: 1.12}}[o.pose];
  P.L = L;
  // legs
  P.legs = [];
  if (o.pose === 'stand') {
    for (const sx of [-1, 1]) {
      const lg = group(r, sx * 0.095, 0.9, 0); P.legs.push(lg);
      add(lg, cap(0.085, 0.68), BOT, 0, -0.42, 0);
      add(lg, rbox(0.13, 0.09, 0.24, 0.04), SH, 0, -0.85, 0.05);
    }
  } else if (o.pose === 'kneel') {
    for (const sx of [-1, 1]) {
      add(r, cap(0.1, 0.3).rotateX(Math.PI / 2), BOT, sx * 0.1, 0.2, -0.05);
      add(r, cap(0.11, 0.25), BOT, sx * 0.1, 0.38, 0.05);
    }
  } else {
    for (const sx of [-1, 1]) {
      add(r, cap(0.09, 0.32).rotateX(Math.PI / 2), BOT, sx * 0.1, 0.53, 0.2);
      add(r, cap(0.08, 0.34), BOT, sx * 0.1, 0.28, 0.42);
      add(r, rbox(0.13, 0.09, 0.24, 0.04), SH, sx * 0.1, 0.05, 0.48);
    }
  }
  // body
  if (o.dress) add(r, cyl(0.15, 0.3, 0.5, 40), mat(o.dress, {rough: 0.8, sheen: 0.6}), 0, L.torso - 0.32, 0);
  add(r, cap(0.17, 0.3, 24), TOP, 0, L.torso, 0);
  if (o.coatLong && o.pose === 'stand') add(r, cyl(0.2, 0.27, 0.85, 40), TOP, 0, 0.95, 0).scale.z = 0.85;
  if (o.apron) add(r, rbox(0.3, 0.55, 0.03, 0.01), mat(o.apron, {rough: 0.9}), 0, L.torso - 0.12, 0.17);
  add(r, cyl(0.1, 0.12, 0.1, 24), TOP, 0, L.torso + 0.28, 0);
  add(r, cyl(0.055, 0.06, 0.1, 20), SK, 0, L.neck, 0);
  if (o.collar) add(r, new THREE.TorusGeometry(0.075, 0.025, 10, 28).rotateX(Math.PI / 2), mat(o.collar, {rough: 0.7}), 0, L.neck - 0.03, 0);
  // head
  const hs = o.headScale;
  const head = group(r, 0, L.head + (hs - 1) * 0.2, 0.02); head.scale.setScalar(hs); P.head = head;
  const R = 0.2;
  add(head, sph(R, 56, 40), SK).scale.set(1, 1.06, 1);
  add(head, sph(0.065, 24, 16), SK, 0, -0.1, 0.13).scale.set(1.3, 0.8, 1);
  add(head, sph(0.028, 20, 14), SK, 0, -0.02, R - 0.005).scale.set(1, 1, o.nose ?? 1);
  for (const s of [-1, 1]) add(head, sph(0.035, 20, 14), SK, s * R * 0.98, -0.01, 0).scale.set(0.5, 1, 0.8);
  const HAIR = mat(o.hair, {rough: 0.45, coat: 0.3, side: THREE.DoubleSide});
  const hst = o.hairStyle;
  if (hst === 'bald') {
    add(head, new THREE.SphereGeometry(R + 0.012, 48, 24, Math.PI - 0.6, Math.PI + 1.2, Math.PI * 0.38, Math.PI * 0.3), HAIR);
  } else if (hst === 'man') {
    add(head, new THREE.SphereGeometry(R + 0.016, 56, 30, 0, Math.PI * 2, 0, Math.PI * 0.34), HAIR, 0, 0.01, 0);
    add(head, new THREE.SphereGeometry(R + 0.016, 56, 30, Math.PI - 0.3, Math.PI + 0.6, 0, Math.PI * 0.62), HAIR, 0, 0, -0.005);
    add(head, sph(0.11, 32, 20), HAIR, 0.03, 0.15, 0.08).scale.set(1.5, 0.45, 0.9);
  } else {
    add(head, new THREE.SphereGeometry(R + 0.018, 56, 30, 0, Math.PI * 2, 0, Math.PI * 0.36), HAIR, 0, 0.012, 0);
    const len = hst === 'long' ? 1.0 : hst === 'pigtails' ? 0.62 : 0.8;
    add(head, new THREE.SphereGeometry(R + 0.02, 56, 30, Math.PI - 0.15, Math.PI + 0.3, 0, Math.PI * len), HAIR, 0, -0.005, -0.005)
      .scale.set(1.04, hst === 'long' ? 1.45 : 1.12, 1.04);
    add(head, sph(0.12, 32, 20), HAIR, 0.06, 0.13, 0.11).scale.set(1.3, 0.55, 0.8);
    add(head, sph(0.1, 32, 20), HAIR, -0.09, 0.14, 0.1).scale.set(1.2, 0.5, 0.8);
    if (hst === 'bob') add(head, sph(0.075, 24, 16), HAIR, 0, 0.13, -0.2);
    if (hst === 'long') for (const s of [-1, 1]) add(head, cap(0.06, 0.22), HAIR, s * 0.19, -0.2, -0.04);
    if (hst === 'pigtails') for (const s of [-1, 1]) {
      add(head, sph(0.07, 24, 16), HAIR, s * 0.24, -0.04, -0.05).scale.set(0.8, 1.4, 0.8);
      add(head, sph(0.035, 16, 12), mat(0xe0334f, {rough: 0.4}), s * 0.22, 0.06, -0.04).scale.set(1.6, 0.8, 0.8);
    }
  }
  if (o.flatcap) {
    const cp = mat(o.flatcap, {rough: 0.85, sheen: 0.6});
    add(head, new THREE.SphereGeometry(R + 0.03, 48, 20, 0, Math.PI * 2, 0, Math.PI * 0.3), cp, 0, 0.02, 0).scale.set(1.05, 0.9, 1.12);
    add(head, cyl(0.15, 0.15, 0.015, 40), cp, 0, 0.12, 0.13).scale.set(1, 1, 0.6);
  }
  // eyes
  const EYE = o.eyeScale ?? 1;
  P.eyes = []; P.lids = []; P.brows = [];
  for (const s of [-1, 1]) {
    const e = group(head, s * 0.072, 0.02, R * 0.86);
    add(e, sph(0.045 * EYE, 32, 24), mat(0xffffff, {rough: 0.2, coat: 1})).scale.set(0.9, 1.1, 0.55);
    const iris = group(e);
    add(iris, sph(0.03 * EYE, 32, 24), mat(o.eye, {rough: 0.15, coat: 1}), 0, 0, 0.02).scale.set(1, 1.15, 0.5);
    add(iris, sph(0.017 * EYE, 24, 16), mat(0x1d120d, {rough: 0.3, coat: 1}), 0, 0, 0.029).scale.set(1, 1.1, 0.4);
    add(iris, sph(0.008 * EYE, 12, 8), mat(0xffffff, {emissive: 0xffffff, ei: 2}), 0.01, 0.012, 0.036);
    P.eyes.push(iris);
    const lid = add(e, new THREE.SphereGeometry(0.047 * EYE, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), SK);
    lid.scale.set(0.95, 1.12, 0.6); P.lids.push(lid);
    const b = add(e, cap(o.browW ?? 0.008, 0.05, 8).rotateZ(Math.PI / 2), mat(o.brow ?? o.hair, {rough: 0.6}), 0, 0.07, 0.01);
    P.brows.push([b, s]);
  }
  if (o.glasses) {
    const gm = mat(0x2a2420, {rough: 0.3, metal: 0.5});
    for (const s of [-1, 1]) add(head, new THREE.TorusGeometry(0.052, 0.006, 8, 32), gm, s * 0.072, 0.02, R * 0.98);
    add(head, cyl(0.005, 0.005, 0.04, 8).rotateZ(Math.PI / 2), gm, 0, 0.03, R * 1.0);
  }
  if (o.moustache) for (const s of [-1, 1]) {
    const m = add(head, cap(0.022, 0.05, 12).rotateZ(Math.PI / 2 + s * 0.35), mat(o.moustache, {rough: 0.6}), s * 0.035, -0.058, R * 0.93);
    m.scale.set(1, 1, 0.7);
  }
  P.mouth = add(head, new THREE.TorusGeometry(0.03, 0.007, 8, 24, Math.PI), mat(0x9a4a44), 0, -0.095, R * 0.93);
  P.mouthO = add(head, sph(0.022, 20, 14), mat(0x4a1a18, {rough: 0.6}), 0, -0.1, R * 0.9);
  P.mouthO.scale.set(1, 0.01, 0.4);
  P.tear = add(head, sph(0.011, 16, 12), mat(0xcfe8ff, {rough: 0.02, coat: 1, transparent: true, opacity: 0.85, emissive: 0x9fc8ff, ei: 0.3}), -0.075, -0.035, R * 0.92);
  P.tear.visible = false;
  // arms (world space, solved each frame)
  P.arms = [];
  for (let i = 0; i < 2; i++) {
    const up = add(scene, cap(0.055 * o.s, 1, 16), TOP), lo = add(scene, cap(0.045 * o.s, 1, 16), TOP);
    const h = group(scene); h.scale.setScalar(o.s);
    add(h, sph(0.045, 24, 16), SK).scale.set(1, 0.75, 1.2);
    for (let f = 0; f < 4; f++) add(h, cap(0.011, 0.04, 8).rotateX(Math.PI / 2), SK, -0.024 + f * 0.016, -0.012, 0.055);
    add(h, cap(0.012, 0.035, 8).rotateX(Math.PI / 2), SK, 0.045, 0.005, 0.03);
    P.arms.push({up, lo, h});
  }
  P.parts = [P.root, ...P.arms.flatMap(a => [a.up, a.lo, a.h])];
  P.setVisible = (v) => P.parts.forEach(p => p.visible = v);
  P.local = (x, y, z) => { P.root.updateMatrixWorld(true); return P.root.localToWorld(v3(x, y, z)); };
  P.fwd = () => P.local(0, 0, 1).sub(P.root.position).normalize();
  P.shoulder = (side) => P.local(side * 0.2, L.sh, 0.02);
  P.rest = (side) => P.local(side * 0.24, L.sh - 0.5, 0.12);
  P.arm = (i, target, lookAt) => {
    const side = i === 0 ? -1 : 1, s = o.s;
    const sh = P.shoulder(side);
    const L1 = 0.32 * s, L2 = 0.3 * s;
    const d = target.clone().sub(sh); const dist = Math.min(d.length(), L1 + L2 - 0.001); d.normalize();
    const hand = sh.clone().addScaledVector(d, dist);
    const a = (L1 * L1 + dist * dist - L2 * L2) / (2 * dist);
    const hh = Math.sqrt(Math.max(L1 * L1 - a * a, 0));
    const pole = P.local(side * 0.7, L.sh - 0.6, -0.1).sub(sh); pole.addScaledVector(d, -pole.dot(d)).normalize();
    const elbow = sh.clone().addScaledVector(d, a).addScaledVector(pole, hh);
    const A = P.arms[i];
    seg(A.up, sh, elbow, L1 - 0.03 * s); seg(A.lo, elbow, hand, L2 - 0.03 * s);
    A.h.position.copy(hand);
    A.h.lookAt(lookAt || hand.clone().add(P.fwd().multiplyScalar(0.3)).add(v3(0, -0.15, 0)));
  };
  P.restArms = () => { P.arm(0, P.rest(-1)); P.arm(1, P.rest(1)); };
  // face: {lx, ly, close, sad, stern, smile, talk, tilt}
  P.face = (f, t) => {
    f = Object.assign({lx: 0, ly: 0, close: 0, sad: 0, stern: 0, smile: 0, talk: 0}, f);
    for (const e of P.eyes) { e.position.x = f.lx * 0.01; e.position.y = f.ly * 0.01; }
    const blink = Math.max(0, 1 - Math.abs(((t + (o.blinkOff ?? 0)) % 3.7) - 1.2) / 0.07);
    for (const l of P.lids) l.rotation.x = -0.35 + Math.min(1, f.close + blink) * 1.35 + Math.max(0, -f.ly) * 0.25;
    for (const [b, s] of P.brows) { b.rotation.z = -s * (0.08 + f.sad * 0.32) + s * f.stern * 0.45; b.position.y = 0.07 + f.sad * 0.008 - f.stern * 0.01; }
    P.mouth.rotation.z = f.smile > 0.5 ? Math.PI : 0;
    P.mouth.scale.set(1, 0.6 + (f.smile > 0.5 ? f.smile - 0.4 : f.sad) * 0.5, 1);
    const tk = f.talk > 0 ? f.talk * (0.5 + 0.5 * Math.abs(Math.sin(t * 17) * Math.sin(t * 7.3))) : 0;
    P.mouthO.scale.set(1, 0.01 + tk * 0.9, 0.4);
  };
  P.walk = (phase, amp = 0.45) => { P.legs.forEach((lg, i) => lg.rotation.x = Math.sin(phase + i * Math.PI) * amp); };
  return P;
}
function seg(mesh, a, b, L) {
  const d = b.clone().sub(a);
  mesh.position.copy(a).add(b).multiplyScalar(0.5);
  mesh.quaternion.setFromUnitVectors(v3(0, 1, 0), d.normalize());
  mesh.scale.set(1, L, 1);
}
export function face(P, target) {   // turn the head toward a world point (yaw/pitch, limited)
  const hp = P.head.getWorldPosition(v3(0, 0, 0));
  const d = target.clone().sub(hp);
  const inv = new THREE.Quaternion(); P.root.getWorldQuaternion(inv); inv.invert();
  d.applyQuaternion(inv);
  P.head.rotation.y = Math.max(-0.9, Math.min(0.9, Math.atan2(d.x, d.z)));
  P.head.rotation.x = Math.max(-0.5, Math.min(0.6, -Math.atan2(d.y, Math.hypot(d.x, d.z))));
}

// ------------------------------------------------------------------ dust motes
export function dust(scene, n = 90, color = 0xffd9a0, size = 0.012) {
  const pos = new Float32Array(n * 3), seed = [];
  for (let i = 0; i < n; i++) seed.push([Math.random(), Math.random(), Math.random(), Math.random()]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d');
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({map: new THREE.CanvasTexture(cv), size, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending, color, opacity: 0.8}));
  scene.add(pts);
  pts.userData.update = (t, box) => {
    const [x0, y0, z0, x1, y1, z1] = box;
    for (let i = 0; i < n; i++) { const [a, b, c, d] = seed[i];
      pos.set([x0 + b * (x1 - x0) + Math.sin(t * 0.5 + d * 6) * 0.05, y0 + ((a + t * 0.03) % 1) * (y1 - y0), z0 + c * (z1 - z0)], i * 3); }
    geo.attributes.position.needsUpdate = true;
  };
  return pts;
}

// ------------------------------------------------------------------ timeline helpers
export async function timeline(url) {
  const TL = await (await fetch(url)).json();
  const SC = {}; for (const s of TL.scenes) SC[s.id] = s;
  const norm = s => s.toLowerCase().replace(/[^a-z0-9']/g, '');
  TL.SC = SC;
  TL.cue = (id, word, nth = 0) => { const s = SC[id]; let k = 0;
    for (const w of s.words) if (norm(w.w).startsWith(norm(word))) { if (k++ === nth) return s.start + w.t; } return null; };
  TL.part = (id, i) => SC[id].start + SC[id].part_t[i];
  TL.at = (t) => { let cur = TL.scenes[0]; for (const s of TL.scenes) if (s.start <= t + 1e-6) cur = s; return cur; };
  TL.talking = (t, spk) => { const s = TL.at(t); return s.words.some(w => (!spk || w.spk === spk) && t >= s.start + w.t && t <= s.start + w.e + 0.05) ? 1 : 0; };
  return TL;
}
