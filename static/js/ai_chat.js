/**
 * static/js/ai_chat.js - Accessible, XSS-safe Floating SMSI Free Rule-Based Smart Waste Assistant Controller.
 *
 * Dynamically imported by static/js/main.js when visitors interact with the chat launcher.
 * - Uses strict DOM textContent / createTextNode rendering (no raw HTML string injection).
 * - Bootstraps guest or member CSRF tokens on-demand via GET /api/chat/session.
 * - Never calls paid LLM APIs and never stores or receives any API keys or secrets.
 */

export function initAiChatWidget(rootEl) {
  if (!rootEl) {
    return null;
  }
  if (rootEl._smsiAiChatController) {
    return rootEl._smsiAiChatController;
  }

  const launcherBtn = document.getElementById("ai-chat-launcher");
  const panelEl = document.getElementById("ai-chat-panel");
  const closeBtn = document.getElementById("ai-chat-close-btn");
  const clearBtn = document.getElementById("ai-chat-clear-btn");
  const messagesEl = document.getElementById("ai-chat-messages");
  const quickPromptsEl = document.getElementById("ai-chat-quick-prompts");
  const loadingEl = document.getElementById("ai-chat-loading");
  const errorEl = document.getElementById("ai-chat-error");
  const formEl = document.getElementById("ai-chat-form");
  const inputEl = document.getElementById("ai-chat-input");
  const charCountEl = document.getElementById("ai-chat-char-count");
  const sendBtn = document.getElementById("ai-chat-send-btn");

  if (!launcherBtn || !panelEl || !messagesEl || !formEl || !inputEl || !sendBtn) {
    return null;
  }

  const apiUrl = rootEl.dataset.chatApiUrl || "/api/chat";
  const sessionUrl = rootEl.dataset.chatSessionUrl || "/api/chat/session";
  const statusUrl = rootEl.dataset.chatStatusUrl || "/api/chat/status";
  let maxLength = Math.max(100, Number.parseInt(rootEl.dataset.maxLength || "1000", 10) || 1000);
  let csrfToken = (rootEl.dataset.csrf || "").trim();
  let lastLimitSyncMs = 0;

  let strings = {};
  try {
    strings = JSON.parse(rootEl.dataset.strings || "{}");
  } catch (_err) {
    strings = {};
  }

  const youLabel = strings.you_label || "You";
  const assistantLabel = strings.assistant_label || "SMSI Assistant";
  const SAFE_LINK_RE = /^\/(?:education(?:\/[a-z0-9-]+)?|waste-to-business(?:\/[a-z0-9-]+)?|community|resources|countries(?:\/[a-z0-9-]+)?)$/i;
  const charLimitLabel = strings.char_limit_label || "characters";
  const welcomeMessage =
    strings.welcome_message ||
    "Hello! Ask me about waste sorting, recycling, composting, or safe e-waste and hazardous disposal.";
  const emptyErrorMsg = strings.error_empty || "Please enter a question before sending.";
  const networkErrorMsg =
    strings.error_network || "Could not reach SMSI AI right now. Please try again.";
  const genericErrorMsg =
    strings.error_generic || "Unable to generate a response right now. Please try again.";

  let history = [];
  let isSending = false;
  let sessionBootstrapPromise = null;

  function updateCharCounter() {
    if (!charCountEl) {
      return;
    }
    charCountEl.textContent = `${inputEl.value.length} / ${maxLength} ${charLimitLabel}`;
  }

  function showError(message) {
    if (!errorEl) {
      return;
    }
    errorEl.textContent = message;
    errorEl.hidden = false;
  }

  function clearError() {
    if (!errorEl) {
      return;
    }
    errorEl.textContent = "";
    errorEl.hidden = true;
  }

  function setSendingState(active) {
    isSending = active;
    sendBtn.disabled = active;
    inputEl.disabled = active;
    if (loadingEl) {
      loadingEl.hidden = !active;
    }
  }

  function appendMessage(role, text, links) {
    const wrapper = document.createElement("div");
    wrapper.className = `ai-chat-msg ${role === "user" ? "ai-chat-msg-user" : "ai-chat-msg-assistant"}`;

    const author = document.createElement("span");
    author.className = "ai-chat-msg-author";
    author.textContent = role === "user" ? youLabel : assistantLabel;

    const bubble = document.createElement("div");
    bubble.className = "ai-chat-msg-bubble";
    bubble.textContent = text;

    wrapper.append(author, bubble);

    if (role !== "user" && Array.isArray(links) && links.length > 0) {
      const navList = document.createElement("div");
      navList.className = "ai-chat-links";
      links.forEach((item) => {
        if (!item || typeof item.url !== "string" || typeof item.label !== "string") {
          return;
        }
        const safeUrl = item.url.trim();
        if (!SAFE_LINK_RE.test(safeUrl)) {
          return;
        }
        const anchor = document.createElement("a");
        anchor.className = "ai-chat-link-chip";
        anchor.href = safeUrl;
        anchor.textContent = item.label.trim();
        navList.appendChild(anchor);
      });
      if (navList.childElementCount > 0) {
        wrapper.appendChild(navList);
      }
    }

    messagesEl.appendChild(wrapper);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function applyRuntimeLimits(data) {
    if (!data || typeof data !== "object") {
      return;
    }
    if (Number.isInteger(data.max_message_length) && data.max_message_length >= 100) {
      maxLength = data.max_message_length;
      inputEl.maxLength = maxLength;
      rootEl.dataset.maxLength = String(maxLength);
      updateCharCounter();
    }
  }

  async function syncChatLimits() {
    try {
      const resp = await fetch(statusUrl, {
        method: "GET",
        credentials: "same-origin",
        headers: { Accept: "application/json" },
      });
      if (!resp.ok) {
        return;
      }
      const data = await resp.json();
      applyRuntimeLimits(data);
      lastLimitSyncMs = Date.now();
    } catch (_err) {
      // Preserve last known limit if offline; backend strictly enforces active limits.
    }
  }

  async function ensureChatSession(forceRefresh = false) {
    if (csrfToken && !forceRefresh) {
      return csrfToken;
    }
    if (sessionBootstrapPromise && !forceRefresh) {
      return sessionBootstrapPromise;
    }

    sessionBootstrapPromise = fetch(sessionUrl, {
      method: "GET",
      credentials: "same-origin",
      headers: { Accept: "application/json" },
    })
      .then(async (resp) => {
        if (!resp.ok) {
          throw new Error("Session initialization failed.");
        }
        const data = await resp.json();
        if (data && typeof data.csrf_token === "string" && data.csrf_token) {
          csrfToken = data.csrf_token;
          rootEl.dataset.csrf = csrfToken;
        }
        applyRuntimeLimits(data);
        lastLimitSyncMs = Date.now();
        return csrfToken;
      })
      .finally(() => {
        sessionBootstrapPromise = null;
      });

    return sessionBootstrapPromise;
  }

  function openPanel() {
    panelEl.hidden = false;
    launcherBtn.setAttribute("aria-expanded", "true");
    if (!csrfToken) {
      ensureChatSession(false).catch(() => {});
    } else {
      syncChatLimits().catch(() => {});
    }
    inputEl.focus();
  }

  function closePanel(options) {
    if (panelEl.hidden) {
      return;
    }
    panelEl.hidden = true;
    launcherBtn.setAttribute("aria-expanded", "false");
    const shouldRestoreFocus = !(options && options.restoreFocus === false);
    if (shouldRestoreFocus && typeof launcherBtn.focus === "function") {
      launcherBtn.focus();
    }
  }

  function togglePanel() {
    if (panelEl.hidden) {
      openPanel();
    } else {
      closePanel({ restoreFocus: true });
    }
  }

  function clearConversation() {
    history = [];
    messagesEl.replaceChildren();
    appendMessage("model", welcomeMessage);
    clearError();
    if (quickPromptsEl) {
      quickPromptsEl.hidden = false;
    }
    inputEl.focus();
  }

  async function postChatRequest(userMessage, historySnapshot, activeCsrf) {
    const lang = (document.documentElement.lang || "en").trim();
    const sep = apiUrl.includes("?") ? "&" : "?";
    return fetch(`${apiUrl}${sep}lang=${encodeURIComponent(lang)}`, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "X-CSRF-Token": activeCsrf,
      },
      body: JSON.stringify({
        message: userMessage,
        history: historySnapshot,
      }),
    });
  }

  async function sendMessage(rawText) {
    if (isSending) {
      return;
    }
    clearError();
    const trimmed = String(rawText || "").trim();
    if (!trimmed) {
      showError(emptyErrorMsg);
      inputEl.focus();
      return;
    }
    if (Date.now() - lastLimitSyncMs > 5000) {
      await syncChatLimits();
    }
    if (trimmed.length > maxLength) {
      showError(`Message cannot exceed ${maxLength} characters.`);
      return;
    }

    const priorHistory = history.slice(-8);
    appendMessage("user", trimmed);
    inputEl.value = "";
    updateCharCounter();
    if (quickPromptsEl) {
      quickPromptsEl.hidden = true;
    }
    setSendingState(true);

    try {
      let token = await ensureChatSession(false);
      let response = await postChatRequest(trimmed, priorHistory, token);
      let data = null;
      try {
        data = await response.json();
      } catch (_jsonErr) {
        data = null;
      }

      if (response.status === 403 && (!data || !data.error_code || data.error_code === "csrf_invalid")) {
        token = await ensureChatSession(true);
        response = await postChatRequest(trimmed, priorHistory, token);
        try {
          data = await response.json();
        } catch (_jsonErr) {
          data = null;
        }
      }

      if (data) {
        applyRuntimeLimits(data);
        lastLimitSyncMs = Date.now();
      }

      if (!response.ok || !data || typeof data.reply !== "string") {
        const msg = (data && typeof data.error === "string" && data.error) || genericErrorMsg;
        showError(msg);
        return;
      }

      appendMessage("model", data.reply, data.links);
      history.push({ role: "user", text: trimmed });
      history.push({ role: "model", text: data.reply });
      if (history.length > 16) {
        history = history.slice(-16);
      }
    } catch (_err) {
      showError(networkErrorMsg);
    } finally {
      setSendingState(false);
      if (!panelEl.hidden) {
        inputEl.focus();
      }
    }
  }

  if (closeBtn) {
    closeBtn.addEventListener("click", () => closePanel({ restoreFocus: true }));
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", clearConversation);
  }

  inputEl.addEventListener("input", updateCharCounter);
  inputEl.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage(inputEl.value);
    }
  });

  formEl.addEventListener("submit", (event) => {
    event.preventDefault();
    sendMessage(inputEl.value);
  });

  if (quickPromptsEl) {
    quickPromptsEl.querySelectorAll("[data-chat-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const promptText = btn.getAttribute("data-chat-prompt") || "";
        if (promptText) {
          sendMessage(promptText);
        }
      });
    });
  }

  document.addEventListener("smsi:survey-opening", () => closePanel({ restoreFocus: false }));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panelEl.hidden) {
      event.preventDefault();
      closePanel({ restoreFocus: true });
    }
  });

  updateCharCounter();

  const controller = {
    openPanel,
    closePanel,
    togglePanel,
    clearConversation,
    sendMessage,
  };
  rootEl._smsiAiChatController = controller;
  return controller;
}
