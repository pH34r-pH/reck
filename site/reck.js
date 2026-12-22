const root = document.documentElement, $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const store = { get(k) { try { return localStorage.getItem(k) } catch { return null } }, set(k, v) { try { localStorage.setItem(k, v) } catch {} } };

// Day and night
const light = $("#light"), dark = matchMedia("(prefers-color-scheme: dark)");
const isDark = () => root.dataset.theme ? root.dataset.theme === "dark" : dark.matches;
const label = () => { light.textContent = isDark() ? "Day" : "Night"; light.setAttribute("aria-label", isDark() ? "Switch to the day page" : "Switch to the night page") };
light.addEventListener("click", () => { root.dataset.theme = isDark() ? "light" : "dark"; store.set("reck-light", root.dataset.theme); label() });
dark.addEventListener("change", label);
label();

// Stories followed to the end, remembered on this device only
let read = new Set();
try { read = new Set(JSON.parse(store.get("reck-read") || "[]")) } catch {}
$$("[data-slug]").forEach(e => { if (read.has(e.dataset.slug) && e.tagName !== "ARTICLE") e.dataset.read = "" });

// The wall of cords
const which = $("#which");
if (which) {
  if (read.size) which.textContent = read.size === 1 ? "The bright one is the story you have followed to the end." : `The bright ones are the ${read.size} you have followed to the end.`;
  const rest = which.textContent;
  $$(".cords a").forEach(a => {
    for (const e of ["pointerenter", "focus"]) a.addEventListener(e, () => which.textContent = a.dataset.title);
    for (const e of ["pointerleave", "blur"]) a.addEventListener(e, () => which.textContent = rest);
  });
}

// Finding a story
const find = $("#find");
if (find) {
  const run = () => {
    const want = find.value.toLowerCase().replaceAll("'", "’").split(/\s+/).filter(Boolean);
    let any = false;
    $$(".group").forEach(g => {
      let some = false;
      $$("li", g).forEach(li => { const hit = want.every(w => li.dataset.find.includes(w)); li.hidden = !hit; some ||= hit });
      g.hidden = !some; any ||= some;
    });
    $("#none").hidden = any;
  };
  find.addEventListener("input", run);
  if (find.value) run();
}

// Following the cord down
const story = $("#story"), knots = $$(".follow-cord circle"), article = $("article[data-slug]");
if (story && article) {
  let waiting = false;
  const follow = () => {
    waiting = false;
    const box = story.getBoundingClientRect(), gone = (innerHeight * .5 - box.top) / box.height;
    const at = Math.min(7, Math.floor(gone * 8));
    knots.forEach((k, i) => { k.classList.toggle("past", i < at || gone >= 1); k.classList.toggle("at", i === at && gone < 1) });
    if (box.bottom < innerHeight && !read.has(article.dataset.slug)) { read.add(article.dataset.slug); store.set("reck-read", JSON.stringify([...read])) }
  };
  addEventListener("scroll", () => { if (!waiting) { waiting = true; requestAnimationFrame(follow) } }, { passive: true });
  addEventListener("resize", follow);
  follow();
}
