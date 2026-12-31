(() => {
  // The line is drawn once, when its path is seen.
  const seen = new IntersectionObserver((all) => all.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("seen-now"); seen.unobserve(e.target); setTimeout(() => e.target.classList.remove("seen-now"), 1300); } }), { threshold: 0.2 });
  document.querySelectorAll(".path").forEach((p) => seen.observe(p));

  // Results in, decision out. Each rate carries its 95% adjusted-Wald interval, so few cases do not look like proof.
  for (const box of document.querySelectorAll(".test")) {
    const T = JSON.parse(box.dataset.test), W = T.words, f = box.querySelector("form"), dot = box.querySelector(".dot"), [sx, sy] = dot.children;
    const verdict = box.querySelector(".verdict"), margin = box.querySelector(".margin"), zone = (k) => box.querySelector(".z." + k);
    const range = (x, n) => { const z2 = 3.8416, p = (x + z2 / 2) / (n + z2), m = 1.96 * Math.sqrt((p * (1 - p)) / (n + z2)); return [Math.max(0, p - m) * 100, Math.min(1, p + m) * 100]; };
    const put = (key, text) => { verdict.dataset.is = key; if (verdict.textContent !== text) verdict.textContent = text; };
    const read = (i) => (/^\d+$/.test(i.value.trim()) ? +i.value : null);
    // The fewest cases that can end in "keep": every one of them without the harm.
    let least = 1;
    while (range(0, least)[1] > T.worse) least++;
    function draw() {
      const n = read(f.n), b = read(f.b), h = read(f.h);
      ["keep", "fix", "undo"].forEach((k) => zone(k).classList.remove("on", "near"));
      margin.textContent = n ? W.margin.replace("%", n).replace("#", Math.round((range(n / 2, n)[1] - range(n / 2, n)[0]) / 2)) : W.least.replace("%", least);
      dot.hidden = true;
      if (!n || b === null || h === null) return put("none", W.none);
      if (b > n || h > n) return put("none", W.impossible);
      const B = range(b, n), H = range(h, n), x = (v) => (Math.min(T.top, v) / T.top) * 100, plot = dot.parentElement.getBoundingClientRect();
      const rb = (b / n) * 100, rh = (h / n) * 100;
      dot.hidden = false;
      dot.style.left = x(rh) + "%"; dot.style.top = 100 - rb + "%";
      sx.style.width = ((x(H[1]) - x(H[0])) / 100) * plot.width + "px"; sx.style.translate = ((x(H[0]) - x(rh)) / 100) * plot.width + "px -50%";
      sy.style.height = ((B[1] - B[0]) / 100) * plot.height + "px"; sy.style.translate = `-50% ${((rb - B[1]) / 100) * plot.height}px`;
      const good = B[0] >= T.better, poor = B[1] < T.better, safe = H[1] <= T.worse, harm = H[0] > T.worse;
      const near = rb >= T.better ? (rh <= T.worse ? "keep" : "fix") : "undo", sure = poor ? "undo" : good && harm ? "fix" : good && safe ? "keep" : null;
      zone(sure || near).classList.add(sure ? "on" : "near");
      put(sure || "wait", W[sure || "wait"]);
    }
    f.addEventListener("input", draw);
    f.addEventListener("submit", (e) => e.preventDefault());
    addEventListener("resize", draw);
    draw();
  }
})();
