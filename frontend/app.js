/* ═══════════════════════════════════════════
   SpamShield AI — app.js
   Frontend logic: API calls, UI updates
════════════════════════════════════════════ */

const API = "http://localhost:5000/api";
let analysisHistory = JSON.parse(localStorage.getItem("spamHistory") || "[]");
let examplesData = null;

// ── Tab Navigation ───────────────────────────────────
function showTab(tab) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.remove("active"));
  document.querySelectorAll(".nav-pill").forEach(el => el.classList.remove("active"));
  document.getElementById(`tab${tab.charAt(0).toUpperCase() + tab.slice(1)}`).classList.add("active");
  document.getElementById(`nav${tab.charAt(0).toUpperCase() + tab.slice(1)}`).classList.add("active");

  if (tab === "analytics") loadMetrics();
}

// ── Character Counter ────────────────────────────────
const emailInput = document.getElementById("emailInput");
const charCount  = document.getElementById("charCount");
emailInput.addEventListener("input", () => {
  const len = emailInput.value.length;
  charCount.textContent = `${len} / 2000`;
  charCount.style.color = len > 1800 ? "var(--red)" : len > 1500 ? "var(--yellow)" : "";
});

// ── Load Examples ────────────────────────────────────
async function loadExample(type) {
  if (!examplesData) {
    try {
      const res = await fetch(`${API}/examples`);
      examplesData = await res.json();
    } catch {
      // Fallback examples if API is not connected yet
      examplesData = {
        spam_examples: [
          "Congratulations! You've won a $1,000,000 prize! Click here to claim NOW! Limited time offer expires tonight!",
          "URGENT: Your account has been compromised. Verify immediately or lose access! Click link now!",
          "FREE iPhone 15 for selected customers! Limited time offer. Click to claim your gift now!"
        ],
        ham_examples: [
          "Hey, can we reschedule our meeting to Thursday at 3 PM? I have a conflict on Tuesday afternoon.",
          "Please find the quarterly sales report attached. Looking forward to your feedback on the Q3 numbers.",
          "Your package has been shipped and will arrive by Friday. Tracking number: 1Z999AA10123456784."
        ]
      };
    }
  }
  const arr = type === "spam" ? examplesData.spam_examples : examplesData.ham_examples;
  emailInput.value = arr[Math.floor(Math.random() * arr.length)];
  emailInput.dispatchEvent(new Event("input"));
}

function clearInput() {
  emailInput.value = "";
  emailInput.dispatchEvent(new Event("input"));
  document.getElementById("resultContent").classList.add("hidden");
  document.getElementById("resultEmpty").classList.remove("hidden");
}

