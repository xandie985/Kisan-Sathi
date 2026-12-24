/* An Uttar Pradesh village for the two sides of the web demo: mud and limewashed homes, a neem tree,
   a haystack, a hand pump and a cow. It is drawn once into the scene's still background. */
const COW = ["..h..h................", "..hWWh....WWWW........", "..WWWW..WWWWWWWWWWWW..", ".WeWWWWWWWWWWWWWWWWWs.", ".WWWWWWWWWWWWWWWWWWWs.",
  ".nnWW.WWWWWWWWWWWWWWs.", "......wWWWWWWWWWWWWW.s", ".......WWWWWWWWWWWWW.s", ".......WW.wwwwww.WW...", ".......WW.w....w.WW...", ".......WW.w....w.WW...", ".......kk.k....k.kk..."];
const COW_COLOURS = { W: "#f6f0e2", w: "#d8cdb6", h: "#5a4636", e: "#1d1410", n: "#c99a86", s: "#c9bda4", k: "#3a2c22" };

/** tools: rect(x, y, w, h, colour), sprite, rnd. left and right are the edges of the chat column. */
function drawVillage(tools, W, ground, left, right) {
  const { hex, rnd, sprite } = tools;
  // Two-pixel blocks, like the farmer.
  const at = (ox, oy) => (x, y, w, h, c) => tools.rect(ox + x * 2, oy + y * 2, w * 2, h * 2, hex(c));

  function toran(r, x, y, w) {
    for (let i = 0; i < w; i++) r(x + i, y + (i % 3 === 1 ? 1 : 0), 1, 1, i % 3 === 2 ? "#3f8f3a" : "#ff9a1f");
  }

  function door(r, x, y, frame, wood) {
    r(x - 1, y - 1, 10, 15, frame); r(x, y, 8, 14, wood); r(x + 4, y, 1, 14, frame);
    r(x + 1, y + 2, 2, 4, frame); r(x + 6, y + 2, 1, 4, frame); r(x + 3, y + 7, 1, 1, "#f2c744"); r(x + 5, y + 7, 1, 1, "#f2c744");
  }

  function window_(r, x, y, frame) {
    r(x - 1, y - 1, 8, 8, frame); r(x, y, 6, 6, "#3a241a");
    for (const i of [1, 3, 5]) r(x + i, y, 1, 6, frame);
  }

  /** Mud walls, thatch, and white Warli-like figures on the wall. */
  function mudHome(x, base) {
    const r = at(x, base - 76);
    r(4, 17, 40, 21, "#cf8d52"); r(4, 17, 40, 1, "#a96b3a");
    for (let i = 0; i < 60; i++) r(4 + Math.floor(rnd(i) * 40), 18 + Math.floor(rnd(i + 70) * 16), 1, 1, "#bf7d45");
    r(4, 34, 40, 4, "#9a4a2c");
    for (let i = 0; i < 40; i += 2) r(4 + i, 33, 1, 1, "#fbf4e4");
    for (let i = 1; i < 40; i += 4) { r(4 + i, 35, 2, 1, "#fbf4e4"); r(5 + i, 36, 1, 1, "#fbf4e4"); }
    door(r, 20, 24, "#1f3f70", "#2f66a8"); toran(r, 18, 21, 12);
    window_(r, 8, 22, "#1f3f70");
    for (const f of [34, 39]) { r(f + 1, 22, 1, 1, "#fbf4e4"); r(f, 23, 3, 1, "#fbf4e4"); r(f + 1, 24, 1, 1, "#fbf4e4"); r(f, 25, 3, 1, "#fbf4e4"); r(f - 1, 23, 1, 2, "#fbf4e4"); r(f + 3, 22, 1, 1, "#fbf4e4"); r(f, 26, 1, 2, "#fbf4e4"); r(f + 2, 26, 1, 2, "#fbf4e4"); }
    for (let y = 0; y < 19; y++) {
      const half = 9 + Math.round(y * 0.9);
      for (let i = -half; i < half; i++) {
        const n = rnd(i * 5.1 + y * 17);
        if (y > 16 && n > 0.6) continue;
        r(24 + i, y, 1, 1, n > 0.75 ? "#f0d587" : n > 0.3 ? "#d9b45f" : "#b98f42");
      }
      if (y % 6 === 5) for (let i = -half; i < half; i += 2) r(24 + i, y, 1, 1, "#9a7434");
    }
  }

  /** Limewashed walls with red-ochre bands, clay tiles and a veranda. */
  function tiledHome(x, base) {
    const r = at(x, base - 76);
    r(4, 16, 42, 22, "#f7ecd6"); r(4, 16, 42, 3, "#d9c7a4"); r(4, 33, 42, 5, "#b5452b"); r(4, 32, 42, 1, "#e0902f");
    for (let i = 2; i < 42; i += 5) { r(4 + i, 34, 1, 3, "#f7ecd6"); r(3 + i, 35, 3, 1, "#f7ecd6"); }
    door(r, 21, 24, "#1f5a43", "#2f8a63"); toran(r, 19, 21, 12);
    window_(r, 9, 22, "#1f5a43"); window_(r, 35, 22, "#1f5a43");
    for (let y = 0; y < 17; y++) {
      const inset = Math.max(0, 12 - Math.round(y * 0.75));
      for (let i = inset; i < 50 - inset; i++) {
        const row = Math.floor(y / 2), odd = (i + row * 2) % 4;
        r(i, y, 1, 1, y < 1 ? "#7d2f1c" : odd === 0 ? "#8f3a22" : y % 2 ? "#b94f30" : "#cf6a42");
      }
    }
    for (const p of [1, 47]) { r(p, 17, 2, 21, "#7a4f30"); r(p - 1, 17, 4, 1, "#5e3a22"); r(p - 1, 37, 4, 1, "#a99a86"); }
  }

  function neem(x, base, size) {
    const r = at(x, base - size * 2);
    r(13, size - 16, 4, 16, "#6b4a30"); r(13, size - 16, 1, 16, "#523722"); r(10, size - 14, 3, 1, "#6b4a30"); r(17, size - 16, 4, 1, "#6b4a30");
    for (let y = 0; y < size - 10; y++) for (let i = 0; i < 30; i++) {
      const dx = (i - 15) / 15, dy = (y - (size - 10) / 2) / ((size - 10) / 2), n = rnd(i * 3.3 + y * 41 + x);
      if (dx * dx + dy * dy < 0.72 + n * 0.32) r(i, y, 1, 1, n > 0.7 ? "#74b05a" : dy > 0.25 ? "#2f7040" : "#458c48");
    }
  }

  function haystack(x, base) {
    const r = at(x, base - 40);
    for (let y = 0; y < 20; y++) {
      const half = Math.round(12 * Math.sqrt(1 - ((19 - y) / 20) ** 2) * 0.55 + y * 0.3) + 1;
      for (let i = -half; i < half; i++) { const n = rnd(i * 7 + y * 13); r(13 + i, y, 1, 1, n > 0.7 ? "#f5dc8b" : n > 0.25 ? "#e0b95c" : "#bd9340"); }
    }
    r(12, -3, 1, 5, "#6b4a30");
  }

  function pots(x, base) {
    const r = at(x, base - 26);
    for (const [px, py] of [[0, 7], [7, 7], [3, 1]]) { r(px + 1, py, 4, 1, "#7d3a20"); r(px + 2, py + 1, 2, 1, "#a8522f"); r(px, py + 2, 6, 3, "#c4683c"); r(px + 1, py + 5, 4, 1, "#8f4526"); r(px + 1, py + 2, 1, 2, "#e08c5c"); }
  }

  function pump(x, base) {
    const r = at(x, base - 36);
    r(0, 16, 12, 2, "#b9b0a0"); r(4, 4, 3, 12, "#2f7f8f"); r(3, 2, 5, 3, "#256a78"); r(7, 6, 3, 1, "#2f7f8f"); r(9, 7, 1, 2, "#2f7f8f");
    r(-4, 0, 9, 1, "#256a78"); r(-5, 1, 1, 6, "#256a78");
  }

  function cot(x, base) {
    const r = at(x, base - 18);
    r(0, 2, 22, 2, "#f0dfb8"); for (let i = 0; i < 22; i += 2) r(i, 2, 1, 1, "#c98a4b");
    r(0, 4, 22, 1, "#7a4f30"); for (const p of [0, 20]) r(p, 1, 2, 8, "#7a4f30"); r(2, 0, 5, 2, "#c4532f");
  }

  function tulsi(x, base) {
    const r = at(x, base - 32);
    r(0, 14, 11, 2, "#b5452b"); r(1, 8, 9, 6, "#f7ecd6"); r(0, 7, 11, 1, "#b5452b"); r(4, 9, 3, 4, "#ff9a1f");
    for (let i = 0; i < 26; i++) r(2 + Math.floor(rnd(i) * 7), 1 + Math.floor(rnd(i + 40) * 6), 1, 1, i % 3 ? "#3f8f3a" : "#74b05a");
  }

  // The yards: swept earth, a little darker towards the reader.
  const earth = ["#c79a68", "#bd8f5e", "#b18353"];
  for (const [from, to] of [[0, left], [right, W]]) for (let x = from; x < to; x++) for (let y = ground; y < tools.H; y++) {
    const n = rnd(x * 1.7 + y * 31); tools.rect(x, y, 1, 1, hex(n > 0.96 ? "#8f6a43" : earth[Math.min(2, Math.floor((y - ground) / 11 + n * 0.7))]));
  }
  // Distances from the chat column. What does not fit runs off the edge of the page.
  const base = ground + 5, front = ground + 14;
  if (left > 40) {
    neem(left - 182, base, 58); mudHome(left - 104, base); haystack(left - 160, front);
    tiledHome(left - 300, base); neem(left - 372, base, 50); cot(left - 236, front + 2); mudHome(left - 440, base); neem(left - 520, base, 60);
    pots(left - 122, front);
  }
  if (right < W - 40) {
    neem(right + 118, base, 62); tiledHome(right + 6, base); pump(right + 116, front);
    mudHome(right + 180, base); tulsi(right + 152, front); sprite(COW, COW_COLOURS, right + 284, front - 22, 2, false);
    tiledHome(right + 330, base); neem(right + 430, base, 52); haystack(right + 400, front);
  }
}
