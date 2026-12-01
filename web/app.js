const tabButtons = document.querySelectorAll(".tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");

let lastAdvisory = "";

tabButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    tabButtons.forEach((b) => b.classList.remove("active"));
    tabPanels.forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    if (btn.dataset.tab === "memory") {
      loadState();
    }
  });
});

document.querySelectorAll(".quick-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.getElementById("symptomInput").value = chip.dataset.symptom;
  });
});

async function loadState() {
  try {
    const res = await fetch("/api/state");
    const data = await res.json();
    document.getElementById("llmModeText").textContent = data.llm_mode;
    document.getElementById("plotHistoryBox").textContent = JSON.stringify(data.memory.plots, null, 2);

    const historyList = document.getElementById("feedbackHistoryList");
    const records = data.memory.feedback_history || [];
    if (records.length === 0) {
      historyList.innerHTML = `<li class="step-item muted">No farmer feedback recorded yet.</li>`;
    } else {
      historyList.innerHTML = records
        .slice()
        .reverse()
        .map(
          (r) => `
          <li class="step-item">
            <div>
              <strong>${r.plot_id}</strong> • ${r.outcome_notes}
              <div class="muted" style="font-size:0.75rem">${r.timestamp}</div>
            </div>
            <span class="step-badge">${r.farmer_confirmed ? "FOLLOWED" : "SKIPPED"}</span>
          </li>`
        )
        .join("");
    }
  } catch (err) {
    document.getElementById("llmModeText").textContent = "Server Offline";
  }
}

document.getElementById("agentForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = document.getElementById("runAgentBtn");
  const statusChip = document.getElementById("pipelineStatus");
  btn.disabled = true;
  statusChip.textContent = "Running...";

  try {
    const res = await fetch("/api/run-cycle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        plot_id: document.getElementById("plotId").value,
        farmer_name: document.getElementById("farmerName").value,
        symptom: document.getElementById("symptomInput").value,
      }),
    });
    const data = await res.json();

    document.getElementById("metricCrop").textContent = `${data.farm_state.crop} • ${data.farm_state.crop_stage}`;
    document.getElementById("metricMoisture").textContent = `${data.farm_state.soil_moisture_pct}%`;
    document.getElementById("metricRain").textContent = `${data.weather.rain_probability_pct}% (${data.weather.expected_rainfall_mm} mm)`;
    document.getElementById("metricValve").textContent = data.reasoning.should_irrigate ? "OPEN (25m)" : "SKIPPED (RAIN)";

    document.getElementById("reasoningBox").innerHTML = `
      <strong>Irrigation Decision:</strong> ${data.reasoning.irrigation_reason}<br/>
      <strong>KB Diagnosis:</strong> ${data.reasoning.kb_advice.likely_cause}<br/>
      <strong>Preference:</strong> ${data.reasoning.farmer_preference}
    `;

    document.getElementById("stepsList").innerHTML = data.steps
      .map(
        (s) => `
        <li class="step-item">
          <span><strong>Step ${s.step_number}:</strong> ${s.description}</span>
          <span class="step-badge">${s.status.toUpperCase()}</span>
        </li>`
      )
      .join("");

    lastAdvisory = data.advisory;
    document.getElementById("advisoryBox").textContent = data.advisory;
    statusChip.textContent = "Cycle Complete";
  } finally {
    btn.disabled = false;
  }
});

document.getElementById("feedbackForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const statusEl = document.getElementById("feedbackStatus");
  const res = await fetch("/api/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      plot_id: document.getElementById("plotId").value,
      recommendation: lastAdvisory || "Latest AgriSense advisory",
      confirmed: document.getElementById("feedbackConfirmed").checked,
      notes: document.getElementById("feedbackNotes").value || "Confirmed via Web UI",
    }),
  });
  const data = await res.json();
  statusEl.textContent = `Saved to long-term memory at ${data.saved.timestamp}`;
  document.getElementById("feedbackNotes").value = "";
});

document.getElementById("runPromptsBtn").addEventListener("click", async () => {
  const btn = document.getElementById("runPromptsBtn");
  btn.disabled = true;
  btn.textContent = "Running...";
  try {
    const res = await fetch("/api/prompts");
    const data = await res.json();
    document.getElementById("promptZero").textContent = data.prompts.zero_shot;
    document.getElementById("promptRole").textContent = data.prompts.role_based;
    document.getElementById("promptStructured").textContent = data.prompts.structured;

    document.getElementById("outputZero").textContent = data.outputs.zero_shot;
    document.getElementById("outputRole").textContent = data.outputs.role_based;
    document.getElementById("outputStructured").textContent = data.outputs.structured;
  } finally {
    btn.disabled = false;
    btn.textContent = "Run 3-Prompt Comparison";
  }
});

loadState();
