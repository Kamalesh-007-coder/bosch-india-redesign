/* 3D hero: a large fan of thin glass cards with real Bosch work images. */
import * as THREE from "three";
import { RoomEnvironment } from "./assets/vendor/RoomEnvironment.js";

const IMAGES = [
  "images/mobility.webp",
  "images/at-home.webp",
  "images/industry.webp",
  "images/responsibility.webp",
  "images/careers.webp",
];

const CARD_W = 2.0;
const CARD_H = 1.125;
const CARD_R = 0.1;
const CARD_D = 0.045;

function roundedRectShape(w, h, r) {
  const s = new THREE.Shape();
  const x = -w / 2;
  const y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y);
  s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h);
  s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r);
  s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

export async function initHero(canvas) {
  const renderer = new THREE.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: false,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 60);
  camera.position.set(0, 0, 9);

  // Soft environment reflections for the glass.
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envRT = pmrem.fromScene(new RoomEnvironment(), 0.04);
  scene.environment = envRT.texture;

  // Warm lights: oxblood ground bounce, white key, terracotta rim.
  const hemi = new THREE.HemisphereLight(0xfff1e6, 0x4a1a14, 0.9);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xffffff, 2.2);
  key.position.set(-4, 5, 6);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xffb48a, 1.7);
  rim.position.set(5, -2, -3);
  scene.add(rim);
  const warmPoint = new THREE.PointLight(0xff9d6b, 1.2, 12, 2);
  warmPoint.position.set(2.4, -1.6, 2.2);
  scene.add(warmPoint);

  // Textures (already compressed WebP, about 15-50 KB each).
  const loader = new THREE.TextureLoader();
  const textures = await Promise.all(IMAGES.map((src) => loader.loadAsync(src)));
  const maxAniso = Math.min(4, renderer.capabilities.getMaxAnisotropy());
  textures.forEach((t) => {
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = maxAniso;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.magFilter = THREE.LinearFilter;
  });

  // One shared card geometry with rounded corners and thickness.
  const geometry = new THREE.ExtrudeGeometry(roundedRectShape(CARD_W, CARD_H, CARD_R), {
    depth: CARD_D,
    bevelEnabled: true,
    bevelThickness: 0.012,
    bevelSize: 0.012,
    bevelSegments: 2,
    curveSegments: 10,
  });
  geometry.translate(0, 0, -CARD_D / 2);

  // ExtrudeGeometry UVs are in world units: remap to 0..1 so photos fit the card.
  const pos = geometry.attributes.position;
  const uv = geometry.attributes.uv;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    uv.setXY(i, (x + CARD_W / 2) / CARD_W, (y + CARD_H / 2) / CARD_H);
  }
  uv.needsUpdate = true;

  const fan = new THREE.Group();
  const cards = [];
  const ANGLES = [-0.5, -0.25, 0, 0.25, 0.5];
  const RADIUS = 2.9;
  const PIVOT_Y = -2.55;

  textures.forEach((texture, i) => {
    const glassPhoto = new THREE.MeshStandardMaterial({
      map: texture,
      roughness: 0.34,
      metalness: 0,
      transparent: true,
      opacity: 0.96,
      envMapIntensity: 0.8,
      side: THREE.FrontSide,
    });
    const glassEdge = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.12,
      metalness: 0.2,
      transparent: true,
      opacity: 0.65,
      envMapIntensity: 1.6,
    });

    const card = new THREE.Mesh(geometry, [glassPhoto, glassEdge]);
    const a = ANGLES[i];
    card.position.set(Math.sin(a) * RADIUS, PIVOT_Y + Math.cos(a) * RADIUS, i * 0.05);
    card.rotation.z = -a * 0.9;
    card.userData.baseX = card.position.x;
    card.userData.baseY = card.position.y;
    card.userData.baseRZ = card.rotation.z;
    card.userData.baseZ = card.position.z;
    card.userData.phase = i * 0.7;
    fan.add(card);
    cards.push(card);
  });

  // A thin glass rim behind the stack gives a clean edge highlight.
  const rimGeo = new THREE.ExtrudeGeometry(
    roundedRectShape(CARD_W * 1.03, CARD_H * 1.05, CARD_R * 1.2),
    { depth: 0.01, bevelEnabled: false, curveSegments: 10 }
  );
  rimGeo.translate(0, 0, -0.3);
  const rimMesh = new THREE.Mesh(
    rimGeo,
    new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.12 })
  );
  rimMesh.position.set(0, PIVOT_Y + RADIUS, -0.05);
  fan.add(rimMesh);

  scene.add(fan);

  let width = 1;
  let height = 1;
  let baseX = 0;
  let baseY = 0;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    width = Math.max(1, rect.width);
    height = Math.max(1, rect.height);
    renderer.setSize(width, height, false);
    const aspect = width / height;
    camera.aspect = aspect;
    camera.updateProjectionMatrix();

    // Fill the right side on desktop and sit low on phones.
    if (aspect < 0.85) {
      baseX = 0.04;
      baseY = -1.62;
      fan.scale.setScalar(0.58);
    } else {
      baseX = 1.62;
      baseY = 0.1;
      fan.scale.setScalar(1.18);
    }
    fan.position.x = baseX;
    fan.position.y = baseY;
  }

  // Pointer parallax: the fan leans a little toward the cursor.
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  const finePointer = window.matchMedia("(pointer: fine)").matches;
  if (finePointer) {
    window.addEventListener("pointermove", (e) => {
      pointer.tx = (e.clientX / window.innerWidth - 0.5) * 2;
      pointer.ty = (e.clientY / window.innerHeight - 0.5) * 2;
    }, { passive: true });
  }

  resize();
  window.addEventListener("resize", resize);

  // Draw only while the canvas is on screen and the tab is visible.
  let onScreen = true;
  let rafId = 0;
  let running = false;
  const start = performance.now();
  let firstFrame;
  const ready = new Promise((resolve) => { firstFrame = resolve; });

  function frame(now) {
    if (!running) return;
    rafId = requestAnimationFrame(frame);
    const t = (now - start) / 1000;
    const idle = reduceMotionNow();

    if (!idle) {
      // Ease the pointer parallax.
      pointer.x += (pointer.tx - pointer.x) * 0.06;
      pointer.y += (pointer.ty - pointer.y) * 0.06;

      // Scroll tilt: the fan turns a little as the visitor leaves the first screen.
      const sp = Math.min(1, Math.max(0, (window.scrollY || 0) / Math.max(1, window.innerHeight)));

      fan.position.x = baseX + pointer.x * 0.16;
      fan.position.y = baseY - pointer.y * 0.08;
      fan.rotation.y = Math.sin(t * 0.5) * 0.14 + pointer.x * 0.1 + sp * 0.3;
      fan.rotation.x = Math.sin(t * 0.4) * 0.05 - pointer.y * 0.04;
      fan.rotation.z = Math.sin(t * 0.3) * 0.02;

      cards.forEach((card, idx) => {
        const ph = card.userData.phase;
        const a = ANGLES[idx];
        // Gentle breathing: lift, drift and a small swing of each card.
        card.position.y = card.userData.baseY + Math.sin(t * 0.8 + ph) * 0.06;
        card.position.x = card.userData.baseX + Math.sin(t * 0.55 + ph) * 0.035 + Math.sin(a) * sp * 0.12;
        card.rotation.z = card.userData.baseRZ + Math.sin(t * 0.6 + ph) * 0.05 + Math.sin(a) * sp * 0.1;
        card.position.z = card.userData.baseZ + Math.sin(t * 0.7 + ph) * 0.05;
      });
    }

    renderer.render(scene, camera);
    if (firstFrame) { firstFrame(); firstFrame = null; }
  }

  function reduceMotionNow() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  function play() {
    if (running || !onScreen || document.hidden) return;
    running = true;
    window.__hero3dActive = true;
    rafId = requestAnimationFrame(frame);
  }

  function pause() {
    running = false;
    window.__hero3dActive = false;
    if (rafId) cancelAnimationFrame(rafId);
  }

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      onScreen = entries[0].isIntersecting;
      if (onScreen) play(); else pause();
    }, { threshold: 0.02 });
    io.observe(canvas);
  }
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) pause(); else play();
  });

  resize();
  renderer.render(scene, camera);
  play();

  await ready;
  return { dispose: () => { pause(); renderer.dispose(); } };
}
