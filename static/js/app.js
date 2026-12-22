const $ = (id) => document.getElementById(id);
const clock = (s) => [Math.floor(s / 60), s % 60].map((n) => String(n).padStart(2, "0")).join(":");

document.querySelectorAll("[data-confirm]").forEach((f) =>
  f.addEventListener("submit", (e) => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));

if ($("elapsed")) {
  const began = Date.now() - $("elapsed").dataset.seconds * 1000;
  const tick = () => ($("elapsed").textContent = clock(Math.floor((Date.now() - began) / 1000)));
  tick(); setInterval(tick, 1000);
}

if ($("pomo")) {
  let length = 1500, left = 1500, timer = null, end = 0;
  const show = () => ($("pomo").textContent = clock(left));
  const pause = () => { clearInterval(timer); timer = null; };
  $("start").onclick = () => {
    if (timer || !left) return;
    end = Date.now() + left * 1000;  // stays accurate in background tabs
    timer = setInterval(() => {
      left = Math.max(0, Math.round((end - Date.now()) / 1000)); show();
      if (!left) { pause(); alert("Time is up!"); }
    }, 250);
  };
  $("pause").onclick = pause;
  $("reset").onclick = () => { pause(); left = length; show(); };
  document.querySelectorAll("[data-minutes]").forEach((b) =>
    (b.onclick = () => { length = b.dataset.minutes * 60; $("reset").onclick(); }));
}

function drawCharts(s) {
  if (!window.Chart) return;
  const draw = (id, type, labels, data) => new Chart($(id), {
    type,
    data: { labels, datasets: [{ label: id === "tasks" ? "Tasks" : "Hours", data,
      backgroundColor: ["bar", "line"].includes(type) ? "#3346c9" : ["#3346c9", "#f2a93b", "#22a48a", "#d9546b", "#7b61d1"],
      borderColor: type === "line" ? "#3346c9" : "#fff" }] },
    options: { maintainAspectRatio: false },
  });
  draw("weekly", "bar", s.labels.slice(-7), s.hours.slice(-7));
  draw("trend", "line", s.labels, s.hours);
  draw("subjects", "pie", s.subjects, s.subject_hours);
  draw("tasks", "doughnut", ["Completed", "Pending"], [s.completed, s.pending]);
}
