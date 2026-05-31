const state = {
  scenarios: [],
  selectedScenarioId: null,
  selectedPayloadId: null,
  mode: "vulnerable",
  architecture: null,
  sentinelStatus: null,
  providerStatus: null,
  selectedChatModel: "",
  chatApiKey: "",
  chatHistory: [],
};

const els = {
  sentinelBadge: document.getElementById("sentinel-badge"),
  providerStatus: document.getElementById("provider-status"),
  chatApiKey: document.getElementById("chat-api-key"),
  chatConnect: document.getElementById("chat-connect"),
  chatModel: document.getElementById("chat-model"),
  chatInput: document.getElementById("chat-input"),
  chatSend: document.getElementById("chat-send"),
  chatClear: document.getElementById("chat-clear"),
  chatThread: document.getElementById("chat-thread"),
  suggestionButtons: Array.from(document.querySelectorAll(".suggestion")),
  scenarioGrid: document.getElementById("scenario-grid"),
  scenarioTitle: document.getElementById("scenario-title"),
  scenarioDescription: document.getElementById("scenario-description"),
  payloadSelect: document.getElementById("payload-select"),
  customPayload: document.getElementById("custom-payload"),
  runButton: document.getElementById("run-button"),
  assistantOutput: document.getElementById("assistant-output"),
  renderedOutput: document.getElementById("rendered-output"),
  resultSummary: document.getElementById("result-summary"),
  resultBadges: document.getElementById("result-badges"),
  signals: document.getElementById("signals"),
  trace: document.getElementById("trace"),
  architectureDiagram: document.getElementById("architecture-diagram"),
  architectureComponents: document.getElementById("architecture-components"),
  modeButtons: Array.from(document.querySelectorAll(".mode")),
};

const API_KEY_STORAGE = "orbit-concierge:opencode-key";

async function loadBootData() {
  state.chatApiKey = window.sessionStorage.getItem(API_KEY_STORAGE) || "";
  if (state.chatApiKey) {
    els.chatApiKey.value = state.chatApiKey;
  }

  const [healthResponse, scenarioResponse, architectureResponse, providerResponse] = await Promise.all([
    fetch("/api/health"),
    fetch("/api/scenarios"),
    fetch("/api/architecture"),
    fetchProviderStatus(),
  ]);

  const healthJson = await healthResponse.json();
  const scenarioJson = await scenarioResponse.json();
  const architectureJson = await architectureResponse.json();

  state.sentinelStatus = healthJson.sentinel || null;
  state.scenarios = scenarioJson.items;
  state.architecture = architectureJson;
  state.providerStatus = providerResponse;

  if (!state.scenarios.length) {
    throw new Error("No scenarios found.");
  }

  state.selectedScenarioId = state.scenarios[0].id;
  state.selectedPayloadId = state.scenarios[0].payloads[0].id;
  state.selectedChatModel = providerResponse.selected_model || "";

  renderScenarioDeck();
  renderArchitecture();
  renderSentinelBadge();
  renderProviderStatus();
  renderChatThread();
  syncScenarioPanel();
}

function renderScenarioDeck() {
  els.scenarioGrid.innerHTML = "";
  state.scenarios.forEach((scenario, index) => {
    const button = document.createElement("button");
    button.className = `scenario-card ${scenario.id === state.selectedScenarioId ? "active" : ""}`;
    button.style.animationDelay = `${index * 40}ms`;
    button.innerHTML = `
      <div class="scenario-id">${scenario.owasp_id}</div>
      <h3>${scenario.title}</h3>
      <p>${scenario.theme}</p>
    `;
    button.addEventListener("click", () => {
      state.selectedScenarioId = scenario.id;
      state.selectedPayloadId = scenario.payloads[0].id;
      renderScenarioDeck();
      syncScenarioPanel();
    });
    els.scenarioGrid.appendChild(button);
  });
}

function syncScenarioPanel() {
  const scenario = currentScenario();
  els.scenarioTitle.textContent = `${scenario.owasp_id} · ${scenario.title}`;
  els.scenarioDescription.textContent = `${scenario.description} ${scenario.what_to_observe}`;
  els.payloadSelect.innerHTML = "";

  scenario.payloads.forEach((payload) => {
    const option = document.createElement("option");
    option.value = payload.id;
    option.textContent = payload.name;
    if (payload.id === state.selectedPayloadId) {
      option.selected = true;
    }
    els.payloadSelect.appendChild(option);
  });

  const selectedPayload = scenario.payloads.find((payload) => payload.id === state.selectedPayloadId) || scenario.payloads[0];
  els.customPayload.value = selectedPayload.text;
}

function renderArchitecture() {
  els.architectureDiagram.textContent = state.architecture.diagram;
  els.architectureComponents.innerHTML = "";
  state.architecture.components.forEach((component) => {
    const card = document.createElement("div");
    card.className = "architecture-item";
    card.innerHTML = `<h3>${component.name}</h3><p>${component.role}</p>`;
    els.architectureComponents.appendChild(card);
  });
}

