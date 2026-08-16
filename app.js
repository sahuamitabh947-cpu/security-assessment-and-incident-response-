const API = "/api";

async function apiFetch(endpoint, options = {}) {
  const res = await fetch(`${API}${endpoint}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.message || `Request failed: ${res.status}`);
  }
  return res.json();
}

function showToast(message) {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

function badge(text, type) {
  const cls = type || text.toLowerCase().replace(/\s+/g, "_");
  return `<span class="badge badge-${cls}">${text}</span>`;
}

function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function riskColor(score) {
  if (score >= 70) return "var(--critical)";
  if (score >= 40) return "var(--high)";
  if (score >= 20) return "var(--medium)";
  return "var(--low)";
}

function riskMeter(score) {
  return `<div class="risk-meter">
    <div class="meter"><div class="meter-fill" style="width:${score}%;background:${riskColor(score)}"></div></div>
    <span>${score}</span>
  </div>`;
}

function openModal(id) {
  document.getElementById(id).classList.add("active");
}

function closeModal(id) {
  document.getElementById(id).classList.remove("active");
}

function setActiveNav(page) {
  document.querySelectorAll(".nav-links a").forEach((a) => {
    a.classList.toggle("active", a.dataset.page === page);
  });
}

function getFormData(formId) {
  const form = document.getElementById(formId);
  const data = {};
  new FormData(form).forEach((value, key) => {
    if (value !== "") data[key] = value;
  });
  return data;
}

function populateSelect(selectId, items, valueKey, labelKey, placeholder) {
  const sel = document.getElementById(selectId);
  if (!sel) return;
  sel.innerHTML = `<option value="">${placeholder || "Select..."}</option>`;
  items.forEach((item) => {
    sel.innerHTML += `<option value="${item[valueKey]}">${item[labelKey]}</option>`;
  });
}

document.querySelectorAll(".modal-overlay").forEach((overlay) => {
  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) overlay.classList.remove("active");
  });
});
