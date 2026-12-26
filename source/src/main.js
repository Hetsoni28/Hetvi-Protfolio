import * as T from 'three'
import * as G from './glsl.js'
import PL from './places.json'
import { ui } from './ui.js'
import * as sound from './sound.js'
const $ = s => document.querySelector(s), root = document.documentElement, still = matchMedia('(prefers-reduced-motion: reduce)').matches
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, k) => a + (b - a) * k, soft = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v) }
// ---- the way the boat goes: x, y
const way = new T.CatmullRomCurve3([[0, 0], [0, 12], [-3, 24], [-20, 42], [-42, 57], [-52, 72], [-48, 87], [-28, 103], [-8, 115], [0, 126], [0, 150], [0, 172], [6, 196], [10, 222], [5, 246], [0, 262], [0, 292], [0, 312], [-9, 335], [-14, 362], [-8, 385], [-1, 402], [0, 434], [0, 455], [9, 480], [12, 508], [6, 528], [0, 545], [0, 576], [0, 600], [7, 627], [16, 654], [20, 682], [18, 708], [11, 736], [4, 766], [0, 796], [0, 836]].map(([x, y]) => new T.Vector3(x, y, 0)), false, 'centripetal'); way.arcLengthDivisions = 1200
const YS = Array.from({ length: 3001 }, (_, i) => way.getPointAt(i / 3000).y), near = y => { let b = 0, m = 1e9; YS.forEach((v, i) => { const d = Math.abs(v - y); if (d < m) { m = d; b = i / 3000 } }); return b }
// the stops, and for each: where to look, how high, how dark, how thin the mist is
const STOPS = [0, near(66), near(121), near(260), near(386), near(534), near(684), 1], LOOK = [0, .62, -.10, .06, .10, -.05, -1.24, 0], RISE = [0, 0, 0, .035, .045, .055, .035, .03], RISE_T = [0, 0, 0, .02, .03, .04, -.27, 0], EV = [0, 0, 0, 0, .06, .66, .9, 1], THIN = [1, 1, 1, .85, .62, .60, .62, .55], N = STOPS.length
const lane = (a, s) => { const i = Math.min(N - 2, Math.floor(s)); return mix(a[i], a[i + 1], soft(.15, .85, s - i)) }
const along = v => { const i = Math.min(N - 2, Math.floor(v)); return mix(STOPS[i], STOPS[i + 1], soft(.10, .90, v - i)) }
let vw, vh, tall, gl, scene, cam, boat, sky, water, rt, small, cars, paper, ready = false, at = 0, pos = 0, spd = 0, last = 0, cur = -1, U
const act = [0, 0, 0, 0, 0, 0, 0, 0], TAKES = [0, 0, 9, 11, 0, 7, 0, 0], PIECES = {}
const uni = o => ({ eye: U.eye, t: U.t, tm: U.tm, FOG: U.FOG, SUN: U.SUN, ev: U.ev, thin: U.thin, lit4: U.lit4, ...o })
function mesh(b64, second) { // positions are packed small, this opens them
  const t = atob(b64), b = new ArrayBuffer(t.length), u = new Uint8Array(b); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i)
  const v = new DataView(b), n = v.getUint32(0, true), m = v.getUint32(4, true), lo = [8, 12, 16].map(i => v.getFloat32(i, true)), hi = [20, 24, 28].map(i => v.getFloat32(i, true)), g = new T.BufferGeometry(), P = new Float32Array(n * 3)
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) P[i * 3 + k] = lo[k] + (hi[k] - lo[k]) * v.getUint16(32 + i * 12 + k * 2, true) / 65535
  g.setAttribute('position', new T.BufferAttribute(P, 3))
  // Some phone chips only read values that start at every 4th byte, so nothing here may start in between
  if (second === 'uv') { const V = new Float32Array(n * 2), D = new Float32Array(n); for (let i = 0; i < n; i++) { const o = 38 + i * 12; V[i * 2] = v.getUint16(o, true) / 65535; V[i * 2 + 1] = v.getUint16(o + 2, true) / 65535; D[i] = v.getUint16(o + 4, true) / 65535 } g.setAttribute('uv', new T.BufferAttribute(V, 2)); g.setAttribute('kd', new T.BufferAttribute(D, 1)) }
  else { const K = new Uint8Array(n * 4), S = new Int8Array(n * 4); for (let i = 0; i < n; i++) { const o = 32 + i * 12; K[i * 4] = v.getUint8(o + 6); K[i * 4 + 1] = v.getUint8(o + 7); for (let k = 0; k < 3; k++) S[i * 4 + k] = v.getInt8(o + 8 + k) } g.setAttribute('kind', new T.BufferAttribute(K, 4)); g.setAttribute('nrm', new T.BufferAttribute(S, 4, true)) }
  g.setIndex(new T.BufferAttribute(new Uint32Array(b.slice(32 + n * 12, 32 + n * 12 + m * 4)), 1)); g.span = [lo[1], hi[1]]; return g
}
const many = (g, mat, list, tn) => { const o = new T.InstancedMesh(g, mat, list.length); g.setAttribute('tn', new T.InstancedBufferAttribute(new Float32Array(tn || list.map((_, i) => (i * .377 + .11) % 1)), 1)); list.forEach((m, i) => m && o.setMatrixAt(i, m)); o.frustumCulled = false; scene.add(o); return o }
const flat_ = (w, h, a = 1, b = 1) => { const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(w, h, a, b); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); return g }
const inst = (g, name, list, n) => g.setAttribute(name, new T.InstancedBufferAttribute(new Float32Array(list), n))
const pic = (src, wrap) => new Promise((ok, no) => new T.TextureLoader().load(src, t => { t.colorSpace = T.NoColorSpace; if (wrap) t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; ok(t) }, undefined, no))
async function build() {
  gl = new T.WebGLRenderer({ canvas: $('#river'), antialias: true, powerPreference: 'high-performance' }); gl.outputColorSpace = T.LinearSRGBColorSpace; gl.autoClear = false
  U = { eye: { value: new T.Vector3() }, t: { value: 0 }, tm: { value: 1 }, FOG: { value: new T.Vector3(.565, .625, .655) }, SUN: { value: new T.Vector3(.378428, .901019, .211739) }, ev: { value: 0 }, thin: { value: 1 }, lit4: { value: 0 } }; scene = new T.Scene(); cam = new T.PerspectiveCamera(60, 1, .1, 4000); cam.up.set(0, 0, 1)
  let done = 0; const step = p => p.then(r => { $('#wait i').style.width = ++done / 6 * 100 + '%'; return r }), get = n => fetch(n + '.json').then(r => r.json())
  const [W, S1, B1, skin, leaf, nm] = await Promise.all([get('world'), get('small'), get('boat'), pic('boat.webp'), pic('trees.webp'), pic('ripple.webp', true)].map(step)), bt = mesh(B1[0], 'uv')
  const mirror = { value: 0 }, mat = new T.ShaderMaterial({ vertexShader: G.WORLD_VS, fragmentShader: G.WORLD_FS, uniforms: uni({ mirror }), side: T.DoubleSide }); scene.mirror = mirror
  for (const k of ['banks', 'city', 'b1', 'b2', 'b3', 'b4', 'ghat']) { const m = new T.Mesh(mesh(W[k]), mat); m.frustumCulled = false; scene.add(m); PIECES[k] = m }
  { // railing posts on both banks
    const g = new T.BoxGeometry(.07, .07, 1.1), c = g.attributes.position.count, L = []; g.setAttribute('nrm', g.attributes.normal); g.setAttribute('kind', new T.BufferAttribute(new Uint8Array(c * 4).map((_, i) => i % 4 ? 0 : 1), 4))
    for (const sx of [-1, 1]) for (let y = -58; y < 1000; y += 2.2) { if (sx > 0 && y > PL.ghat[0] && y < PL.ghat[1]) continue; L.push(new T.Matrix4().makeTranslation(sx * 72.5, y, 3.65)); if (y < 900) L.push(new T.Matrix4().makeTranslation(sx * 88.4, y, 8.9)) }
    many(g, mat, L)
  }
  cars = [0, 1].map(k => many(mesh(W['car' + k]), mat, Array(14).fill(null), Array.from({ length: 14 }, (_, i) => (i * .291 + k * .17 + .08) % 1)))
  { // sheets on two ropes: before, they hang in any order. After, the best match is first.
    const g = flat_(1, 1, 6, 10), a = [], sc = [], n = 11
    for (const c of [0, 1]) { const S = Array.from({ length: n }, (_, i) => ((i * 7 + 3 + c) % n + .5) / n), o = S.map((_, i) => i).sort((x, y) => S[y] - S[x]), X = k => c * 31 + (k - (n - 1) / 2) * 2.46; S.forEach((v, i) => { a.push(X(i), X(o.indexOf(i)), c, 0); sc.push(.08 + v * .84) }) }
    inst(g, 'a4', a, 4); inst(g, 'sc', sc, 1); paper = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: G.PAPER_VS, fragmentShader: G.PAPER_FS, uniforms: uni({ mirror, k: { value: 0 } }), side: T.DoubleSide })); paper.frustumCulled = false; scene.add(paper)
  }
  { // soft light at every lamp and every diya
    const g = flat_(2, 2), L = [...PL.lamps.map(l => [...l, l[3] ? 1.5 : 1.9]), ...PL.diya.map(l => [l[0], l[1], l[2] + .06, 2, .30])]; inst(g, 'at', L.flatMap(l => l.slice(0, 4)), 4); inst(g, 'sz', L.map(l => l[4]), 1)
    const o = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: G.HALO_VS, fragmentShader: G.HALO_FS, uniforms: uni({ mirror }), side: T.DoubleSide, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor })); o.frustumCulled = false; o.renderOrder = 9; scene.add(o); PIECES.halo = o
  }
  sky = new T.Mesh(new T.BoxGeometry(2, 2, 2), new T.ShaderMaterial({ vertexShader: G.SKY_VS, fragmentShader: G.SKY_FS, uniforms: uni({ disc: { value: 1 } }), side: T.DoubleSide, depthWrite: false, depthFunc: T.LessEqualDepth })); sky.frustumCulled = false; sky.renderOrder = -5; scene.add(sky)
  { const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(1, 1).translate(0, .5, 0); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); const a = [], c = []; for (const [x, y, z, s, h, k] of PL.trees) { a.push(x, y, z, k); c.push(s, h) } g.setAttribute('at', new T.InstancedBufferAttribute(new Float32Array(a), 4)); g.setAttribute('sc', new T.InstancedBufferAttribute(new Float32Array(c), 2)); const o = new T.Mesh(g, new T.ShaderMaterial({ vertexShader: G.TREE_VS, fragmentShader: G.TREE_FS, uniforms: uni({ a: { value: leaf } }), side: T.DoubleSide })); o.frustumCulled = false; scene.add(o) }
  small = many(mesh(S1[0]), mat, Array(20).fill(null), [.1, .4, .9, .5, .2, .45, .7, .15, .95, .4, .3, .6, .05, .5, .38, .75, .2, .5, .9, .1])
  const inner = new T.Mesh(bt, new T.ShaderMaterial({ vertexShader: G.BOAT_VS, fragmentShader: G.BOAT_FS, uniforms: uni({ a: { value: skin } }), side: T.DoubleSide })); inner.frustumCulled = false; boat = new T.Group(); boat.rotation.order = 'ZXY'; boat.add(inner); scene.add(boat)
  rt = new T.WebGLRenderTarget(8, 8, { type: T.HalfFloatType, generateMipmaps: false })
  water = new T.Mesh(new T.PlaneGeometry(1600, 3200).translate(0, 1400, 0), new T.ShaderMaterial({ vertexShader: G.WATER_VS, fragmentShader: G.WATER_FS, uniforms: uni({ nm: { value: nm }, rf: { value: rt.texture }, VP: { value: new T.Matrix4() }, boat: { value: new T.Vector4(0, 0, 0, 1) }, go: { value: 0 } }) })); water.frustumCulled = false; scene.add(water)
}
// fourteen boats tied in rows near the first bridge. Five of them leave.
const FLEET = Array.from({ length: 14 }, (_, i) => ({ x: 5.2 + (i % 5) * 2.35 + (i > 9 ? 1.1 : 0), y: 134.5 + Math.floor(i / 5) * 6.4, a: Math.sin(i * 7.3) * .05, go: [3, 6, 8, 9, 12].indexOf(i), s: i * 1.9 })), TIED = [[-62.6, 70, .1], [-62.2, 90, -.06], [55.2, 663, .05], [54.4, 676, -.07], [54.8, 703, .1], [54.6, 713, -.04]]
const MM = new T.Matrix4(), QQ = new T.Quaternion(), EE = new T.Euler(), VV = new T.Vector3(), SS = new T.Vector3(1, 1, 1), put = (o, i, x, y, z, a, b, c) => { EE.set(a, b, c); o.setMatrixAt(i, MM.compose(VV.set(x, y, z), QQ.setFromEuler(EE), SS)) }
function fleet(t) {
  const d = act[2]; FLEET.forEach((b, i) => { const k = b.go < 0 ? 0 : soft(b.go * .13, b.go * .13 + .5, d) * (d * .5 + .5); put(small, i, b.x + k * (15 + b.go * 5), b.y + k * (-10 + b.go * 7), .16 + .02 * Math.sin(t * 1.1 + b.s), .018 * Math.sin(t * .9 + b.s), .03 * Math.sin(t * .7 + b.s * 1.7), -(b.a + k * (1.9 - b.go * .55) - .1 * Math.sin(t * .2 + i) * k)) })
  TIED.forEach(([x, y, a], j) => put(small, 14 + j, x, y, .16, 0, .03 * Math.sin(t * .8 + j), a)); small.instanceMatrix.needsUpdate = true
}
// cars keep left: the side near us goes to the left, the far side to the right
function traffic(t) {
  const on = pos > STOPS[3] && pos < STOPS[5]; cars.forEach(c => { c.visible = on }); if (!on) return
  for (let i = 0; i < 27; i++) { const l = Math.floor(i / 9), k = i % 9, L = 236, x = ((k * L / 9 + l * 11 + Math.sin(k * 5.1 + l * 2) * 6.5 + (still ? 0 : t * [7.4, 9.2, 8.6][l])) % L + L) % L - L / 2; put(cars[i % 2], i >> 1, l < 2 ? -x : x, 434 + [-6.6, -3.5, 3.6][l], 8.72, 0, 0, l < 2 ? Math.PI : 0) }
  cars.forEach(c => { c.instanceMatrix.needsUpdate = true })
}
const mc = new T.PerspectiveCamera(); mc.up.set(0, 0, 1)
function draw(t) {
  const u = clamp(pos), p = way.getPointAt(u), f = way.getTangentAt(u), hd = Math.atan2(f.x, f.y), bob = still ? 0 : 1, go = clamp(Math.abs(spd) * 80)
  const roll = bob * (.012 * Math.sin(t * .83) + .008 * Math.sin(t * 1.37 + 1)), pit = bob * (.008 * Math.sin(t * .97 + 2) + .010 * go * Math.sin(t * 1.9)) + .006 * go, up = bob * (.018 * Math.sin(t * .9) + .008 * Math.sin(t * 1.7))
  boat.position.set(p.x, p.y, up); boat.rotation.set(pit, roll, -hd); const s = clamp(at, 0, N - 1), i = Math.min(N - 2, Math.floor(s)), a = s - i < .5 ? mix(LOOK[i], 0, soft(.02, .45, s - i)) : mix(0, LOOK[i + 1], soft(.55, .98, s - i)), yaw = hd - a, ev = lane(EV, s)
  cam.position.set(p.x, p.y, 1.42 + up); cam.up.set(Math.cos(hd) * roll * .5, -Math.sin(hd) * roll * .5, 1).normalize(); const el = (tall ? .035 : .0087) + pit * .6 + lane(tall ? RISE_T : RISE, s); cam.lookAt(p.x + Math.sin(yaw), p.y + Math.cos(yaw), 1.42 + up + Math.tan(el)); cam.updateMatrixWorld()
  U.ev.value = ev; U.thin.value = lane(THIN, s); U.FOG.value.set(mix(.565, .135, ev), mix(.625, .178, ev), mix(.655, .235, ev)); U.lit4.value = act[5] * 1.06; paper.material.uniforms.k.value = act[3]; paper.visible = p.y > 110 && p.y < 320
  for (const k in PIECES) { const q = PIECES[k].geometry.span; if (q) PIECES[k].visible = q[1] > p.y - 70 && q[0] < p.y + 560 } PIECES.halo.visible = ev > .2; fleet(t); traffic(t)
  U.eye.value.copy(cam.position); U.t.value = t; const W = water.material.uniforms; W.boat.value.set(p.x, p.y, Math.sin(hd), Math.cos(hd)); W.go.value = go; W.VP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)
  // the world upside down, for the reflection
  mc.projectionMatrix.copy(cam.projectionMatrix); mc.matrixAutoUpdate = false; MM.makeScale(1, 1, -1); mc.matrixWorld.multiplyMatrices(MM, cam.matrixWorld); mc.matrixWorldInverse.copy(mc.matrixWorld).invert(); mc.matrixWorldAutoUpdate = false
  const disc = sky.material.uniforms.disc; U.tm.value = 0; disc.value = 0; scene.mirror.value = 1; water.visible = boat.visible = false; gl.setRenderTarget(rt); gl.clear(); gl.render(scene, mc); gl.setRenderTarget(null)
  water.visible = boat.visible = true; scene.mirror.value = 0; disc.value = 1; U.tm.value = 1; gl.clear(); gl.render(scene, cam); sound.mood(ev, go)
}
let q = 1, slow = 0, frames = 0
function size() {
  vw = innerWidth; vh = innerHeight; tall = vw / vh < .8; root.classList.toggle('tall', tall); if (!gl || !rt) return; const r = Math.min(devicePixelRatio || 1, tall ? 1.75 : 1.5) * q; gl.setPixelRatio(r); gl.setSize(vw, vh, false); rt.setSize(Math.round(vw * r * .5), Math.round(vh * r * .5))
  const v = tall ? 2 * Math.atan(.5 * 36 / 24) : 2 * Math.atan(.5 * 36 / 26 * vh / vw); cam.fov = clamp(v * 180 / Math.PI, 30, 72); cam.aspect = vw / vh; cam.updateProjectionMatrix()
  // the sun stays inside the picture, also on a narrow phone
  const side = Math.min(.3977, Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect) * .56); U.SUN.value.set(Math.sin(side) * .97733, Math.cos(side) * .97733, .211739)
}
const seg = () => Math.max(1, vh * 1.35), CARD = document.querySelectorAll('.card'), DOTS = document.querySelectorAll('.stops a')
function show() { const i = Math.round(at), on = Math.abs(at - i) < .30 ? i : -1; if (on === cur) return; cur = on; CARD.forEach((c, k) => { c.classList.toggle('on', k === on); c.inert = k !== on }); if (on >= 0) DOTS.forEach((d, k) => k === on ? d.setAttribute('aria-current', 'true') : d.removeAttribute('aria-current')); root.classList.toggle('sail', on !== 0) }
const go = i => scrollTo({ top: clamp(i, 0, N - 1) * seg(), behavior: still ? 'instant' : 'smooth' })
function frame(now) {
  requestAnimationFrame(frame); if (!ready || document.hidden || root.classList.contains('covered')) { last = now; return } const dt = Math.min(.06, (now - last) / 1000); last = now; if (dt <= 0) return
  const want = clamp(scrollY / seg(), 0, N - 1); at += clamp((want - at) * (still ? 1 : 1 - Math.exp(-dt * 3.2)), still ? -9 : -dt * 1.5, still ? 9 : dt * 1.5); const was = pos; pos = along(at); spd = mix(spd, (pos - was) / Math.max(dt, .001), 1 - Math.exp(-dt * 4))
  for (const k of [2, 3, 5]) act[k] = clamp(act[k] + (at > k - .22 ? dt / TAKES[k] : -dt / 3)); show(); draw(now / 1000)
  if (++frames > 40 && !window.__test) { slow = mix(slow, dt, .05); if (slow > .036 && q > .62) { q *= .82; slow = .016; frames = 0; size() } }
}
document.querySelectorAll('[data-go]').forEach(b => b.onclick = e => { e.preventDefault(); go(+b.dataset.go) }); addEventListener('resize', size)
addEventListener('keydown', e => { if (root.classList.contains('open')) return; const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); go(Math.round(at) + d) } })
ui(sound); show()
; (async () => { try { size(); await build(); $('#walk').style.height = (N - 1) * 135 + 100 + 'vh'; size(); ready = true; at = clamp(scrollY / seg(), 0, N - 1); pos = along(at); last = performance.now(); requestAnimationFrame(frame); root.classList.add('go') } catch (e) { console.error(e); root.classList.add('go', 'flat'); CARD.forEach(c => { c.inert = false }) } })()
window.__site = { go, set(v, tt = 20, d = null) { at = v; pos = along(v); spd = 0; if (d != null) act.fill(d); show(); draw(tt) }, stop() { ready = false }, get ready() { return ready }, get at() { return at } }