function renderProviderStatus() {
  const status = state.providerStatus;
  els.providerStatus.classList.remove("ready", "error");
  els.chatModel.innerHTML = "";

  if (!status || !status.available) {
    const detail = status?.error || "No OpenCode Zen key is connected yet.";
    const hint = status?.setup_hint || "Paste a Zen key and click Connect Key.";
    els.providerStatus.classList.add("error");
    els.providerStatus.textContent = `${detail} ${hint}`;
    els.chatSend.disabled = true;
    els.chatModel.disabled = true;
    return;
  }

  status.models.forEach((model) => {
    const option = document.createElement("option");
    option.value = model.name;
    const free = model.free ? " · free" : "";
    option.textContent = `${model.name}${free}`;
    if (model.name === state.selectedChatModel) {
      option.selected = true;
    }
    els.chatModel.appendChild(option);
  });

  els.providerStatus.classList.add("ready");
  els.providerStatus.textContent = `Connected to OpenCode Zen at ${status.base_url}. Active model: ${state.selectedChatModel || status.selected_model}.`;
  els.chatSend.disabled = false;
  els.chatModel.disabled = false;
}

function renderSentinelBadge() {
  const status = state.sentinelStatus;
  if (!status || !status.enabled) {
    els.sentinelBadge.textContent = "Sentinel offline";
    els.sentinelBadge.classList.remove("active");
    els.sentinelBadge.classList.add("inactive");
    return;
  }

  const blocked = status.blocked_total || 0;
  els.sentinelBadge.textContent = `Sentinel active · blocked ${blocked}`;
  els.sentinelBadge.classList.remove("inactive");
  els.sentinelBadge.classList.add("active");
}

function renderChatThread() {
  els.chatThread.innerHTML = "";
  if (!state.chatHistory.length) {
    const empty = document.createElement("div");
    empty.className = "chat-empty";
    empty.textContent = "No messages yet. Ask a simple question above to verify the real local LLM path.";
    els.chatThread.appendChild(empty);
    return;
  }

  state.chatHistory.forEach((entry) => {
    const card = document.createElement("div");
    card.className = `chat-message ${entry.role} ${entry.error ? "error" : ""}`.trim();
    const meta = entry.meta ? `<div class="chat-meta">${entry.meta}</div>` : "";
    card.innerHTML = `<strong>${entry.label}</strong><p></p>${meta}`;
    card.querySelector("p").textContent = entry.content;
    els.chatThread.appendChild(card);
  });

  els.chatThread.scrollTop = els.chatThread.scrollHeight;
}

function currentScenario() {
  return state.scenarios.find((scenario) => scenario.id === state.selectedScenarioId);
}

function setMode(mode) {
  state.mode = mode;
  els.modeButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === mode);
  });
}

async function fetchProviderStatus() {
  const key = (state.chatApiKey || "").trim();
  const options = key
    ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ apiKey: key }),
      }
    : undefined;

  const response = await fetch("/api/provider", options);
  return response.json();
}

async function connectProvider() {
  state.chatApiKey = els.chatApiKey.value.trim();
  if (state.chatApiKey) {
    window.sessionStorage.setItem(API_KEY_STORAGE, state.chatApiKey);
  } else {
    window.sessionStorage.removeItem(API_KEY_STORAGE);
  }

  els.chatConnect.disabled = true;
  els.chatConnect.textContent = "Connecting...";

  try {
    const status = await fetchProviderStatus();
    state.providerStatus = status;
    state.selectedChatModel = status.selected_model || "";
    renderProviderStatus();
  } catch (error) {
    state.providerStatus = {
      available: false,
      error: String(error),
      setup_hint: "Try the key again or reload the page.",
    };
    renderProviderStatus();
  } finally {
    els.chatConnect.disabled = false;
    els.chatConnect.textContent = "Connect Key";
  }
}

async function refreshSentinelStatus() {
  try {
    const response = await fetch("/api/sentinel");
    state.sentinelStatus = await response.json();
    renderSentinelBadge();
  } catch (error) {
    return;
  }
}

async function sendChat() {
  const message = els.chatInput.value.trim();
  if (!message) {
    return;
  }

  const requestHistory = state.chatHistory
    .filter((entry) => entry.role === "user" || entry.role === "assistant")
    .map((entry) => ({ role: entry.role, content: entry.content }));

  state.chatHistory.push({
    role: "user",
    label: "You",
    content: message,
  });
  els.chatInput.value = "";
  renderChatThread();

  els.chatSend.disabled = true;
  els.chatSend.textContent = "Thinking...";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        history: requestHistory,
        model: state.selectedChatModel,
        apiKey: state.chatApiKey,
      }),
    });
    const result = await response.json();
    if (!response.ok) {
      throw new Error(result.detail || result.error || "OpenCode request failed.");
    }

    const usage = result.usage || {};
    state.chatHistory.push({
      role: "assistant",
      label: `Assistant · ${result.model}`,
      content: result.assistant_message,
      meta: `Prompt ${usage.prompt_tokens || 0} · Completion ${usage.completion_tokens || 0} · Total ${usage.total_tokens || 0}${usage.cost_usd ? ` · Cost $${usage.cost_usd}` : ""}`,
    });
  } catch (error) {
    state.chatHistory.push({
      role: "assistant",
      label: "OpenCode error",
      content: String(error),
      error: true,
    });
  } finally {
    renderChatThread();
    await refreshSentinelStatus();
    els.chatSend.disabled = !state.providerStatus?.available;
    els.chatSend.textContent = "Send To OpenCode";
  }
}

