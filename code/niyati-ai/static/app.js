const $ = (id) => document.getElementById(id);

async function post(path, data) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  return res.json();
}

$("profile-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const profile = {
    age: Number($("age").value),
    income: Number($("income").value),
    occupation: $("occupation").value,
    gender: $("gender").value,
    has_land: $("has_land").checked,
    rural: $("rural").checked,
    girl_child_under_10: $("girl_child_under_10").checked,
  };
  const { matches } = await post("/api/match", profile);
  $("matches").innerHTML = matches.length
    ? matches.map((m) => `
      <article class="scheme">
        <span class="cat">${m.category}</span>
        <h3>${m.name}</h3>
        <p>${m.benefit}</p>
        <p class="why">Why you match: ${m.why.join("; ")}</p>
        <p class="docs">Documents: ${m.documents.join(", ")}</p>
        <a href="${m.source}" target="_blank" rel="noopener">Official portal</a>
      </article>`).join("")
    : "<p>No schemes matched this profile in the demo dataset.</p>";
});

$("ask-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const result = await post("/api/ask", { question: $("question").value });
  const cites = result.citations
    .map((c) => `<a href="${c.source}" target="_blank" rel="noopener">${c.name}</a>`)
    .join(" · ");
  $("answer").innerHTML = `
    <article class="scheme">
      <p>${result.answer}</p>
      <p class="docs">Sources: ${cites}</p>
    </article>`;
});
