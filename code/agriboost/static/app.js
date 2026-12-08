const $ = (id) => document.getElementById(id);

fetch("/api/crops").then((r) => r.json()).then(({ crops }) => {
  $("crop").innerHTML = crops
    .map((c) => `<option value="${c.id}">${c.name_en} (${c.name_ta})</option>`)
    .join("");
});

$("rec-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const res = await fetch("/api/recommend", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      crop_id: $("crop").value,
      area_acres: Number($("area").value),
      soil_type: $("soil_type").value,
      soil_n: $("soil_n").value,
      soil_p: $("soil_p").value,
      soil_k: $("soil_k").value,
    }),
  });
  const r = await res.json();
  if (r.error) { $("result").innerHTML = `<p>${r.error}</p>`; return; }
  const fert = Object.entries(r.fertilizers)
    .map(([name, f]) => `<li><b>${name.toUpperCase()}</b>: ${f.kg} kg (${f.bags} bags of ${f.bag_kg} kg)</li>`)
    .join("");
  const schedule = r.schedule
    .map((s) => `<li>${s.stage_en} (${s.stage_ta}): urea ${s.urea_kg} kg — ${s.note_en}</li>`)
    .join("");
  const warnings = r.warnings.map((w) => `<p class="why">⚠ ${w}</p>`).join("");
  $("result").innerHTML = `
    <article class="scheme">
      <h3>${r.crop} (${r.crop_ta}) — ${r.area_acres} acre(s)</h3>
      <p>Nutrient need: N ${r.nutrient_need_kg.n} kg · P ${r.nutrient_need_kg.p} kg · K ${r.nutrient_need_kg.k} kg</p>
      <ul>${fert}</ul>
      <p><b>Application schedule</b></p>
      <ul>${schedule}</ul>
      ${warnings}
      <p>${r.guide_en}</p>
      <p class="docs">${r.guide_ta}</p>
    </article>`;
});
