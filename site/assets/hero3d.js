// Aisle & Acre hero: the Sussex Downs at dusk, every venue a lit window. Desktop only; loaded after first paint.
import * as THREE from './three.module.min.js';

export async function mount(box, terrainUrl) {
  const T = await (await fetch(terrainUrl)).json();
  const W = T.w, H = T.h, GW = T.gw, GH = T.gh;
  const raw = Uint8Array.from(atob(T.heights), (c) => c.charCodeAt(0));
  const EXAG = 52;
  const hAt = (x, z) => {
    const i = Math.max(0, Math.min(GW - 1, Math.round(x / W * (GW - 1)))), j = Math.max(0, Math.min(GH - 1, Math.round(z / H * (GH - 1))));
    return raw[j * GW + i] / 200 * EXAG;
  };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const now = new Date(), m = now.getMonth(), d = now.getDate();
  const winter = m === 11 || m === 0 || m === 1; // Dec to Feb: snow falls

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const canvas = renderer.domElement; canvas.setAttribute('aria-hidden', 'true');
  box.appendChild(canvas);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0x0f191b, 520, 1500);

  // terrain, coloured like chalk downland after sunset
  const geo = new THREE.PlaneGeometry(W, H, GW - 1, GH - 1); geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position, cols = new Float32Array(pos.count * 3);
  const low = new THREE.Color(0x22332f), mid = new THREE.Color(0x35503f), high = new THREE.Color(0x5d7563), chalk = new THREE.Color(0xa9b4a0), c = new THREE.Color();
  for (let k = 0; k < pos.count; k++) {
    const i = k % GW, j = Math.floor(k / GW), v = raw[j * GW + i];
    pos.setY(k, v ? v / 200 * EXAG : -3);
    const t = v / 200;
    if (!v) c.set(0x0d1618);
    else if (t < 0.25) c.copy(low).lerp(mid, t / 0.25);
    else if (t < 0.6) c.copy(mid).lerp(high, (t - 0.25) / 0.35);
    else c.copy(high).lerp(chalk, Math.min(1, (t - 0.6) / 0.4));
    if (winter && t > 0.45) c.lerp(new THREE.Color(0xc9d0cc), Math.min(0.55, (t - 0.45) * 1.4)); // frost on the high Downs
    cols[k * 3] = c.r; cols[k * 3 + 1] = c.g; cols[k * 3 + 2] = c.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(cols, 3)); geo.computeVertexNormals();
  scene.add(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0 })));
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(W * 4, H * 6), new THREE.MeshStandardMaterial({ color: 0x14262b, roughness: 0.25, metalness: 0.2 }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = 0.3; scene.add(sea);

  scene.add(new THREE.HemisphereLight(0x9fb4c6, 0x131c17, 1.15));
  const moon = new THREE.DirectionalLight(0xc8d6e6, 1.1); moon.position.set(380, 300, -260); scene.add(moon);
  const dusk = new THREE.DirectionalLight(0xe8a868, 0.55); dusk.position.set(-500, 80, 300); scene.add(dusk);

  // a soft glow texture for each venue's light
  const glowTex = (() => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d');
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    r.addColorStop(0, 'rgba(255,236,190,1)'); r.addColorStop(0.18, 'rgba(255,205,120,.85)'); r.addColorStop(0.45, 'rgba(230,160,70,.25)'); r.addColorStop(1, 'rgba(230,160,70,0)');
    g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
  })();

  const lights = [], group = new THREE.Group(); scene.add(group);
  const stemGeo = new THREE.CylinderGeometry(0.35, 0.35, 1, 6), coreGeo = new THREE.SphereGeometry(2.6, 16, 12);
  T.venues.forEach((v, n) => {
    const g = new THREE.Group(), y = Math.max(0, hAt(v.x, v.z));
    const stem = new THREE.Mesh(stemGeo, new THREE.MeshBasicMaterial({ color: 0xe7c27a, transparent: true, opacity: 0.35 })); stem.scale.y = 22; stem.position.y = y + 11;
    const core = new THREE.Mesh(coreGeo, new THREE.MeshBasicMaterial({ color: 0xffe2a8 })); core.position.y = y + 23;
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    halo.scale.setScalar(26); halo.position.y = y + 23;
    const pool = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending }));
    pool.scale.set(40, 40, 1); pool.position.y = y + 1;
    g.add(stem, core, halo, pool); g.position.set(v.x - W / 2, 0, v.z - H / 2);
    core.userData = v; halo.userData = { phase: n * 1.7, base: 26 }; g.userData = v; group.add(g); lights.push({ core, halo });
  });

  // snow, December to February
  let snow = null;
  if (winter) {
    const N = reduce ? 0 : 900, sp = new Float32Array(N * 3), vel = new Float32Array(N);
    for (let i = 0; i < N; i++) { sp[i * 3] = (Math.random() - 0.5) * W * 1.3; sp[i * 3 + 1] = Math.random() * 260; sp[i * 3 + 2] = (Math.random() - 0.5) * H * 2; vel[i] = 6 + Math.random() * 10; }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    snow = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xf2f4f0, size: 1.7, transparent: true, opacity: 0.8, depthWrite: false }));
    snow.userData.vel = vel; scene.add(snow);
  }

  // town names as HTML, positioned each frame
  const labels = T.towns.filter((t) => ['Chichester', 'Brighton', 'Lewes', 'Eastbourne', 'Hastings', 'Horsham', 'Midhurst', 'Rye', 'Haywards Heath'].includes(t.name)).map((t) => {
    const el = document.createElement('span'); el.className = 'h3-town'; el.textContent = t.name; box.appendChild(el);
    return { el, p: new THREE.Vector3(t.x - W / 2, hAt(t.x, t.z) + 5, t.z - H / 2) };
  });
  const tip = document.createElement('div'); tip.className = 'map-tip h3-tip'; tip.hidden = true; box.appendChild(tip);

  const camera = new THREE.PerspectiveCamera(30, 2, 1, 4000);
  const target = new THREE.Vector3(-W * 0.17, 0, -10); // frame the Downs to the right of the headline
  let az = -0.35, pol = 1.02, dist = 640, dragging = false, lastX = 0, lastY = 0, idle = 3;
  const place = () => { camera.position.set(target.x + dist * Math.sin(pol) * Math.sin(az), target.y + dist * Math.cos(pol), target.z + dist * Math.sin(pol) * Math.cos(az)); camera.lookAt(target); };
  const size = () => { const w = box.clientWidth, h = box.clientHeight || 600; renderer.setSize(w, h, false); camera.aspect = w / h; dist = w / h > 1.9 ? 600 : 700; camera.updateProjectionMatrix(); };
  new ResizeObserver(size).observe(box); size();

  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let hover = null, downAt = null;
  const cores = lights.map((l) => l.core);
  const pick = (e) => {
    const r = canvas.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.params.Points = { threshold: 4 }; ray.setFromCamera(ndc, camera);
    let best = null, bd = 1e9; // nearest light to the pointer ray, generous for small targets
    for (const c of cores) { const p = c.getWorldPosition(new THREE.Vector3()); const dd = ray.ray.distanceToPoint(p); if (dd < 9 && dd < bd) { bd = dd; best = c; } }
    return best;
  };
  canvas.addEventListener('pointerdown', (e) => { dragging = true; lastX = e.clientX; lastY = e.clientY; downAt = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointerup', (e) => {
    dragging = false;
    if (downAt && Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) < 5) { const h = pick(e); if (h) location.href = 'venues/' + h.userData.slug + '.html'; }
    downAt = null;
  });
  canvas.addEventListener('pointermove', (e) => {
    if (dragging) { az -= (e.clientX - lastX) * 0.004; pol = Math.min(1.18, Math.max(0.7, pol - (e.clientY - lastY) * 0.003)); lastX = e.clientX; lastY = e.clientY; idle = 0; return; }
    const h = pick(e); canvas.style.cursor = h ? 'pointer' : 'grab';
    if (h !== hover) { if (hover) hover.scale.setScalar(1); hover = h; if (h) h.scale.setScalar(1.6); }
    if (h) {
      const r = box.getBoundingClientRect(), v = h.userData;
      tip.innerHTML = ''; const b = document.createElement('b'); b.textContent = v.name; const s = document.createElement('span'); s.textContent = v.town + ' · ' + v.label; tip.append(b, s);
      tip.style.left = Math.min(Math.max(e.clientX - r.left, 130), r.width - 130) + 'px'; tip.style.top = (e.clientY - r.top - 16) + 'px'; tip.hidden = false;
    } else tip.hidden = true;
  });
  canvas.addEventListener('pointerleave', () => { tip.hidden = true; if (hover) { hover.scale.setScalar(1); hover = null; } });

  let running = false, t0 = performance.now(), clock = 0;
  const v3 = new THREE.Vector3();
  const frame = (t) => {
    if (!running) return;
    const dt = Math.min(0.05, (t - t0) / 1000); t0 = t; idle += dt; clock += dt;
    if (!reduce && !dragging && idle > 2.5) az += dt * 0.028;
    if (!reduce) for (const l of lights) { const s = l.halo.userData.base * (0.86 + 0.14 * Math.sin(clock * 1.6 + l.halo.userData.phase)); l.halo.scale.setScalar(s); }
    if (snow) {
      const a = snow.geometry.attributes.position, vel = snow.userData.vel;
      for (let i = 0; i < vel.length; i++) { let y = a.getY(i) - vel[i] * dt; if (y < 0) y = 260; a.setY(i, y); a.setX(i, a.getX(i) + Math.sin(clock + i) * dt * 3); }
      a.needsUpdate = true;
    }
    place(); renderer.render(scene, camera);
    const r = box.clientWidth, h = box.clientHeight;
    for (const l of labels) { v3.copy(l.p).project(camera); l.el.style.transform = `translate(${((v3.x + 1) / 2 * r).toFixed(1)}px, ${((1 - v3.y) / 2 * h).toFixed(1)}px) translate(-50%, -100%)`; const lx = (v3.x + 1) / 2; l.el.style.opacity = v3.z < 1 && lx > 0.5 ? '' : '0'; }
    requestAnimationFrame(frame);
  };
  new IntersectionObserver((es) => {
    const vis = es[0].isIntersecting;
    if (vis && !running) { running = true; t0 = performance.now(); requestAnimationFrame(frame); }
    if (!vis) running = false;
  }).observe(box);
  return true;
}
