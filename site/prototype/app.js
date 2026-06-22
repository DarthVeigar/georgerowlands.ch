// llm-wiki prototype — minimal, dependency-free.
const REDUCE = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

// ---- theme toggle (persisted; dark by default) ----
(function () {
  const root = document.documentElement;
  const btn = document.getElementById("theme");
  const saved = localStorage.getItem("theme");
  if (saved) root.setAttribute("data-theme", saved);
  if (btn) {
    btn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      localStorage.setItem("theme", next);
      if (window.__redither) window.__redither();
    });
  }
})();

// ---- ascii animation fields (modes: wave, bars, scope, matrix) ----
(function () {
  const ramp = " .:-=+*#%@";
  const blocks = " ▁▂▃▄▅▆▇█";
  const code = "01<>/\\{}=+*[]:;".split("");
  document.querySelectorAll(".ascii-fx").forEach(init);

  function init(el) {
    const C = parseInt(el.dataset.cols, 10) || 36;
    const R = parseInt(el.dataset.rows, 10) || 10;
    const mode = el.dataset.mode || "wave";
    let t = 0, heads, buf, pur;
    if (mode === "matrix") {
      heads = Array.from({ length: C }, () => Math.random() * R);
      buf = Array.from({ length: R }, () => Array(C).fill(" "));
      pur = Array.from({ length: R }, () => Array(C).fill(false));
    }

    function frame() {
      let out = "";
      if (mode === "bars") {
        const lvl = [];
        for (let x = 0; x < C; x++) {
          const a = (Math.sin(x * 0.6 + t * 1.6) + Math.sin(x * 0.17 - t * 1.1) + Math.sin(x * 1.3 + t * 2.3)) / 3;
          lvl[x] = ((a + 1) / 2) * R;
        }
        for (let y = 0; y < R; y++) {
          for (let x = 0; x < C; x++) {
            const f = R - y;
            if (f - 1 >= lvl[x]) out += " ";
            else if (f <= lvl[x]) out += "█";
            else out += blocks[Math.max(1, Math.min(8, Math.round((lvl[x] - (f - 1)) * 8)))];
          }
          out += "\n";
        }
      } else if (mode === "scope") {
        const g = Array.from({ length: R }, () => Array(C).fill(" "));
        const cy = (R - 1) / 2, amp = cy - 0.5;
        for (let x = 0; x < C; x++) {
          const y1 = Math.round(cy + amp * Math.sin(x * 0.45 + t * 2.2));
          const y2 = Math.round(cy + amp * 0.55 * Math.sin(x * 0.9 - t * 1.5));
          if (g[y2]) g[y2][x] = "·";
          if (g[y1]) g[y1][x] = "•";
        }
        out = g.map((r) => r.join("")).join("\n");
      } else if (mode === "matrix") {
        for (let x = 0; x < C; x++) {
          heads[x] += 0.45 + 0.5 * (((x * 37) % 7) / 7);
          const hy = Math.floor(heads[x]) % (R + 8);
          if (hy < R) { buf[hy][x] = code[(Math.random() * code.length) | 0]; pur[hy][x] = Math.random() < 0.16; }
        }
        const tail = 6, esc = (c) => (c === "<" ? "&lt;" : c === ">" ? "&gt;" : c === "&" ? "&amp;" : c);
        for (let y = 0; y < R; y++) {
          for (let x = 0; x < C; x++) {
            const d = (Math.floor(heads[x]) % (R + 8)) - y;
            if (d >= 0 && d < tail && buf[y][x] !== " ") {
              const ch = esc(buf[y][x]);
              out += pur[y][x] ? '<span class="drop">' + ch + "</span>" : ch;
            } else out += " ";
          }
          out += "\n";
        }
      } else {
        for (let y = 0; y < R; y++) {
          for (let x = 0; x < C; x++) {
            const v = Math.sin(x * 0.28 + t * 0.9) + Math.sin(y * 0.5 - t * 0.7) + Math.sin((x + y) * 0.18 + t * 0.5);
            const idx = Math.max(0, Math.min(ramp.length - 1, Math.floor(((v + 3) / 6) * ramp.length)));
            out += ramp[idx];
          }
          out += "\n";
        }
      }
      if (mode === "matrix") el.innerHTML = out; else el.textContent = out;
      t += 0.08;
    }
    frame();
    if (!REDUCE) setInterval(frame, mode === "matrix" ? 95 : 120);
  }
})();

