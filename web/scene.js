/* A small pixel scene: clear sky, a flat wheat field that bends in the wind, and a farmer.
   Everything is drawn into one low-resolution pixel buffer. No images, no libraries. */
const hex = (h) => { const n = parseInt(h.slice(1), 16); return 0xff000000 | ((n & 255) << 16) | (n & 0xff00) | (n >> 16); };
const mix = (a, b, t) => "#" + [1, 3, 5].map((i) => {
  const x = parseInt(a.slice(i, i + 2), 16), y = parseInt(b.slice(i, i + 2), 16);
  return Math.round(x + (y - x) * t).toString(16).padStart(2, "0"); }).join("");
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const rnd = (n) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

const COLOURS = { T: "#e2572b", t: "#b23c1c", S: "#a5663b", s: "#7f4a28", K: "#2a1a14", W: "#fbf4e4", w: "#d9cdb3",
  G: "#1f7a5c", g: "#155843", D: "#efe4cb", d: "#c6b793", P: "#16222e", p: "#9bf0b5", F: "#5a3420", E: "#2a1a14", B: "#8a5a34" };
const FARMER = [
  ".....tTTTTT.........",
  "....tTTTTTTTT.......",
  "...tTTtTTTTtTT......",
  "...tTTTttTTTTT......",
  "....SSSSSSSSS.......",
  "...sSSESSSESS.......",
  "...sSSSSSSSSS.......",
  "....sKSSSSKS........",
  "....sSKKKKSS........",
  ".....sSSSSS.........",
  "...GGGsSSSGGG.......",
  "..WGGGGGGGGGWW......",
  ".WWWGGGWGGGWWWW.....",
  ".WWWWGWWWGWWWWWW....",
  ".WWwWGWWWGWWwWWW....",
  ".WWwWGWWWGWWwwWW....",
  ".WWwWGWWWgWWWwSS....",
  ".WWwWGWWWgWWWWSS....",
  ".WWwWGWWWWWWWw......",
  ".WWwWgWWWWWWWw......",
  ".SSwWgWWWWWWWw......",
  ".SSwWWWWWWWWWw......",
  "...wWWWWWWWWWw......",
  "...wwwwwwwwwww......",
  "...dDDDDdDDDDd......",
  "...dDDDDdDDDDd......",
  "...dDDDd.dDDDd......",
  "...dDDDd.dDDDd......",
  "....DDd...DDd.......",
  "....SSs...SSs.......",
  "....SSs...SSs.......",
  "....SSs...SSs.......",
  "....FFFF..FFFF......",
];

const PHONE = [
  ".kkkkkkkkkkkk.", "kkkkkkkkkkkkkk", "kkllllkkllllkk", "klllllllllllLk", "kGGGGGGGGGGGGk", "kGYGGWWWWWGGGk", "kGGGGGGGGGGGGk",
  "kllllllllllllk", "kllllggggggglk", "kllllgWWWWWglk", "kllllggggggglk", "kllllllllllllk", "klwwwwwwwwwllk", "klwddddddddwlk",
  "klwdddddwwwllk", "klwwwwwwwwwllk", "kllllllllllllk", "klYYYllllllllk", "kllllllllllllk", "klwwwwwwwwkGlk", "kllllllllllllk", "kkkkkkkkkkkkkk", ".kkkkkkkkkkkk."];
const PHONE_COLOURS = { k: "#14141a", l: "#e9f4ee", L: "#e9f4ee", G: "#1f7a5c", Y: "#f2c744", W: "#ffffff", g: "#8fd3b0", w: "#ffffff", d: "#5c6a72" };

/* A desi village dog: tan coat, curled tail, upright ears. Three sets of legs. */
const DOG = [".............A..A...", "..aa.........AAAAA..", ".aA.A........AAEAAAE", ".aA..........AAACCC.", "..aA........aRRCCp..",
  "...AAAAAAAAAAARRC...", "...AAAAAAAAAAAAC....", "...AAAAAAAAAAAAC....", "...aAAACCCCAAAA....."];
const LEGS = { stretch: ["..aAA........AAa....", ".aAA..........AAa...", "aC.............AC..."],
  gather: ["....aAAa..AAa.......", ".....AA.aaAA........", ".....CC..CC........."],
  stand: ["...aA.AA...AA.aA....", "...aA.AA...AA.aA....", "...CC.CC...CC.CC...."] };
