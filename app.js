/* Bosch in India — interactions, scroll motion, grid overlay, micro-states */

(function () {
  "use strict";

  const root = document.documentElement;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const heroStage = document.getElementById("hero-stage");
  const hero = document.getElementById("hero");
  const heroContent = document.getElementById("hero-content");
  const heroCanvas = document.getElementById("hero-canvas");
  const bgLayer = document.querySelector(".hero-bg-layer");
  const heroGlow = document.getElementById("hero-glow");
  const heroGlance = document.getElementById("hero-glance");
  const pinWrap = document.getElementById("news");
  const pinPanels = Array.from(document.querySelectorAll(".pin-panel"));
  const pinSteps = Array.from(document.querySelectorAll(".pin-step"));
  const DEV_HOSTS = /^(localhost|127\.0\.0\.1|\[::1\]|.*\.agent37\.app|.*-preview\.[^.]+\.[^.]+)$/i;
  const isDev = DEV_HOSTS.test(location.hostname) || location.search.includes("dev");

  /* ---------- Scroll reveal: sections come in as they enter the screen ---------- */

  const revealEls = Array.from(document.querySelectorAll(".reveal"));
  root.classList.add("js");

  function setupReveal() {
    if (!revealEls.length) return;
    if (reduceMotion.matches || !("IntersectionObserver" in window)) {
      revealEls.forEach((el) => el.classList.add("is-in"));
      return;
    }
    const ro = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        ro.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0.08 });
    revealEls.forEach((el) => ro.observe(el));
  }
  setupReveal();

  /* ---------- Development-only grid overlay (G key) ---------- */

  const overlay = document.getElementById("grid-overlay");
  let overlayBuilt = false;

  function buildOverlay() {
    if (overlayBuilt || !overlay) return;
    const cols = parseInt(getComputedStyle(root).getPropertyValue("--grid-cols"), 10) || 12;
    overlay.innerHTML = "";
    for (let i = 0; i < cols; i++) overlay.appendChild(document.createElement("span"));
    overlayBuilt = true;
  }

  function toggleOverlay() {
    if (!isDev || !overlay) return;
    buildOverlay();
    overlay.hidden = !overlay.hidden;
  }

  if (isDev) {
    window.addEventListener("keydown", (e) => {
      if (e.key.toLowerCase() === "g" && !e.ctrlKey && !e.metaKey && !e.altKey) {
        const tag = (e.target && e.target.tagName) || "";
        if (tag === "INPUT" || tag === "TEXTAREA") return;
        toggleOverlay();
      }
    });
    window.addEventListener("resize", () => {
      if (!overlay || overlay.hidden) return;
      overlayBuilt = false;
      buildOverlay();
    });
    window.__gridOverlay = { toggle: toggleOverlay, isDev: true };
  }

  /* ---------- Micro-interaction: main button loading -> success / error ---------- */

  const cta = document.getElementById("main-cta");
  const ctaStatus = document.getElementById("cta-status");

  if (cta) {
    const label = cta.querySelector(".btn-label");
    const original = label.textContent;
    let busy = false;

    cta.addEventListener("click", (e) => {
      if (busy) { e.preventDefault(); return; }
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return; // let new-tab clicks pass
      e.preventDefault();
      busy = true;
      cta.dataset.state = "loading";
      cta.setAttribute("aria-busy", "true");
      if (ctaStatus) ctaStatus.textContent = "Opening products and services";
      label.textContent = "Opening";

      window.setTimeout(() => {
        const failed = navigator.onLine === false;
        if (failed) {
          cta.dataset.state = "error";
          cta.removeAttribute("aria-busy");
          label.textContent = "Could not open. Try again";
          if (ctaStatus) ctaStatus.textContent = "Could not open the link. Check your connection and try again.";
          window.setTimeout(() => {
            cta.dataset.state = "";
            label.textContent = original;
            busy = false;
          }, 1800);
        } else {
          cta.dataset.state = "success";
          cta.removeAttribute("aria-busy");
          label.textContent = "Opening products and services";
          if (ctaStatus) ctaStatus.textContent = "Opened products and services in a new tab";
          window.open(cta.href, "_blank", "noopener");
          window.setTimeout(() => {
            cta.dataset.state = "";
            label.textContent = original;
            busy = false;
          }, 1200);
        }
      }, 800);
    });

    // Reset states when the visitor comes back to the tab.
    window.addEventListener("focus", () => {
      if (!busy) return;
      window.setTimeout(() => {
        cta.dataset.state = "";
        label.textContent = original;
        cta.removeAttribute("aria-busy");
        busy = false;
      }, 600);
    });
  }

  /* ---------- Scroll-linked motion: one requestAnimationFrame loop ---------- */

  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const mix = (a, b, t) => a + (b - a) * t;
  // Background path: oxblood-black -> oxblood -> terracotta -> clay -> warm cream.
  const COLOR_STOPS = [
    [0.0,  [26, 14, 13]],   // #1A0E0D dark
    [0.38, [26, 14, 13]],
    [0.56, [74, 18, 20]],   // #4A1214 oxblood
    [0.72, [107, 26, 31]],  // #6B1A1F
    [0.84, [158, 59, 59]],  // #9E3B3B
    [0.92, [196, 96, 60]],  // #C4603C clay
    [0.97, [233, 201, 184]], // #E9C9B8
    [1.0,  [252, 246, 241]], // #FCF6F1 cream
  ];
  function sampleColor(p) {
    for (let i = 1; i < COLOR_STOPS.length; i++) {
      const [t1, c1] = COLOR_STOPS[i];
      const [t0, c0] = COLOR_STOPS[i - 1];
      if (p <= t1) {
        const k = clamp((p - t0) / (t1 - t0), 0, 1);
        return [
          Math.round(mix(c0[0], c1[0], k)),
          Math.round(mix(c0[1], c1[1], k)),
          Math.round(mix(c0[2], c1[2], k)),
        ];
      }
    }
    return COLOR_STOPS[COLOR_STOPS.length - 1][1];
  }
  let ticking = false;
  let activePanel = -1;
  let pinAria = null;

  function smoothstep(a, b, x) {
    const t = clamp((x - a) / (b - a), 0, 1);
    return t * t * (3 - 2 * t);
  }

  function updateScroll() {
    ticking = false;
    const vh = window.innerHeight;
    const y = window.scrollY || window.pageYOffset;
    const still = reduceMotion.matches;

    if (!still && heroStage && hero) {
      const stageH = heroStage.offsetHeight;
      const p = clamp(y / Math.max(1, stageH - vh), 0, 1);

      // Layer 1: background (slow) — the stage background goes dark to light.
      if (bgLayer) bgLayer.style.transform = `translate3d(0, ${(-p * 60).toFixed(2)}px, 0)`;

      // Background color: hold dark while text is visible, then fade through
      // oxblood and terracotta to warm cream.
      const bp = smoothstep(0.32, 1.0, p);
      const [r, g, b] = sampleColor(bp);
      heroStage.style.backgroundColor = `rgb(${r}, ${g}, ${b})`;

      // Warm glow behind the fan: slow layer, fades out as the page turns light.
      if (heroGlow) {
        heroGlow.style.transform = `translate3d(0, ${(-p * 90).toFixed(2)}px, 0)`;
        heroGlow.style.opacity = String((1 - smoothstep(0.78, 0.96, p)).toFixed(3));
      }

      // Layer 2: content (normal speed) — stays while the background warms up,
      // then fades out before the background gets light.
      const textOut = smoothstep(0.58, 0.80, p);
      if (heroContent) {
        heroContent.style.transform = `translate3d(0, ${(p * 40).toFixed(2)}px, 0)`;
        heroContent.style.opacity = String((1 - textOut).toFixed(3));
      }

      // Layer 3: foreground (faster) — the 3D fan moves faster and fades out.
      if (heroCanvas) {
        heroCanvas.style.transform = `translate3d(0, ${(p * 120).toFixed(2)}px, 0)`;
        if (hero.classList.contains("has-3d")) {
          // The fan stays on screen through the oxblood and clay colors,
          // and fades out only as the background turns cream.
          heroCanvas.style.opacity = String((1 - smoothstep(0.70, 0.88, p)).toFixed(3));
        }
      }

      // Layer 4: at-a-glance numbers (inside the sticky hero) rise in as the fan
      // leaves, so the screen is never empty when the background turns cream.
      if (heroGlance) {
        const gi = smoothstep(0.80, 0.95, p);
        heroGlance.style.opacity = String(gi.toFixed(3));
        heroGlance.style.transform = `translate3d(0, ${((1 - gi) * 40).toFixed(2)}px, 0)`;
        heroGlance.style.pointerEvents = gi > 0.5 ? "auto" : "none";
      }
    }

    if (pinWrap && pinPanels.length) {
      // Pin on desktop only. On phones and with reduced motion, all panels show.
      const pinned = !still && !window.matchMedia("(max-width: 900px)").matches;
      let index = 0;
      if (pinned) {
        const total = pinWrap.offsetHeight - vh;
        const progress = clamp((y - pinWrap.offsetTop) / Math.max(1, total), 0, 1);
        index = Math.min(pinPanels.length - 1, Math.floor(progress * pinPanels.length));
      }
      if (index !== activePanel || pinned !== pinAria) {
        activePanel = index;
        pinAria = pinned;
        pinPanels.forEach((panel, i) => {
          panel.classList.toggle("is-active", i === index);
          panel.setAttribute("aria-hidden", pinned && i !== index ? "true" : "false");
        });
        pinSteps.forEach((step, i) => step.classList.toggle("is-active", i === index));
      }
    }
  }

  function requestUpdate() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(updateScroll);
  }

  window.addEventListener("scroll", requestUpdate, { passive: true });
  window.addEventListener("resize", requestUpdate);
  reduceMotion.addEventListener("change", requestUpdate);
  updateScroll();

  /* ---------- 3D hero: load after text, only when it makes sense ---------- */

  function supportsWebGL() {
    try {
      const c = document.createElement("canvas");
      return !!(window.WebGLRenderingContext && (c.getContext("webgl2") || c.getContext("webgl")));
    } catch (e) {
      return false;
    }
  }

  function loadHero3D() {
    if (!heroCanvas || !hero || reduceMotion.matches || !supportsWebGL()) return;
    import("./hero3d.js")
      .then((mod) => mod.initHero(heroCanvas))
      .then(() => {
        hero.classList.add("has-3d");
        heroCanvas.style.opacity = "1";
        requestUpdate();
      })
      .catch(() => {
        hero.classList.remove("has-3d"); // keep the still fan fallback
      });
  }

  // Wait for the text and first paint, then load the 3D after the page is idle.
  window.addEventListener("load", () => {
    const idle = window.requestIdleCallback || ((fn) => window.setTimeout(fn, 350));
    idle(loadHero3D, { timeout: 1500 });
  });

  // Useful for checks in the console.
  window.__polish = {
    reduceMotion,
    isDev,
    toggleOverlay,
    updateScroll,
    get activePanel() { return activePanel; },
  };
})();