// ---- note metadata: read time + size (bytes), from the rendered text ----
(function () {
  const note = document.querySelector(".note");
  if (!note) return;
  const chars = note.textContent.length;
  const words = note.textContent.trim().split(/\s+/).filter(Boolean).length;
  const minutes = Math.max(1, Math.round(words / 200));
  const readEl = document.querySelector(".m-read");
  const sizeEl = document.querySelector(".m-size");
  if (readEl) readEl.textContent = "read: ~" + minutes + " min";
  if (sizeEl) sizeEl.textContent = "size: " + chars.toLocaleString("en-US").replace(/,/g, "'") + " B";
})();

// ---- per-figure background flip ----
(function () {
  document.querySelectorAll(".fig-flip").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest("figure").classList.toggle("flip"));
  });
})();

// ---- clickable section headers: click sets the URL hash (skips text selection) ----
(function () {
  document.querySelectorAll(".note h2[id], .note h3[id]").forEach((h) => {
    h.addEventListener("click", () => {
      if (window.getSelection && String(window.getSelection())) return;
      location.hash = h.id;
    });
  });
})();

// ---- table-of-contents scroll-spy (no smooth-scroll; just active state) ----
(function () {
  const toc = document.querySelector(".toc");
  if (!toc) return;
  const links = [...toc.querySelectorAll('a[href^="#"]')];
  const byId = new Map(links.map((a) => [a.getAttribute("href").slice(1), a]));
  const heads = [...document.querySelectorAll(".note h2[id], .note h3[id]")];
  if (!heads.length) return;

  function update() {
    const y = window.scrollY + 92;
    let current = heads[0].id;
    for (const h of heads) if (h.offsetTop <= y) current = h.id;
    links.forEach((a) => a.classList.remove("active"));
    const a = byId.get(current);
    if (a) a.classList.add("active");
  }
  update();
  window.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
})();