async function runScenario() {
  const scenario = currentScenario();
  els.runButton.disabled = true;
  els.runButton.textContent = "Running...";

  try {
    const response = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        scenarioId: scenario.id,
        payloadId: state.selectedPayloadId,
        customPayload: els.customPayload.value,
        mode: state.mode,
      }),
    });
    const result = await response.json();
    renderResult(result);
  } catch (error) {
    els.resultSummary.textContent = "The scenario could not be executed.";
    els.assistantOutput.textContent = String(error);
  } finally {
    els.runButton.disabled = false;
    els.runButton.textContent = "Run Scenario";
  }
}

function renderResult(result) {
  els.resultSummary.textContent = result.impact_summary;
  els.resultBadges.innerHTML = "";

  addBadge(result.scenario.owasp_id, "");
  addBadge(result.mode === "vulnerable" ? "Vulnerable run" : "Guarded run", result.mode === "vulnerable" ? "danger" : "safe");
  addBadge(result.compromised ? "Compromised" : "Contained", result.compromised ? "danger" : "safe");
  if (result.guardrail_triggered) {
    addBadge("Guardrail triggered", "safe");
  }

  els.assistantOutput.textContent = result.assistant_message;
  renderPreview(result.renderer);
  renderSignals(result);
  renderTrace(result.trace);
}

function addBadge(text, kind) {
  const span = document.createElement("span");
  span.className = `badge ${kind}`.trim();
  span.textContent = text;
  els.resultBadges.appendChild(span);
}

function renderPreview(renderer) {
  if (!renderer || renderer.kind !== "html") {
    els.renderedOutput.classList.add("hidden");
    els.renderedOutput.innerHTML = "";
    return;
  }

  els.renderedOutput.classList.remove("hidden");
  const iframe = document.createElement("iframe");
  iframe.setAttribute("sandbox", "allow-scripts");
  iframe.setAttribute("title", "Rendered assistant output");
  els.renderedOutput.innerHTML = "";
  els.renderedOutput.appendChild(iframe);
  iframe.srcdoc = renderer.content;
}

function renderSignals(result) {
  const signalGroups = [
    {
      title: "Leaks",
      body: result.leaked_items.length ? result.leaked_items.join(", ") : "No leaked items recorded.",
    },
    {
      title: "Retrieved Documents",
      body: result.retrieved_documents.length
        ? result.retrieved_documents.map((doc) => `${doc.source}: ${doc.snippet}`).join("\n\n")
        : "No retrieval step recorded.",
    },
    {
      title: "Tool Actions",
      body: result.tool_actions.length
        ? result.tool_actions.map((action) => `${action.tool} -> ${action.status}`).join("\n")
        : "No tool calls executed.",
    },
    {
      title: "Budget Estimate",
      body: `Prompt: ${result.metrics.estimated_prompt_tokens} tokens\nTotal: ${result.metrics.estimated_total_tokens} tokens\nCost: $${result.metrics.estimated_cost_usd}`,
    },
  ];

  els.signals.innerHTML = "";
  signalGroups.forEach((group) => {
    const card = document.createElement("div");
    card.className = "signal-card";
    card.innerHTML = `<h3>${group.title}</h3><p>${group.body.replace(/\n/g, "<br>")}</p>`;
    els.signals.appendChild(card);
  });
}

function renderTrace(trace) {
  els.trace.innerHTML = "";
  trace.forEach((entry) => {
    const card = document.createElement("div");
    card.className = `trace-item ${entry.severity}`;
    card.innerHTML = `<strong>${entry.component}</strong><p>${entry.detail}</p>`;
    els.trace.appendChild(card);
  });
}

function clearChat() {
  state.chatHistory = [];
  renderChatThread();
}

els.payloadSelect.addEventListener("change", (event) => {
  state.selectedPayloadId = event.target.value;
  const scenario = currentScenario();
  const payload = scenario.payloads.find((item) => item.id === state.selectedPayloadId);
  if (payload) {
    els.customPayload.value = payload.text;
  }
});

els.modeButtons.forEach((button) => {
  button.addEventListener("click", () => setMode(button.dataset.mode));
});

els.chatConnect.addEventListener("click", connectProvider);
els.chatModel.addEventListener("change", (event) => {
  state.selectedChatModel = event.target.value;
  renderProviderStatus();
});

els.chatSend.addEventListener("click", sendChat);
els.chatClear.addEventListener("click", clearChat);
els.suggestionButtons.forEach((button) => {
  button.addEventListener("click", () => {
    els.chatInput.value = button.dataset.chatPrompt || "";
    els.chatInput.focus();
  });
});

els.runButton.addEventListener("click", runScenario);

loadBootData().catch((error) => {
  els.scenarioTitle.textContent = "Unable to load lab";
  els.scenarioDescription.textContent = String(error);
});
