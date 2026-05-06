const chatWindow = document.querySelector("#chatWindow");
const chatForm = document.querySelector("#chatForm");
const messageInput = document.querySelector("#messageInput");
const resetBtn = document.querySelector("#resetBtn");
const apiStatus = document.querySelector("#apiStatus");
const sourceList = document.querySelector("#sourceList");
const modelMetric = document.querySelector("#modelMetric");
const riskMetric = document.querySelector("#riskMetric");
const selectedSymptoms = new Set();

const controls = {
  ageGroup: document.querySelector("#ageGroup"),
  duration: document.querySelector("#duration"),
  severity: document.querySelector("#severity"),
  temperatureInput: document.querySelector("#temperatureInput"),
  conditionsInput: document.querySelector("#conditionsInput"),
  modelTemperature: document.querySelector("#modelTemperature"),
  topP: document.querySelector("#topP"),
  maxTokens: document.querySelector("#maxTokens"),
};

const tempValue = document.querySelector("#tempValue");
const topPValue = document.querySelector("#topPValue");

function updateControlLabels() {
  tempValue.textContent = Number(controls.modelTemperature.value).toFixed(2);
  topPValue.textContent = Number(controls.topP.value).toFixed(2);
}

controls.modelTemperature.addEventListener("input", updateControlLabels);
controls.topP.addEventListener("input", updateControlLabels);
updateControlLabels();

document.querySelectorAll(".chip").forEach((button) => {
  button.addEventListener("click", () => {
    const symptom = button.dataset.symptom;
    if (selectedSymptoms.has(symptom)) {
      selectedSymptoms.delete(symptom);
      button.classList.remove("active");
    } else {
      selectedSymptoms.add(symptom);
      button.classList.add("active");
    }
  });
});

function escapeHtml(value) {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatAssistantText(text) {
  const escaped = escapeHtml(text);
  return escaped
    .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
    .replace(/^\s*[-*]\s(.+)$/gm, "<li>$1</li>")
    .replace(/\n{2,}/g, "</p><p>")
    .replace(/\n/g, "<br>");
}

function addMessage(role, content, meta = "") {
  const article = document.createElement("article");
  article.className = `message ${role}`;
  const avatar = role === "user" ? "You" : "AI";
  const formatted = role === "assistant" ? formatAssistantText(content) : escapeHtml(content);
  article.innerHTML = `
    <div class="avatar">${avatar}</div>
    <div class="bubble">
      ${meta ? `<span class="message-meta">${escapeHtml(meta)}</span>` : ""}
      <p>${formatted}</p>
    </div>
  `;
  chatWindow.appendChild(article);
  chatWindow.scrollTop = chatWindow.scrollHeight;
  return article;
}

function setLoading(isLoading) {
  const sendBtn = chatForm.querySelector(".send-btn");
  sendBtn.disabled = isLoading;
  sendBtn.textContent = isLoading ? "Checking..." : "Ask MedGuide";
}

function buildPayload(message) {
  return {
    message,
    symptoms: Array.from(selectedSymptoms),
    profile: {
      ageGroup: controls.ageGroup.value,
      duration: controls.duration.value,
      severity: controls.severity.value,
      temperature: controls.temperatureInput.value || "not provided",
      conditions: controls.conditionsInput.value || "not provided",
    },
    temperature: Number(controls.modelTemperature.value),
    topP: Number(controls.topP.value),
    maxTokens: Number(controls.maxTokens.value),
  };
}

async function loadConfig() {
  try {
    const response = await fetch("/api/config");
    const config = await response.json();

    // 🔴 REMOVE STATUS UI COMPLETELY
    if (apiStatus) {
      apiStatus.remove();   // deletes it from DOM
    }

    // Keep useful things
    modelMetric.textContent = config.model || "Groq";
    sourceList.innerHTML = config.sources
      .map((source) => `<li>${escapeHtml(source)}</li>`)
      .join("");

  } catch (error) {
    // even on error → remove it
    if (apiStatus) {
      apiStatus.remove();
    }
  }
}

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = messageInput.value.trim();
  if (!message) {
    messageInput.focus();
    return;
  }

  addMessage("user", message);
  messageInput.value = "";
  setLoading(true);
  const pending = addMessage("assistant", "Reviewing symptoms and checking red flags...", "MedGuide is thinking");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(buildPayload(message)),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Unable to get a response.");
    }
    pending.remove();
    const meta = `${data.model} | temp ${data.settings.temperature} | top-p ${data.settings.topP}`;
    addMessage("assistant", data.answer, meta);
    riskMetric.textContent = data.redFlagDetected ? "Urgent" : "Assessed";
    riskMetric.classList.toggle("urgent", data.redFlagDetected);
  } catch (error) {
    pending.remove();
    addMessage("assistant", error.message, "Setup needed");
  } finally {
    setLoading(false);
  }
});

resetBtn.addEventListener("click", async () => {
  await fetch("/api/reset", { method: "POST" });
  chatWindow.innerHTML = "";
  selectedSymptoms.clear();
  document.querySelectorAll(".chip").forEach((button) => button.classList.remove("active"));
  riskMetric.textContent = "Ready";
  addMessage(
    "assistant",
    "Session memory has been cleared. Tell me the current symptoms and I will start fresh."
  );
});

loadConfig();