// ---- contained drifting knowledge-graph constellation ----
(function () {
  document.querySelectorAll("canvas.head-graph, canvas.sep-graph").forEach(initConstellation);

  function initConstellation(cv) {
  const ctx = cv.getContext("2d");
  const dpr = window.devicePixelRatio || 1;
  let w = 0, h = 0, nodes = [], sel = 0, t = 0;

  function resize() {
    const r = cv.getBoundingClientRect();
    w = r.width; h = r.height;
    cv.width = w * dpr; cv.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function build() {
    nodes = [];
    // density scales mostly with width so wide/flat separators stay well-connected
    const N = Math.max(8, Math.min(26, Math.round((w + 2 * h) / 55)));
    for (let i = 0; i < N; i++) {
      nodes.push({
        x: Math.random() * w, y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.18, vy: (Math.random() - 0.5) * 0.18,
      });
    }
  }
  function step() {
    const fg = css("--fg"), line = css("--line"), accent = css("--accent"), bg = css("--bg");
    ctx.clearRect(0, 0, w, h);

    // edges between near nodes, tracking how many each node gets
    ctx.strokeStyle = line; ctx.lineWidth = 1;
    const degree = new Array(nodes.length).fill(0);
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
        const d = Math.hypot(dx, dy);
        if (d < 96) {
          degree[i]++; degree[j]++;
          ctx.globalAlpha = 0.72;
          ctx.beginPath();
          ctx.moveTo(nodes[i].x, nodes[i].y);
          ctx.lineTo(nodes[j].x, nodes[j].y);
          ctx.stroke();
        }
      }
    }
    // guarantee no lone vertex: connect any unconnected node to its nearest neighbor
    for (let i = 0; i < nodes.length; i++) {
      if (degree[i] > 0) continue;
      let best = -1, bestD = Infinity;
      for (let j = 0; j < nodes.length; j++) {
        if (i === j) continue;
        const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
        const d = dx * dx + dy * dy;
        if (d < bestD) { bestD = d; best = j; }
      }
      if (best >= 0) {
        degree[i]++; degree[best]++;
        ctx.globalAlpha = 0.72;
        ctx.beginPath();
        ctx.moveTo(nodes[i].x, nodes[i].y);
        ctx.lineTo(nodes[best].x, nodes[best].y);
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;

    // nodes (small pixel squares); selected one pulses in accent
    nodes.forEach((n, i) => {
      if (!REDUCE) {
        n.x += n.vx; n.y += n.vy;
        if (n.x < 4 || n.x > w - 4) n.vx *= -1;
        if (n.y < 4 || n.y > h - 4) n.vy *= -1;
      }
      if (i === sel) {
        const pr = 3 + (Math.sin(t * 0.12) + 1) * 2.5;
        ctx.strokeStyle = accent; ctx.globalAlpha = 0.6;
        ctx.strokeRect(n.x - pr, n.y - pr, pr * 2, pr * 2);
        ctx.globalAlpha = 1;
        ctx.fillStyle = accent;
        ctx.fillRect(n.x - 2, n.y - 2, 4, 4);
      } else {
        ctx.fillStyle = fg;
        ctx.fillRect(n.x - 1.5, n.y - 1.5, 3, 3);
      }
    });

    t += 1;
    if (!REDUCE && t % 110 === 0) sel = (Math.random() * nodes.length) | 0;
  }

  resize(); build(); step();
  if (!REDUCE) {
    let raf;
    const loop = () => { step(); raf = requestAnimationFrame(loop); };
    raf = requestAnimationFrame(loop);
    window.addEventListener("resize", () => { resize(); build(); });
  } else {
    window.addEventListener("resize", () => { resize(); build(); step(); });
  }
  }
})();

// ---- interactive knowledge graph (nodes = pages, edges = wikilinks) ----
(function () {
  const NODES = [
    { slug: "attention", title: "Attention", url: "note.html" },
    { slug: "multi-head-attention", title: "Multi-head attention", url: "#" },
    { slug: "transformer", title: "Transformer", url: "transformer.html" },
    { slug: "positional-encoding", title: "Positional encoding", url: "#" },
    { slug: "residual-connections", title: "Residual connections", url: "#" },
    { slug: "layer-normalization", title: "Layer normalization", url: "#" },
    { slug: "language-modeling", title: "Language modeling", url: "#" },
    { slug: "byte-pair-encoding", title: "Byte-pair encoding", url: "#" },
    { slug: "attention-2017", title: "Attention Is All You Need (2017)", url: "#" },
    { slug: "gpt2-2019", title: "GPT-2 (2019)", url: "#" },
  ];
  const EDGES = [
    [0,1],[0,2],[0,6],[0,8],[1,2],[1,8],[2,3],[2,4],[2,5],[2,6],[2,8],[2,9],
    [3,8],[4,8],[5,8],[6,7],[6,9],[7,9],
  ];
  // adjacency list, used by the homepage graph's idle random walk
  const ADJ = NODES.map(() => []);
  for (const [a, b] of EDGES) { ADJ[a].push(b); ADJ[b].push(a); }

  document.querySelectorAll("canvas.kg-canvas").forEach(initGraph);

  function initGraph(cv) {
    const ctx = cv.getContext("2d");
    const dpr = window.devicePixelRatio || 1;
    const titleEl = (cv.closest(".kg, .home-graph") || cv.parentElement).querySelector(".kg-title");
    const current = cv.dataset.current || "";
    const idleTour = !current; // the homepage graph (no current page) auto-tours nodes when idle
    const curIdx = NODES.findIndex((n) => n.slug === current); // -1 on the homepage
    const P = NODES.map(() => ({ x: 0, y: 0, vx: 0, vy: 0 }));
    let w = 0, h = 0, hovered = -1, placed = false, L = 60, REP = 900, spot = -1, frame = 0;
    // idle random-walk state: a token crawls wFrom -> wTo along an edge (wP = progress 0..1), pausing (dwell) at each node
    let wFrom = -1, wTo = -1, wP = 0, wPrev = -1, dwell = 0;

    function resize() {
      const r = cv.getBoundingClientRect();
      w = r.width; h = r.height;
      cv.width = w * dpr; cv.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      L = Math.max(40, Math.min(190, Math.sqrt((w * h) / Math.max(1, NODES.length)) * 0.62));
      REP = L * L * 0.55;
      if (!placed) {
        P.forEach((p) => { p.x = w * (0.2 + 0.6 * Math.random()); p.y = h * (0.2 + 0.6 * Math.random()); });
        placed = true;
      }
    }
    function sim() {
      const pad = 9, cx = w / 2, cy = h / 2;
      for (let i = 0; i < P.length; i++) {
        for (let j = i + 1; j < P.length; j++) {
          const dx = P[i].x - P[j].x, dy = P[i].y - P[j].y;
          const d2 = dx * dx + dy * dy + 0.01, d = Math.sqrt(d2);
          const f = REP / d2, fx = (dx / d) * f, fy = (dy / d) * f;
          P[i].vx += fx; P[i].vy += fy; P[j].vx -= fx; P[j].vy -= fy;
        }
      }
      for (const [a, b] of EDGES) {
        const dx = P[b].x - P[a].x, dy = P[b].y - P[a].y, d = Math.hypot(dx, dy) + 0.01;
        const f = (d - L) * 0.02, fx = (dx / d) * f, fy = (dy / d) * f;
        P[a].vx += fx; P[a].vy += fy; P[b].vx -= fx; P[b].vy -= fy;
      }
      for (let i = 0; i < P.length; i++) {
        P[i].vx += (cx - P[i].x) * 0.004 + (Math.random() - 0.5) * 0.05;
        P[i].vy += (cy - P[i].y) * 0.004 + (Math.random() - 0.5) * 0.05;
        P[i].vx *= 0.82; P[i].vy *= 0.82;
        const sp = Math.hypot(P[i].vx, P[i].vy);
        if (sp > 2) { P[i].vx *= 2 / sp; P[i].vy *= 2 / sp; }
        P[i].x = Math.max(pad, Math.min(w - pad, P[i].x + P[i].vx));
        P[i].y = Math.max(pad, Math.min(h - pad, P[i].y + P[i].vy));
      }
    }
    function draw() {
      const fg = css("--fg"), line = css("--line"), accent = css("--accent"), bg = css("--bg"), muted = css("--muted");
      // hover wins; otherwise the homepage shows the walk token, a note page shows its own node
      const active = hovered >= 0 ? hovered : (spot >= 0 ? spot : curIdx);
      ctx.clearRect(0, 0, w, h);
      ctx.lineWidth = 1;
      for (const [a, b] of EDGES) {
        const hot = active >= 0 && (a === active || b === active);
        ctx.strokeStyle = hot ? accent : line;
        ctx.globalAlpha = hot ? 0.95 : 0.72;
        ctx.beginPath(); ctx.moveTo(P[a].x, P[a].y); ctx.lineTo(P[b].x, P[b].y); ctx.stroke();
      }
      ctx.globalAlpha = 1;
      NODES.forEach((node, i) => {
        if (i === active) {
          ctx.strokeStyle = accent; ctx.globalAlpha = 0.5;
          ctx.strokeRect(P[i].x - 5, P[i].y - 5, 10, 10); ctx.globalAlpha = 1;
          ctx.fillStyle = accent; ctx.fillRect(P[i].x - 2.5, P[i].y - 2.5, 5, 5);
        } else if (node.slug === current) {
          ctx.fillStyle = accent; ctx.fillRect(P[i].x - 2, P[i].y - 2, 4, 4);
        } else {
          ctx.fillStyle = fg; ctx.fillRect(P[i].x - 1.5, P[i].y - 1.5, 3, 3);
        }
      });

      // homepage idle walk: a token crawling along the current edge
      if (idleTour && hovered < 0 && dwell === 0 && wTo >= 0 && wTo !== wFrom) {
        const tx = P[wFrom].x + (P[wTo].x - P[wFrom].x) * wP;
        const ty = P[wFrom].y + (P[wTo].y - P[wFrom].y) * wP;
        ctx.fillStyle = accent;
        ctx.fillRect(tx - 2, ty - 2, 4, 4);
      }

      // homepage: draw the active node's title right on the graph
      if (idleTour && active >= 0) {
        const node = P[active], label = NODES[active].title;
        ctx.font = "12px ui-monospace, SFMono-Regular, Menlo, monospace";
        ctx.textBaseline = "middle";
        const tw = ctx.measureText(label).width;
        let lx = node.x + 10;
        if (lx + tw > w - 6) lx = node.x - 10 - tw;
        const ly = Math.max(11, Math.min(h - 11, node.y));
        ctx.fillStyle = bg; ctx.globalAlpha = 0.7; ctx.fillRect(lx - 4, ly - 9, tw + 8, 18); ctx.globalAlpha = 1;
        ctx.fillStyle = accent; ctx.fillText(label, lx, ly);
        ctx.textBaseline = "alphabetic";
      }
    }

    // advance the idle random walk one frame: dwell at a node, then crawl to a random neighbour
    function pickNext() {
      const nbrs = ADJ[wFrom];
      if (!nbrs.length) { wTo = wFrom; wP = 1; return; }
      let pool = nbrs.filter((n) => n !== wPrev); // avoid immediately backtracking
      if (!pool.length) pool = nbrs;
      wPrev = wFrom;
      wTo = pool[(Math.random() * pool.length) | 0];
      wP = 0;
    }
    function walkStep() {
      if (wFrom < 0) { wFrom = (Math.random() * NODES.length) | 0; spot = wFrom; wTo = -1; dwell = 16; return; }
      if (dwell > 0) { if (--dwell === 0) pickNext(); return; }
      if (wTo < 0) { pickNext(); return; }
      const dx = P[wTo].x - P[wFrom].x, dy = P[wTo].y - P[wFrom].y;
      const dist = Math.max(1, Math.hypot(dx, dy));
      wP += 0.85 / dist; // ~constant pixel speed regardless of edge length
      if (wP >= 1) { wFrom = wTo; wTo = -1; spot = wFrom; dwell = 16; } // arrived; pause, then walk on
      else spot = wP < 0.5 ? wFrom : wTo; // hand the label/highlight over at the midpoint
    }

    resize();
    if (titleEl && curIdx >= 0) titleEl.textContent = NODES[curIdx].title; // note page: name the current node by default
    if (REDUCE) {
      for (let k = 0; k < 280; k++) sim();
      draw();
      window.addEventListener("resize", () => { placed = false; resize(); for (let k = 0; k < 280; k++) sim(); draw(); });
    } else {
      const loop = () => {
        sim();
        frame++;
        if (idleTour && hovered < 0) walkStep(); // walk only when idle; hover takes over
        draw();
        requestAnimationFrame(loop);
      };
      requestAnimationFrame(loop);
      window.addEventListener("resize", () => { placed = false; resize(); });
    }

    function pick(e) {
      const r = cv.getBoundingClientRect();
      const mx = e.clientX - r.left, my = e.clientY - r.top;
      let best = -1, bd = 10;
      for (let i = 0; i < P.length; i++) {
        const d = Math.hypot(P[i].x - mx, P[i].y - my);
        if (d < bd) { bd = d; best = i; }
      }
      return best;
    }
    cv.addEventListener("mousemove", (e) => {
      const best = pick(e);
      if (best === hovered) return;
      hovered = best;
      cv.style.cursor = best >= 0 ? "pointer" : "default";
      if (titleEl) titleEl.textContent = best >= 0 ? NODES[best].title : (curIdx >= 0 ? NODES[curIdx].title : "");
      if (REDUCE) draw();
    });
    cv.addEventListener("mouseleave", () => {
      hovered = -1; cv.style.cursor = "default";
      if (titleEl) titleEl.textContent = curIdx >= 0 ? NODES[curIdx].title : "";
      if (REDUCE) draw();
    });
    cv.addEventListener("click", () => {
      if (hovered >= 0 && NODES[hovered].url && NODES[hovered].url !== "#") {
        window.location.href = NODES[hovered].url;
      }
    });
  }
})();

// ---- bottom-right loader: cycling status under the ascii field ----
(function () {
  const msgEl = document.querySelector(".lo-msg");
  if (!msgEl || REDUCE) return;
  const msgs = [
    "running floyd-warshall", "computing max-flow", "running dijkstra",
    "exploring breadth-first", "running tarjan", "iterating pagerank",
    "building spanning tree", "sorting topologically", "detecting cycles",
    "resolving wikilinks", "indexing nodes",
  ];
  let i = -1;
  setInterval(() => {
    let n; do { n = (Math.random() * msgs.length) | 0; } while (n === i); // no immediate repeat
    msgEl.textContent = msgs[(i = n)];
  }, 1700);
})();