// ── Analyze Email ─────────────────────────────────────
async function analyzeEmail() {
  const text = emailInput.value.trim();
  if (!text) { showToast("Please enter some email text first.", "error"); return; }
  if (text.length < 5) { showToast("Email text is too short to analyze.", "error"); return; }

  const btn = document.getElementById("analyzeBtn");
  const btnText   = btn.querySelector(".btn-text");
  const btnLoader = btn.querySelector(".btn-loader");

  // Loading state
  btn.disabled = true;
  btnText.classList.add("hidden");
  btnLoader.classList.remove("hidden");

  try {
    const res = await fetch(`${API}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });

    if (!res.ok) throw new Error(`Server error: ${res.status}`);
    const data = await res.json();
    displayResult(data, text);

    // Save to history
    addToHistory(text, data);

  } catch (err) {
    console.error(err);
    showToast("⚠️ Cannot connect to backend. Make sure the Flask server is running on port 5000.", "error");
  } finally {
    btn.disabled = false;
    btnText.classList.remove("hidden");
    btnLoader.classList.add("hidden");
  }
}

// ── Display Result ────────────────────────────────────
function displayResult(data, text) {
  const isEmpty   = document.getElementById("resultEmpty");
  const content   = document.getElementById("resultContent");
  const banner    = document.getElementById("verdictBanner");
  const icon      = document.getElementById("verdictIcon");
  const label     = document.getElementById("verdictLabel");
  const sub       = document.getElementById("verdictSub");
  const conf      = document.getElementById("verdictConfidence");
  const spamBar   = document.getElementById("spamBar");
  const hamBar    = document.getElementById("hamBar");
  const spamVal   = document.getElementById("spamProbValue");
  const hamVal    = document.getElementById("hamProbValue");
  const grid      = document.getElementById("indicatorGrid");
  const keywords  = document.getElementById("keywordsSection");

  isEmpty.classList.add("hidden");
  content.classList.remove("hidden");

  // Verdict
  const isSpam = data.is_spam;
  banner.className = `verdict-banner ${isSpam ? "spam" : "ham"}`;
  icon.textContent  = isSpam ? "🚨" : "✅";
  label.textContent = isSpam ? "SPAM DETECTED" : "LEGITIMATE EMAIL";
  sub.textContent   = isSpam
    ? "This email shows characteristics of spam or phishing."
    : "This email appears to be safe and legitimate.";
  conf.textContent  = `${data.confidence}%`;

  // Animate bars
  setTimeout(() => {
    spamBar.style.width = `${data.spam_prob}%`;
    hamBar.style.width  = `${data.ham_prob}%`;
  }, 50);
  spamVal.textContent = `${data.spam_prob}%`;
  hamVal.textContent  = `${data.ham_prob}%`;

  // Indicators
  const ind = data.indicators;
  const indicators = [
    {
      label: "Suspicious Links",
      active: ind.has_suspicious_links,
      icon: "🔗"
    },
    {
      label: "Monetary References",
      active: ind.has_monetary_numbers,
      icon: "💰"
    },
    {
      label: "ALL CAPS Words",
      active: ind.caps_word_count > 2,
      icon: "📢"
    },
    {
      label: "Spam Keywords",
      active: ind.spam_keywords.length > 0,
      icon: "⚠️"
    }
  ];

  grid.innerHTML = indicators.map(i => `
    <div class="indicator-item ${i.active ? "active" : ""}">
      <div class="ind-dot ${i.active ? "bad" : "good"}"></div>
      <span>${i.icon} ${i.label}</span>
    </div>
  `).join("");

  if (ind.spam_keywords.length > 0) {
    keywords.innerHTML = `
      <div class="section-title" style="margin-top:8px">Detected Keywords</div>
      ${ind.spam_keywords.map(k => `<span class="keyword-chip">${k}</span>`).join("")}
    `;
  } else {
    keywords.innerHTML = "";
  }
}

// ── History ───────────────────────────────────────────
function addToHistory(text, data) {
  const item = {
    text: text.substring(0, 80),
    isSpam: data.is_spam,
    confidence: data.confidence,
    time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
  };
  analysisHistory.unshift(item);
  if (analysisHistory.length > 10) analysisHistory.pop();
  localStorage.setItem("spamHistory", JSON.stringify(analysisHistory));
  renderHistory();
}

function renderHistory() {
  const section = document.getElementById("historySection");
  const list    = document.getElementById("historyList");
  if (analysisHistory.length === 0) { section.style.display = "none"; return; }

  section.style.display = "block";
  list.innerHTML = analysisHistory.map((item, i) => `
    <div class="history-item" onclick="loadHistoryItem(${i})">
      <span class="history-badge ${item.isSpam ? "spam" : "ham"}">${item.isSpam ? "SPAM" : "HAM"}</span>
      <span class="history-text">${escapeHtml(item.text)}...</span>
      <span class="history-time">${item.time} · ${item.confidence}%</span>
    </div>
  `).join("");
}

function loadHistoryItem(idx) {
  const item = analysisHistory[idx];
  emailInput.value = item.text;
  emailInput.dispatchEvent(new Event("input"));
  showToast("Loaded from history. Click Analyze to re-check.", "info");
}

function clearHistory() {
  analysisHistory = [];
  localStorage.removeItem("spamHistory");
  renderHistory();
  showToast("History cleared.", "info");
}

// ── Metrics ───────────────────────────────────────────
async function loadMetrics() {
  const grid = document.getElementById("metricsGrid");
  try {
    const res = await fetch(`${API}/metrics`);
    const m = await res.json();

    const cards = [
      { label: "Accuracy",  value: m.accuracy,  desc: "Overall correct predictions", color: "var(--purple)", suffix: "%" },
      { label: "Precision", value: m.precision, desc: "Of spam flagged, % truly spam", color: "var(--blue)",   suffix: "%" },
      { label: "Recall",    value: m.recall,    desc: "Of all spam, % detected",      color: "var(--pink)",   suffix: "%" },
      { label: "F1 Score",  value: m.f1_score,  desc: "Harmonic mean of P & R",       color: "var(--green)",  suffix: "%" },
    ];

    grid.innerHTML = cards.map(c => `
      <div class="metric-card">
        <div class="metric-value" style="color:${c.color}">${c.value}${c.suffix}</div>
        <div class="metric-name">${c.label}</div>
        <div class="metric-desc">${c.desc}</div>
      </div>
    `).join("");
  } catch {
    grid.innerHTML = `
      <div class="metric-card" style="grid-column:1/-1;text-align:center;color:var(--text3);padding:32px">
        ⚠️ Could not load metrics. Make sure the Flask backend is running on port 5000.
      </div>
    `;
  }
}

// ── Retrain ───────────────────────────────────────────
async function retrainModel() {
  const btn    = document.getElementById("retrainBtn");
  const status = document.getElementById("retrainStatus");
  btn.disabled = true;
  btn.innerHTML = `<div class="spinner-sm"></div> Retraining...`;
  status.textContent = "";

  try {
    const res = await fetch(`${API}/retrain`, { method: "POST" });
    const data = await res.json();
    status.textContent = `✅ Retrained! Accuracy: ${data.metrics.accuracy}%`;
    status.style.color = "var(--green)";
    showToast("Model retrained successfully!", "success");
    loadMetrics();
  } catch {
    status.textContent = "❌ Retraining failed. Is the server running?";
    status.style.color = "var(--red)";
    showToast("Failed to retrain. Check server.", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 102.13-9.36L1 10"/></svg> Retrain Model`;
  }
}

// ── Toast ─────────────────────────────────────────────
function showToast(msg, type = "info") {
  const toast = document.getElementById("toast");
  toast.textContent = msg;
  toast.className = `toast ${type} show`;
  clearTimeout(toast._t);
  toast._t = setTimeout(() => toast.classList.remove("show"), 3500);
}

// ── Utils ─────────────────────────────────────────────
function escapeHtml(str) {
  return str.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}

// ── Enter key to analyze ──────────────────────────────
emailInput.addEventListener("keydown", e => {
  if (e.ctrlKey && e.key === "Enter") analyzeEmail();
});

// ── Init ──────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  renderHistory();
  // Check server health quietly
  fetch(`${API}/health`).catch(() => {
    setTimeout(() => showToast("⚠️ Backend not detected. Run start_backend.bat first.", "error"), 800);
  });
});
