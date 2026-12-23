const filterForm = document.getElementById("filter-form");

if (filterForm) {
  filterForm.querySelectorAll("select").forEach((select) => {
    select.addEventListener("change", () => filterForm.submit());
  });

  const search = document.getElementById("search-input");
  let timer;
  search.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(() => filterForm.submit(), 600);
  });

  // Put the cursor back at the end of the search box after the page reloads
  if (search.value) {
    search.focus();
    search.setSelectionRange(search.value.length, search.value.length);
  }
}

// Dismiss message banners: close button, or automatically after 5 seconds
document.querySelectorAll(".message").forEach((msg) => {
  const remove = () => msg.remove();
  msg.querySelector(".message-close").addEventListener("click", remove);
  setTimeout(remove, 5000);
});

// Chat: send with fetch, receive by polling every 4 seconds
const chat = document.getElementById("chat");
if (chat) {
  const pollUrl = chat.dataset.pollUrl;
  let lastId = parseInt(chat.dataset.lastId, 10) || 0;
  const list = document.getElementById("chat-list");
  const form = document.getElementById("message-form");
  const input = document.getElementById("message-body");

  const scrollDown = () => { list.scrollTop = list.scrollHeight; };

  function addMessage(m) {
    const empty = document.getElementById("chat-empty");
    if (empty) empty.remove();

    const bubble = document.createElement("div");
    bubble.className = "bubble " + (m.mine ? "mine" : "theirs");
    const text = document.createElement("p");
    text.textContent = m.body; // textContent keeps user text from being run as HTML
    const time = document.createElement("span");
    time.className = "bubble-time";
    time.textContent = m.time;
    bubble.append(text, time);
    list.appendChild(bubble);

    lastId = Math.max(lastId, m.id);
    scrollDown();
  }

  async function poll() {
    if (document.hidden) return;
    try {
      const res = await fetch(pollUrl + "?after=" + lastId);
      if (!res.ok) return;
      const data = await res.json();
      data.messages.forEach(addMessage);
    } catch (err) {
      // network hiccup: try again on the next tick
    }
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!input.value.trim()) return;
    try {
      const res = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { "X-Requested-With": "XMLHttpRequest" },
      });
      if (res.ok) {
        addMessage((await res.json()).message);
        input.value = "";
      }
    } catch (err) {
      form.submit(); // fall back to a normal page reload
    }
  });

  // Enter sends, Shift+Enter makes a new line
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      form.requestSubmit();
    }
  });

  scrollDown();
  setInterval(poll, 4000);
}

// Prevent double submits on normal forms (the chat form is handled separately)
document.querySelectorAll("form[method='post']").forEach((f) => {
  if (f.id === "message-form") return;
  f.addEventListener("submit", () => {
    const btn = f.querySelector("button[type='submit']");
    if (btn) setTimeout(() => { btn.disabled = true; }, 0);
  });
});

// Live hero background: drifting nodes that link up and reach toward the cursor
const heroCanvas = document.getElementById("hero-canvas");
if (heroCanvas) {
  const wrap = document.getElementById("hero-wrap");
  const ctx = heroCanvas.getContext("2d");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const mouse = { x: null, y: null };
  let w = 0, h = 0, nodes = [];

  function resize() {
    const dpr = window.devicePixelRatio || 1;
    const rect = wrap.getBoundingClientRect();
    w = rect.width;
    h = rect.height;
    heroCanvas.width = w * dpr;
    heroCanvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const count = Math.min(90, Math.floor((w * h) / 14000));
    nodes = Array.from({ length: count }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.4,
      vy: (Math.random() - 0.5) * 0.4,
      r: Math.random() * 1.5 + 1,
    }));
    draw();
  }

  function draw() {
    ctx.clearRect(0, 0, w, h);

    for (const n of nodes) {
      if (!reduceMotion) {
        n.x += n.vx;
        n.y += n.vy;
        if (n.x < 0 || n.x > w) n.vx *= -1;
        if (n.y < 0 || n.y > h) n.vy *= -1;
      }
      ctx.beginPath();
      ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
      ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
      ctx.fill();
    }

    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x;
        const dy = nodes[i].y - nodes[j].y;
        const dist = Math.hypot(dx, dy);
        if (dist < 120) {
          ctx.strokeStyle = "rgba(147, 197, 253, " + (1 - dist / 120) * 0.5 + ")";
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(nodes[i].x, nodes[i].y);
          ctx.lineTo(nodes[j].x, nodes[j].y);
          ctx.stroke();
        }
      }
      if (mouse.x !== null) {
        const dist = Math.hypot(nodes[i].x - mouse.x, nodes[i].y - mouse.y);
        if (dist < 160) {
          ctx.strokeStyle = "rgba(245, 158, 11, " + (1 - dist / 160) * 0.8 + ")";
          ctx.beginPath();
          ctx.moveTo(nodes[i].x, nodes[i].y);
          ctx.lineTo(mouse.x, mouse.y);
          ctx.stroke();
        }
      }
    }
  }

  function loop() {
    if (!document.hidden) draw();
    requestAnimationFrame(loop);
  }

  wrap.addEventListener("mousemove", (e) => {
    const rect = wrap.getBoundingClientRect();
    mouse.x = e.clientX - rect.left;
    mouse.y = e.clientY - rect.top;
  });
  wrap.addEventListener("mouseleave", () => { mouse.x = mouse.y = null; });
  window.addEventListener("resize", resize);

  resize();
  if (!reduceMotion) loop();
}
