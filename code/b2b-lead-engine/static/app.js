const $ = (id) => document.getElementById(id);

async function analyse(lead) {
  const res = await fetch("/api/analyse", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(lead),
  });
  const r = await res.json();
  const intents = r.intents
    .map((i) => `${i.intent} (${i.score})`)
    .join(", ") || "none detected";
  const pains = r.pain_points.map((p) => p.pain).join(", ") || "none detected";
  $("result").innerHTML = `
    <article class="scheme">
      <p><b>Intents:</b> ${intents}</p>
      <p><b>Pain points:</b> ${pains}</p>
      <p><b>Urgency:</b> ${r.urgency.level} (${r.urgency.score}) — signals: ${r.urgency.signals.join(", ") || "none"}</p>
      <p><b>Outreach draft</b></p>
      <pre style="white-space:pre-wrap;color:#c7d5e8;">${r.outreach_draft}</pre>
    </article>`;
}

$("lead-form").addEventListener("submit", (e) => {
  e.preventDefault();
  analyse({
    name: $("name").value,
    company: $("company").value,
    signals: $("signals").value,
  });
});

fetch("/api/leads").then((r) => r.json()).then(({ leads, evaluation }) => {
  $("samples").innerHTML = leads.map((lead, i) => `
    <article class="scheme">
      <h3>${lead.name} — ${lead.role}, ${lead.company}</h3>
      <p>${lead.signals}</p>
      <button data-i="${i}">Analyse this lead</button>
    </article>`).join("");
  document.querySelectorAll("#samples button").forEach((btn) => {
    btn.addEventListener("click", () => {
      const lead = leads[Number(btn.dataset.i)];
      $("name").value = lead.name;
      $("company").value = lead.company;
      $("signals").value = lead.signals;
      analyse(lead);
    });
  });
  $("evaluation").textContent =
    `Intent-detection accuracy on labeled sample: ${evaluation.correct}/${evaluation.total} (${Math.round(evaluation.accuracy * 100)}%) — demo metric only.`;
});
