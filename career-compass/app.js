let currentProfile = null;
let currentResult = null;

const form = document.querySelector("#profile-form");
const results = document.querySelector("#results");
const recommendationList = document.querySelector("#recommendation-list");
const formMessage = document.querySelector("#form-message");

document.querySelectorAll(".suggestions button").forEach((button) => {
  button.addEventListener("click", () => {
    const input = document.querySelector(`#${button.parentElement.dataset.target}`);
    const values = input.value ? input.value.split(",").map((item) => item.trim()).filter(Boolean) : [];
    if (!values.some((value) => value.toLowerCase() === button.textContent.toLowerCase())) {
      values.push(button.textContent);
      input.value = values.join(", ");
    }
  });
});

document.querySelector(".mobile-menu").addEventListener("click", () => {
  document.querySelector(".sidebar").classList.toggle("open");
});

document.querySelectorAll(".nav-item").forEach((item) => {
  item.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((link) => link.classList.remove("active"));
    item.classList.add("active");
    document.querySelector(".sidebar").classList.remove("open");
  });
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formMessage.textContent = "";
  const submit = form.querySelector(".primary-button");
  submit.disabled = true;
  submit.firstChild.textContent = "Finding matches ";

  const payload = {
    interests: document.querySelector("#interests").value,
    skills: document.querySelector("#skills").value,
    subjects: document.querySelector("#subjects").value,
    work_styles: document.querySelector("#work_styles").value,
    goals: document.querySelector("#goals").value,
  };

  try {
    const response = await fetch("/api/recommend", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Could not create recommendations.");
    currentProfile = data.profile;
    currentResult = data.result;
    renderResults(data.result.recommendations);
  } catch (error) {
    formMessage.textContent = error.message;
  } finally {
    submit.disabled = false;
    submit.firstChild.textContent = "Find my matches ";
  }
});

function renderResults(recommendations) {
  recommendationList.innerHTML = recommendations.map((item, index) => {
    const matched = Object.values(item.matched)
      .flat()
      .filter(Boolean)
      .slice(0, 5);
    const tags = matched.length
      ? matched.map((value) => `<span>${escapeHtml(value)}</span>`).join("")
      : `<span>Broad exploration match</span>`;
    return `
      <article class="career-card" style="animation-delay:${index * 70}ms">
        <div class="career-rank">${index + 1}</div>
        <div>
          <h3>${escapeHtml(item.career)}</h3>
          <p>${escapeHtml(item.description)}</p>
          <div class="match-tags">${tags}</div>
        </div>
        <div class="score-wrap">
          <span class="score">${item.score}%</span>
          <span class="score-label">match score</span>
        </div>
      </article>`;
  }).join("");
  results.hidden = false;
  results.scrollIntoView({ behavior: "smooth", block: "start" });
  document.querySelectorAll(".nav-item").forEach((link) => link.classList.remove("active"));
  document.querySelector('.nav-item[href="#results"]').classList.add("active");
}

document.querySelector("#apply-feedback").addEventListener("click", async () => {
  if (!currentProfile) return;
  const feedback = document.querySelector("#feedback").value.trim();
  try {
    const response = await fetch("/api/adapt", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ profile: currentProfile, feedback }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.message || "Could not update profile.");
    currentProfile = data.profile;
    currentResult = data.result;
    renderResults(data.result.recommendations);
  } catch (error) {
    alert(error.message);
  }
});

document.querySelector("#download-report").addEventListener("click", async () => {
  if (!currentProfile || !currentResult) return;
  const response = await fetch("/api/report", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ profile: currentProfile, recommendations: currentResult.recommendations }),
  });
  const text = await response.text();
  const blob = new Blob([text], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "career-guidance-report.txt";
  anchor.click();
  URL.revokeObjectURL(url);
});

function escapeHtml(value) {
  const element = document.createElement("span");
  element.textContent = value;
  return element.innerHTML;
}