const DOG_COLOURS = { A: "#c98a4b", a: "#99602f", C: "#f3dfbd", E: "#1d1410", R: "#d9402a", p: "#e8798a" };
const HEART = [".hh.hh.", "hhhhhhh", "hhhhhhh", ".hhhhh.", "..hhh..", "...h..."];

/** options: px, ground (0..1 of height), stage() 0..1 crop age, farmerX() 0..1, scale of plants */
function createScene(canvas, options) {
  const o = { px: 4, ground: 0.6, height: 24, stage: () => 1, farmerX: () => 0.72, bund: 22, village: null, ...options };
  const ctx = canvas.getContext("2d");
  const still = o.still || matchMedia("(prefers-reduced-motion: reduce)").matches;
  let W, H, horizon, from, to, path, image, buf, sky, stalks, birds = [], last = 0, time = 1, facing = 1, walking = 0, lastX = null, raf = 0, fresh = true;
  const pointer = { x: -999, y: -999, vx: 0 };
  const put = (x, y, c) => { x |= 0; y |= 0; if (x >= 0 && x < W && y >= 0 && y < H) buf[y * W + x] = c; };
  const rect = (x, y, w, h, c) => { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) put(x + i, y + j, c); };

  function layout() {
    W = Math.max(1, Math.ceil(canvas.clientWidth / o.px)); H = Math.max(1, Math.ceil(canvas.clientHeight / o.px));
    canvas.width = W; canvas.height = H;
    image = ctx.createImageData(W, H); buf = new Uint32Array(image.data.buffer); sky = new Uint32Array(W * H);
    horizon = o.village ? H - o.village.field : Math.round(H * o.ground);
    [from, to] = o.village ? o.village.column().map((x) => Math.round(x / o.px)) : [0, W];
    const skyline = o.village ? H - 34 : horizon;
    const steps = ["#3f9fe0", "#58aee6", "#73bdeb", "#90ccf0", "#aedaf4", "#cbe8f7", "#e3f3f8"].map(hex);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const at = Math.min(1, y / skyline) ** 1.15 * (steps.length - 1);
      const i = Math.min(steps.length - 2, Math.floor(at));
      sky[y * W + x] = steps[at - i > (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 ? i + 1 : i];
    }
    if (o.village) {
      buf = sky; // drawn once, behind everything that moves
      treeline(skyline); rect(0, skyline, W, H - skyline, hex("#b9c98a"));
      drawVillage({ hex, rnd, sprite, rect, H }, W, skyline, from, to);
      buf = new Uint32Array(image.data.buffer);
      buf.set(sky);
    }
    fresh = true;
    path = H - o.bund;
    const rows = Math.max(6, Math.round((path - horizon) / 6));
    stalks = [];
    for (let r = 0; r < rows; r++) {
      const depth = r / (rows - 1), gap = 2 + Math.round(depth * 1.6);
      const y = horizon + 3 + Math.round((path - horizon - 4) * depth ** 1.25);
      for (let x = from - 4 + (r % 2); x < to + 4; x += gap) {
        const n = rnd(x * 3.7 + r * 91);
        stalks.push({ x: x + Math.round(n), y, r, depth, n, tall: (0.34 + 0.66 * depth) * (0.82 + 0.3 * n), bend: 0, v: 0 });
      }
    }
  }

  function palette(stage) {
    const young = ["#3f8f3a", "#5db04a"], ripe = ["#c98f22", "#f2c744"];
    const t = Math.max(0, Math.min(1, (stage - 0.62) / 0.3));
    return [0, 1, 2, 3, 4].map((i) => {
      const far = 1 - i / 4;
      return { stem: hex(mix(mix(young[0], ripe[0], t), "#a9cdb0", far * 0.38)), light: hex(mix(mix(young[1], ripe[1], t), "#cfe3b4", far * 0.32)),
        shine: hex(mix(mix("#b9e07f", "#fff3b8", t), "#f6f4d8", far * 0.3)),
        ear: hex(mix(mix("#86c455", "#ffdf72", t), "#e8ecc0", far * 0.3)), soil: hex(mix("#7a4f30", "#b99b74", far * 0.7)) };
    });
  }

  function treeline(horizon) {
    const tree = hex("#7fb59a"), tree2 = hex("#639f86");
    for (let x = 0; x < W; x++) {
      const h = 2 + Math.round(1.6 * Math.sin(x * 0.11) + 1.3 * Math.sin(x * 0.037 + 2) + rnd(x >> 1) * 1.4);
      for (let y = 0; y < h; y++) put(x, horizon - y, y > h - 2 ? tree : tree2);
    }
  }

  function hut(horizon) {
    const dark = hex("#7a4a33");
    const hx = Math.round(W * (o.hut ?? 0.9)), wall = hex("#d9a877"), roof = hex("#a8643f");
    rect(hx, horizon - 6, 13, 7, wall); rect(hx + 5, horizon - 4, 3, 5, dark);
    for (let i = 0; i < 4; i++) rect(hx - 2 + i, horizon - 7 - i, 17 - 2 * i, 1, roof);
    const nx = hx - 13, leaf = hex("#4f9468"), leaf2 = hex("#3c7d56");
    rect(nx + 4, horizon - 7, 2, 8, dark);
    [[1, 9, 8], [0, 11, 10], [0, 12, 10], [1, 14, 8], [3, 15, 5]].forEach(([dx, up, w], i) => rect(nx + dx, horizon - up, w, 2, i < 2 ? leaf2 : leaf));
  }

  /** Rows with birds, and rows with the field, the farmer and the dog. */
  function moving() {
    if (!o.village) return [[0, H]];
    const top = Math.floor(H * 0.1), field = Math.max(0, H - 84);
    return field > top + 14 ? [[Math.max(0, top - 2), top + 14], [field, H]] : [[0, H]];
  }

  function backdrop(horizon, stage) {
    // In the village most of the picture is still sky, so only the moving rows are painted again.
    for (const [a, b] of moving()) buf.set(sky.subarray(a * W, b * W), a * W);
    if (!o.village) { treeline(horizon); hut(horizon); }
    const p = palette(stage);
    for (let y = horizon + 1; y < H; y++) {
      const c = p[Math.min(4, Math.floor((y - horizon) / (H - horizon) * 5))].soil;
      for (let x = from; x < to; x++) buf[y * W + x] = c;
    }
    const earth = ["#a9764a", "#9c6a41", "#8a5b37"].map(hex), grass = [hex("#5f9a4a"), hex("#7cb85c")];
    for (let y = path; y < H; y++) for (let x = from; x < to; x++) { const n = rnd(x * 1.3 + y * 57); buf[y * W + x] = earth[n > 0.93 ? 2 : n > 0.8 ? 1 : 0]; }
    for (let x = from; x < to; x += 2) { const n = rnd(x + 9), h = 1 + Math.floor(n * 3), lean = Math.round(wind(x, H) * 1.5);
      for (let i = 0; i < h; i++) put(x + (i > 1 ? lean : 0), path + 1 - i, grass[n > 0.5 ? 1 : 0]);
      if (n > 0.35) for (let i = 0; i < h + 2; i++) put(x + (i > 1 ? lean : 0), H - 1 - i, grass[n > 0.6 ? 1 : 0]); }
  }

  const wind = (x, y) => {
    const gust = Math.sin(x * 0.028 - time * 1.35 + y * 0.03) * 0.5 + Math.sin(x * 0.011 - time * 0.7) * 0.5;
    return 0.12 + 0.52 * Math.max(0, gust) + 0.07 * Math.sin(x * 0.21 - time * 4.2 + y);
  };

  function drawStalk(s, colours, stage, dt) {
    const near = Math.hypot((s.x - pointer.x) / 26, (s.y - s.tall * o.height * 0.6 - pointer.y) / 22);
    const push = near < 1 ? (1 - near) * Math.max(-2.2, Math.min(2.2, pointer.vx * 0.5 + Math.sign(s.x - pointer.x || 1) * 0.5)) : 0;
    const wake = dog.x !== null && s.depth > 0.8 && Math.abs(s.x - dog.x - 22) < 14 && Math.abs(dog.to - dog.x) > 2 ? dog.dir * 0.5 : 0;
    s.v += ((wind(s.x, s.y) + push + wake - s.bend) * 34 - s.v * 5.5) * dt;
    s.bend += s.v * dt;
    const grow = Math.min(1, stage / 0.7), h = Math.round(o.height * s.tall * grow);
    if (h < 1) return;
    const c = colours[Math.min(4, Math.floor(s.depth * 5))], ripe = stage > 0.6, lean = s.bend * h * 0.62;
    const gusty = s.bend > 0.42, body = s.n > 0.55 || (gusty && !ripe) ? c.light : c.stem, head = gusty ? c.shine : c.ear;
    let x = s.x;
    for (let i = 0; i < h; i++) { x = s.x + Math.round(lean * (i / h) ** 2); put(x, s.y - i, body); }
    if (h > 5) { const m = Math.round(h * 0.45), mx = s.x + Math.round(lean * 0.2); put(mx + 1, s.y - m, body); put(mx + 2, s.y - m - 1, body); }
    if (ripe && h > 4) {
      const ear = Math.max(2, Math.round(h * 0.26)), dir = s.bend > 0.28 ? 1 : 0;
      for (let i = 0; i < ear; i++) { const ex = x + (dir && i > ear / 2 ? 1 : 0); put(ex, s.y - h - i, head); if (s.depth > 0.35) put(ex + 1, s.y - h - i, i % 2 ? head : c.stem); }
      if (s.depth > 0.6) put(x + dir + 1, s.y - h - ear, c.light);
    }
  }

  function drawFarmer(x, feet, scale) {
    const blink = time % 4.1 < 0.14, step = walking > 0.05 ? Math.floor(time * 7) % 2 : -1;
    FARMER.forEach((row, j) => [...row].forEach((ch, i) => {
      if (ch === ".") return;
      let c = ch === "E" && blink ? "S" : ch, y = j;
      if (step >= 0 && j > 27) { const left = i < 9; if (left === (step === 0)) y -= 1; }
      const at = facing > 0 ? i : 19 - i;
      rect(x + at * scale, feet - (FARMER.length - y) * scale, scale, scale, hex(COLOURS[c]));
    }));
    // The loose end of the gamcha flies with the wind.
    const base = facing > 0 ? 3 : 16;
    for (let i = 0; i < 7; i++) {
      const w = Math.round(Math.sin(time * 5 - i * 0.8) * 1.1 + i * 0.25);
      rect(x + (base - 1 - i) * scale, feet - (22 - w) * scale, scale, 2 * scale, hex(i > 4 ? COLOURS.g : COLOURS.G));
    }
  }

  function sprite(rowsOf, colours, x, y, scale, flip) {
    const w = rowsOf[0].length;
    rowsOf.forEach((row, j) => [...row].forEach((ch, i) => { if (ch !== ".") rect(x + (flip ? w - 1 - i : i) * scale, y + j * scale, scale, scale, hex(colours[ch])); }));
  }

  function drawPhone(fx, feet) {
    const right = facing > 0, x = right ? fx + 31 : fx - 5, y = feet - 57, skin = hex(COLOURS.S), dark = hex(COLOURS.s), sleeve = hex(COLOURS.W);
    // Forearm comes up from the elbow, and the fingers wrap the phone's edge.
    for (let i = 0; i < 12; i++) { const ax = right ? fx + 26 + Math.round(i * 0.55) : fx + 13 - Math.round(i * 0.55); rect(ax, feet - 33 - i, 5, 3, i < 6 ? sleeve : skin); }
    sprite(PHONE, PHONE_COLOURS, x, y, 1, false);
    const edge = right ? x - 1 : x + 12;
    for (let i = 0; i < 3; i++) { rect(edge, y + 13 + i * 3, 3, 2, skin); rect(edge, y + 15 + i * 3, 3, 1, dark); }
    rect(right ? x + 12 : x - 1, y + 14, 2, 4, skin);
  }

  const dog = { x: null, to: 0, rest: 0, dir: 1, love: 0, hop: 0 };
  function moveDog(dt, fx) {
    if (dog.x === null) { dog.x = Math.max(2, fx - 60); dog.to = Math.max(6, fx - 30); }
    if (o.busy?.()) dog.rest = 0; // runs back and forth while an answer is being written
    const gap = dog.to - dog.x;
    if (Math.abs(gap) > 2) {
      dog.dir = Math.sign(gap); dog.x += dog.dir * Math.min(Math.abs(gap), (Math.abs(gap) > 90 ? 95 : 62) * dt); dog.rest = 0.8 + rnd(Math.floor(time)) * 1.6; dog.hop += dt;
    } else if ((dog.rest -= dt) < 0) {
      const n = rnd(Math.floor(time * 10)), reach = Math.min(W * 0.45, 150);
      dog.to = Math.max(4, Math.min(W - 48, fx + 20 + (n - 0.5) * 2 * reach));
    }
    dog.love = Math.max(0, dog.love - dt);
  }
  function drawDog(feet) {
    const running = Math.abs(dog.to - dog.x) > 2, beat = Math.floor(dog.hop * 9) % 2;
    const legs = running ? (beat ? LEGS.gather : LEGS.stretch) : LEGS.stand;
    const body = DOG.map((row, i) => !running && i < 4 && Math.floor(time * 8) % 2 ? "." + row.slice(0, 4) + row.slice(5) : row);
    const x = Math.round(dog.x), y = feet - 24 - (running && !beat ? 3 : 0);
    sprite([...body, ...legs], DOG_COLOURS, x, y, 2, dog.dir < 0);
    if (dog.love > 0) sprite(HEART, { h: "#e2402b" }, x + (dog.dir > 0 ? 30 : 4), y - 9 - Math.round((1.6 - dog.love) * 5), 1, false);
  }

  function drawBirds(dt) {
    if (!still && birds.length === 0 && rnd(Math.floor(time)) > 0.86) for (let i = 0; i < 4; i++) birds.push({ x: -6 - i * 6, y: H * 0.1 + (i % 2) * 4 + i, v: 9 });
    const ink = hex("#24506e");
    birds.forEach((b) => { b.x += b.v * dt; const up = Math.floor(time * 5 + b.y) % 2; put(b.x, b.y, ink); put(b.x - 1, b.y - up, ink); put(b.x + 1, b.y - up, ink); put(b.x - 2, b.y - up, ink); put(b.x + 2, b.y - up, ink); });
    birds = birds.filter((b) => b.x < W + 10);
  }

  function frame(now) {
    const dt = Math.min(0.05, (now - last) / 1000 || 0.016); last = now; time += dt;
    const stage = o.stage();
    pointer.vx *= 0.9;
    backdrop(horizon, stage); drawBirds(dt);
    const colours = palette(stage), scale = o.farmerScale || 1;
    const fx = Math.round(o.farmerX() * W) - 10 * scale;
    if (lastX !== null && fx !== lastX) { facing = fx > lastX ? 1 : -1; walking = 0.35; } else walking = Math.max(0, walking - dt);
    lastX = fx;
    const feet = H - o.bund + 9;
    if (!still) moveDog(dt, fx); else if (dog.x === null) { dog.x = dog.to = Math.max(2, fx - 56); }
    for (const st of stalks) drawStalk(st, colours, stage, still ? 0 : dt);
    drawFarmer(fx, feet, scale); drawPhone(fx, feet);
    drawDog(Math.min(feet + 8, H - 1));
    if (fresh) { fresh = false; ctx.putImageData(image, 0, 0); }
    for (const [a, b] of moving()) ctx.putImageData(image, 0, 0, 0, a, W, b - a);
    raf = still || document.hidden || o.visible?.() === false ? 0 : requestAnimationFrame(frame);
  }
  const start = () => {
    // The size is unknown while the picture is hidden, so check it on every start.
    if (W !== Math.max(1, Math.ceil(canvas.clientWidth / o.px)) || H !== Math.max(1, Math.ceil(canvas.clientHeight / o.px))) layout();
    if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); } };

  addEventListener("pointermove", (e) => {
    const b = canvas.getBoundingClientRect(), x = (e.clientX - b.left) / o.px;
    if (pointer.x > -900) pointer.vx = Math.max(-5, Math.min(5, pointer.vx * 0.6 + (x - pointer.x) * 0.5));
    pointer.x = x; pointer.y = (e.clientY - b.top) / o.px;
  }, { passive: true });
  addEventListener("resize", () => { layout(); start(); });
  document.addEventListener("visibilitychange", start);
  layout();
  if (still) stalks.forEach((s) => { s.bend = wind(s.x, s.y); });
  start();
  addEventListener("click", (e) => {
    if (e.target.closest("a, button, form, .panel") || still) return;
    const b = canvas.getBoundingClientRect(), x = (e.clientX - b.left) / o.px;
    if (e.clientY - b.top < b.height * (horizon / H) || e.clientY > b.bottom) return;
    if (Math.abs(x - dog.x - 22) < 30) dog.love = 1.6; else { dog.to = Math.max(2, Math.min(W - 46, x - 22)); dog.love = 1.6; }
  });
  return { redraw: start, set(changes) { Object.assign(o, changes); layout(); if (still) stalks.forEach((s) => { s.bend = wind(s.x, s.y); }); start(); } };
}

