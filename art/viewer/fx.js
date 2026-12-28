// effects.json 재생기. 시각 t만 주면 그 순간의 모습을 바로 계산함(상태 없음). 유니티의 SkillEffectPlayer.cs와 같은 계산식.
import * as THREE from 'three';
const rnd = (i, s) => { const v = Math.sin(i * 12.9898 + s * 78.233) * 43758.5453; return v - Math.floor(v); };
const mix = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2, RAD = Math.PI / 180;
const ease = (t, e) => e === 'o' ? 1 - (1 - t) ** 3 : e === 'q' ? 1 - (1 - Math.min(1, t * 6)) ** 3 : e === 'b' ? (t < .25 ? 1 - (1 - t * 4) ** 3 : 1) : e === 'i' ? t * t : t;
const env = (t, L, fi = 0, fo) => Math.min(1, fi ? t / fi : 1, fo === undefined ? (1 - t / L) * 2 : fo ? (L - t) / fo : 1);
const hex = {}; const rgb = h => hex[h] ||= [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export class FxRenderer {
  constructor(scene, textures) {
    this.scene = scene; this.tex = textures; this.batches = {}; this.domes = []; this.group = new THREE.Group(); scene.add(this.group);
    this.sphere = new THREE.SphereGeometry(1, 40, 24); this.R = V(); this.U = V(); this.F = V();
  }
  batch(tex, add) {
    const k = tex + add; if (this.batches[k]) return this.batches[k];
    const N = 1200, g = new THREE.BufferGeometry(), idx = new Uint16Array(N * 6), uv = new Float32Array(N * 8);
    for (let i = 0; i < N; i++) { idx.set([0, 1, 2, 0, 2, 3].map(x => x + i * 4), i * 6); uv.set([0, 0, 1, 0, 1, 1, 0, 1], i * 8); }
    g.setIndex(new THREE.BufferAttribute(idx, 1)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    const pos = new THREE.BufferAttribute(new Float32Array(N * 12), 3), col = new THREE.BufferAttribute(new Float32Array(N * 16), 4); g.setAttribute('position', pos); g.setAttribute('color', col);
    const m = new THREE.ShaderMaterial({ uniforms: { map: { value: this.tex[tex] } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      vertexShader: 'attribute vec4 color;varying vec4 c;varying vec2 u;void main(){c=color;u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'uniform sampler2D map;varying vec4 c;varying vec2 u;void main(){vec4 t=texture2D(map,u);float a=t.a*c.a;gl_FragColor=vec4(t.rgb*c.rgb*a,a*'+(add ? '.6' : '1.')+');}' });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = add ? 3 : 2; this.group.add(mesh);
    return this.batches[k] = { mesh, pos, col, n: 0, N };
  }
  quad(tex, add, c, ax, ay, col, a, fl) { // ax, ay: 반폭 벡터, fl: 좌우 반전할 축인지
    const b = this.batch(tex, add ? 1 : 0); if (b.n >= b.N || a <= .003) return; const i = b.n++, p = b.pos.array, q = b.col.array, s = fl ? -1 : 1; let o = i * 12, w = i * 16;
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { p[o++] = -c.x + s * (ax.x * u + ay.x * v); p[o++] = c.y + ax.y * u + ay.y * v; p[o++] = c.z + ax.z * u + ay.z * v; q[w++] = col[0]; q[w++] = col[1]; q[w++] = col[2]; q[w++] = a; }
  }
  dome(d, r, a) {
    let m = this.domes[this.nd]; if (!m) { m = new THREE.Mesh(this.sphere, new THREE.ShaderMaterial({ uniforms: { c: { value: new THREE.Color() }, a: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec3 n,e;varying float h;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;e=-p.xyz;h=(modelMatrix*vec4(position,1.)).y;gl_Position=projectionMatrix*p;}',
      fragmentShader: 'uniform vec3 c;uniform float a;varying vec3 n,e;varying float h;void main(){if(h<.02)discard;float f=pow(1.-abs(dot(normalize(n),normalize(e))),2.4);gl_FragColor=vec4(c,a*(f*.95+.05)+a*.5*exp(-h*9.));}' })); m.renderOrder = 4; this.domes.push(m); this.group.add(m); }
    this.nd++; m.visible = true; m.position.set(-d.x, d.y, d.z); m.scale.setScalar(r); return m.material.uniforms;
  }
  // 한 효과의 시각 t를 그림. base는 시전자 위치
  draw(fx, t, cam, base) {
    for (const k in this.batches) this.batches[k].n = 0; for (const m of this.domes) m.visible = false; this.nd = 0; this.shake = 0;
    cam.matrixWorld.extractBasis(this.R, this.U, this.F); this.cam = V(-cam.position.x, cam.position.y, cam.position.z);
    if (fx) for (const [i, e] of fx.entries()) { const u = t - e.t; if (u < 0) continue; const o = e.follow ? base : { x: 0, y: 0, z: 0 }; e.k === 'q' ? this.q(e, u, o) : e.k === 'p' ? this.p(e, u, o, i) : e.k === 'arc' ? this.arc(e, u, o) : e.k === 'dome' ? this.dm(e, u, o) : u < e.life && (this.shake = Math.max(this.shake, e.a * (1 - u / e.life))); }
    for (const k in this.batches) { const b = this.batches[k]; b.mesh.geometry.setDrawRange(0, b.n * 6); b.mesh.visible = b.n > 0; b.pos.needsUpdate = b.col.needsUpdate = true; }
  }
  path(e, f, o) { const a = e.at, b = e.to; return b ? V(mix(a[0], b[0], f) + o.x, mix(a[1], b[1], f) + (e.arc || 0) * 4 * f * (1 - f) + o.y, mix(a[2], b[2], f) + o.z) : V(a[0] + o.x, a[1] + o.y, a[2] + o.z); }
  q(e, u, o) {
    if (u > e.life) return; const f = u / e.life, s = mix(e.s[0], e.s[1], ease(f, e.ease)) * (e.ease === 'b' ? ease(f, 'b') : 1) / 2, w = s * (e.asp || 1); const c = this.path(e, ease(f, e.mt), o); let yaw = 0;
    if (e.orbit) { const a = ((e.orbit.ph || 0) + e.orbit.spd * u) * RAD; c.x += Math.sin(a) * e.orbit.r; c.z += Math.cos(a) * e.orbit.r; yaw = a + Math.PI / 2; }
    if (e.rise) c.y -= e.rise * (1 - Math.min(1, u / .22)) ** 2; if (e.wob) c.y += Math.sin(u * 5 + c.x * 3) * e.wob;
    const tex = e.frames ? e.frames[Math.floor(u * 14) % e.frames.length] : e.tex, col = rgb(e.c), A = (e.a ?? 1) * Math.max(0, env(u, e.life, e.fi, e.fo)), r = ((e.rot || 0) + (e.spin || 0) * u) * RAD, cr = Math.cos(r), sr = Math.sin(r); let X, Y;
    if (e.f === 'cam') { c.y = Math.max(c.y, s * Math.abs(this.U.y) * .92); X = this.R; Y = this.U; return this.quad(tex, e.add, c, V().addScaledVector(X, cr * w).addScaledVector(Y, sr * w), V().addScaledVector(X, -sr * s).addScaledVector(Y, cr * s), col, A, false); }
    if (e.f === 'fly') { Y = V(Math.sin(yaw), 0, Math.cos(yaw)); X = Y.clone().cross(V().subVectors(this.cam, c).normalize()).normalize(); X.lerp(V(Math.cos(yaw), 0, -Math.sin(yaw)), .45).normalize(); }
    else if (e.f === 'gnd') { const a = yaw - r; X = V(Math.cos(a), 0, -Math.sin(a)); Y = V(Math.sin(a), 0, Math.cos(a)); }
    else if (e.f === 'fwd') { X = V(cr, sr, 0); Y = V(-sr, cr, 0); }
    else if (e.f === 'rad' || e.f === 'tan') { const a = Math.atan2(e.at[0], e.at[2]); X = V(Math.cos(a), 0, -Math.sin(a)); Y = V(0, 1, 0); }
    else { const d = e.d ? V(...e.d) : V(e.to[0] - e.at[0], e.to[1] - e.at[1], e.to[2] - e.at[2]); d.normalize(); if (e.f === 'dive') { Y = d; X = d.clone().cross(V().subVectors(this.cam, c)).normalize(); } else { X = d; Y = V().subVectors(this.cam, c).cross(d).normalize(); } }
    this.quad(tex, e.add, c, X.multiplyScalar(w), Y.multiplyScalar(s), col, A, true);
  }
  p(e, u, o, seed) {
    if (u > e.dur + e.life[1]) return; const c0 = rgb(e.c), c1 = rgb(e.c1), k = e.drag || 0;
    for (let i = 0; i < e.n; i++) {
      const h = j => rnd(i + 1, seed + j * 7.13), tb = e.dur * (i + h(0) * .8) / e.n, a = u - tb, L = mix(e.life[0], e.life[1], h(1)); if (a < 0 || a > L) continue; const f = a / L, c = this.path(e, e.dur ? tb / e.dur : 0, o);
      const th = (e.half ? h(2) * Math.PI - Math.PI / 2 : h(2) * TAU), cz = h(3) * 2 - 1, sz = Math.sqrt(1 - cz * cz), out = V(Math.sin(th) * sz, cz, Math.cos(th) * sz), fl = V(Math.sin(th), 0, Math.cos(th)); let q = V(), v;
      if (e.shape === 'disc') q = fl.clone().multiplyScalar(e.r * Math.sqrt(h(4))); else if (e.shape === 'ring') q = fl.clone().multiplyScalar(e.r); else if (e.shape === 'sph') q = out.clone().multiplyScalar(e.r); else if (e.shape === 'line') q = V((h(4) * 2 - 1) * e.r);
      const sp = mix(e.v[0], e.v[1], h(5)), D = e.dir;
      if (D === 'out') { v = e.shape === 'ring' || e.shape === 'disc' ? V(fl.x, Math.abs(cz) * .8, fl.z) : out; } else if (D === 'flat') v = fl; else if (D === 'up') v = V(0, 1, 0); else if (D === 'down') v = V(fl.x * .3, -1, fl.z * .3); else if (D === 'in') v = out.clone().negate(); else if (D === 'tan') v = V(fl.z, 0, -fl.x); else { const g = Math.tan((e.sprd || 5) * RAD); v = V(out.x * g, out.y * g, 1); }
      v = v.clone().multiplyScalar(sp); v.y += (e.up || 0) * (.5 + h(6)); const d = k ? (1 - Math.exp(-k * a)) / k : a; if (D === 'in') { const m = Math.min(d, e.r / Math.max(sp, .01)); c.add(q).addScaledVector(v, m); } else c.add(q).addScaledVector(v, d); c.y -= (e.g || 0) * a * a / 2; if (c.y < .03) c.y = .03;
      const s = mix(e.s[0], e.s[1], f) * (.7 + .6 * h(7)) / 2, A = (e.a ?? 1) * Math.min(1, f * 8, (1 - f) * 2.2), col = [0, 1, 2].map(j => mix(c0[j], c1[j], Math.min(1, f * 1.6)));
      if (e.st) { v.y -= (e.g || 0) * a; v.normalize(); const Y = V().subVectors(this.cam, c).cross(v).normalize().multiplyScalar(s * .28); this.quad(e.tex, e.add, c, v.multiplyScalar(s), Y, col, A, true); }
      else { c.y = Math.max(c.y, s * Math.abs(this.U.y) * .85); const r = (e.spin ? (h(8) * 360 + e.spin * (h(9) > .5 ? 1 : -1) * a) : e.tex === 'smoke' ? h(8) * 360 + a * 25 : 0) * RAD, cr = Math.cos(r) * s, sr = Math.sin(r) * s; this.quad(e.tex, e.add, c, V().addScaledVector(this.R, cr).addScaledVector(this.U, sr), V().addScaledVector(this.R, -sr).addScaledVector(this.U, cr), col, A, false); }
    }
  }
  arc(e, u, o) {
    if (u > e.life) return; const f = u / e.life, head = Math.min(1, ease(Math.min(1, f * 1.7), 'o')) * (1 + 0), fade = Math.min(1, (1 - f) * 2.5), N = 26, b = this.batch('soft', 1), c0 = rgb(e.c), c1 = rgb(e.c1), ti = e.tilt * RAD, p = b.pos.array, q = b.col.array;
    const P = (g, r) => { const a = mix(e.a0, e.a1, g) * RAD, x = Math.sin(a) * r, z = Math.cos(a) * r; return [-(e.at[0] + o.x + x * Math.cos(ti)), e.at[1] + o.y + x * Math.sin(ti), e.at[2] + o.z + z]; };
    const al = g => { const d = (head - g) / Math.min(e.tail, 1.5); return d < 0 ? 0 : Math.max(0, 1 - d) * fade; };
    if (!this.arcB) { this.arcB = this.batch('_arc', 1); } const B = this.arcB, pa = B.pos.array, ca = B.col.array, uvA = B.mesh.geometry.attributes.uv;
    for (let j = 0; j < N; j++) for (const [r0, r1, k0, k1, cc] of [[-1, .25, 0, 1, c0], [.25, .62, 1, 1, c1], [.62, 1, 1, 0, c0]]) {
      if (B.n >= B.N) return; const g0 = j / N, g1 = (j + 1) / N, A0 = al(g0), A1 = al(g1); if (A0 + A1 <= 0) continue; const i = B.n++, W = g => e.w * (.25 + .75 * Math.sin(Math.PI * Math.min(1, g * .9 + .08))) * .6, a = [P(g0, e.r + r0 * W(g0)), P(g1, e.r + r0 * W(g1)), P(g1, e.r + r1 * W(g1)), P(g0, e.r + r1 * W(g0))], AA = [A0 * k0, A1 * k0, A1 * k1, A0 * k1];
      a.forEach((v, m) => { pa.set(v, i * 12 + m * 3); ca.set([...cc, AA[m] * .9], i * 16 + m * 4); }); }
  }
  dm(e, u, o) { if (u > e.life) return; let r = mix(e.r[0], e.r[1], ease(u / e.life, 'o')); if (e.grow) r *= 1 - (1 - Math.min(1, u / e.grow)) ** 3; const m = this.dome(V(e.at[0] + o.x, e.at[1] + o.y, e.at[2] + o.z), Math.max(.01, r), 0); m.c.value.setRGB(...rgb(e.c)); m.a.value = e.a * Math.max(0, env(u, e.life, e.fi, e.fo)); }
}
