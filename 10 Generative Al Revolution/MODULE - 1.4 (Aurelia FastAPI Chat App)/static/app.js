(() => {
  "use strict";

  const STORAGE_KEY = "aurelia_sessions_v1";
  const ACTIVE_KEY = "aurelia_active_session_v1";
  const SETTINGS_KEY = "aurelia_settings_v1";
  const THEME_KEY = "aurelia_theme_v1";

  const DEFAULT_SETTINGS = {
    apiUrl: "http://127.0.0.1:8000/chat",
    botName: "Aurelia",
  };

  // DOM References
  const appShell = document.getElementById("appShell");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const toggleSidebarBtn = document.getElementById("toggleSidebarBtn");
  const closeSidebarBtn = document.getElementById("closeSidebarBtn");
  const newChatBtn = document.getElementById("newChatBtn");
  const topbarNewChatBtn = document.getElementById("topbarNewChatBtn");
  const clearAllBtn = document.getElementById("clearAllBtn");
  const sessionListEl = document.getElementById("sessionList");

  const sidebarBotName = document.getElementById("sidebarBotName");
  const themeToggleBtn = document.getElementById("themeToggleBtn");

  const activeChatTitle = document.getElementById("activeChatTitle");
  const statusPill = document.getElementById("statusPill");
  const statusText = document.getElementById("statusText");

  const chatViewport = document.getElementById("chatViewport");
  const welcomeScreen = document.getElementById("welcomeScreen");
  const messagesContainer = document.getElementById("messagesContainer");

  const errorBanner = document.getElementById("errorBanner");
  const errorText = document.getElementById("errorText");
  const retryBtn = document.getElementById("retryBtn");
  const dismissErrorBtn = document.getElementById("dismissErrorBtn");

  const composerForm = document.getElementById("composerForm");
  const messageInput = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");
  const stopBtn = document.getElementById("stopBtn");

  const openSettingsBtn = document.getElementById("openSettingsBtn");
  const topbarSettingsBtn = document.getElementById("topbarSettingsBtn");
  const settingsDialog = document.getElementById("settingsDialog");
  const settingsForm = document.getElementById("settingsForm");
  const closeSettingsBtn = document.getElementById("closeSettingsBtn");
  const resetSettingsBtn = document.getElementById("resetSettingsBtn");
  const apiUrlInput = document.getElementById("apiUrlInput");
  const botNameInput = document.getElementById("botNameInput");
  const settingsError = document.getElementById("settingsError");
  const toastEl = document.getElementById("toast");

  // Application State
  let settings = loadSettings();
  let sessions = loadSessions();
  let activeLocalId = loadActiveSessionId();
  let isLoading = false;
  let activeAbortController = null;
  let lastFailedPrompt = null;
  let toastTimer = null;

  init();

  function init() {
    applyTheme(loadTheme());
    applySettingsToUI();
    initResponsiveSidebar();
    ensureActiveSession();
    renderAll();
    bindEvents();
    adjustTextareaHeight();
    updateSendButtonState();
  }

  // --- Persistence Helpers ---
  function loadSettings() {
    try {
      const raw = localStorage.getItem(SETTINGS_KEY);
      if (!raw) return { ...DEFAULT_SETTINGS };
      const parsed = JSON.parse(raw);
      return {
        apiUrl: typeof parsed.apiUrl === "string" && parsed.apiUrl.trim()
          ? parsed.apiUrl.trim()
          : DEFAULT_SETTINGS.apiUrl,
        botName: typeof parsed.botName === "string" && parsed.botName.trim()
          ? parsed.botName.trim()
          : DEFAULT_SETTINGS.botName,
      };
    } catch {
      return { ...DEFAULT_SETTINGS };
    }
  }

  function saveSettings(nextSettings) {
    settings = nextSettings;
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings));
    applySettingsToUI();
  }

  function loadSessions() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return [];
      const parsed = JSON.parse(raw);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  }

  function saveSessions() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
  }

  function loadActiveSessionId() {
    return localStorage.getItem(ACTIVE_KEY);
  }

  function saveActiveSessionId(id) {
    activeLocalId = id;
    if (id) {
      localStorage.setItem(ACTIVE_KEY, id);
    } else {
      localStorage.removeItem(ACTIVE_KEY);
    }
  }

  function loadTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
    return "dark";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
  }

  function createSession() {
    const now = Date.now();
    return {
      localId: generateLocalId(),
      sessionId: null,
      title: "New Chat",
      createdAt: now,
      updatedAt: now,
      messages: [],
    };
  }

  function generateLocalId() {
    if (typeof crypto !== "undefined" && crypto.randomUUID) {
      return crypto.randomUUID();
    }
    return `chat_${Date.now()}_${Math.random().toString(16).slice(2, 8)}`;
  }

  function ensureActiveSession() {
    if (!sessions.length) {
      const fresh = createSession();
      sessions.unshift(fresh);
      saveSessions();
      saveActiveSessionId(fresh.localId);
      return;
    }

    const exists = sessions.some((s) => s.localId === activeLocalId);
    if (!exists) {
      saveActiveSessionId(sessions[0].localId);
    }
  }

  function getActiveSession() {
    return sessions.find((s) => s.localId === activeLocalId) || null;
  }

  // --- UI Synchronization ---
  function applySettingsToUI() {
    sidebarBotName.textContent = settings.botName;
    messageInput.placeholder = `Message ${settings.botName}...`;
    document.title = `${settings.botName} — AI Chat`;
  }

  function initResponsiveSidebar() {
    const isMobile = window.matchMedia("(max-width: 820px)").matches;
    setSidebarOpen(!isMobile);
  }

  function setSidebarOpen(open) {
    const isMobile = window.matchMedia("(max-width: 820px)").matches;
    appShell.setAttribute("data-sidebar", open ? "open" : "closed");
    toggleSidebarBtn.setAttribute("aria-expanded", String(open));
    sidebarBackdrop.hidden = !(open && isMobile);
  }

  function setConnectionStatus(state, label) {
    statusPill.setAttribute("data-state", state);
    statusText.textContent = label;
  }

  function renderAll() {
    renderSessionList();
    renderActiveChat();
  }

  function renderSessionList() {
    sessionListEl.innerHTML = "";
    const sorted = [...sessions].sort((a, b) => b.updatedAt - a.updatedAt);

    if (!sorted.length) {
      const empty = document.createElement("div");
      empty.className = "session-empty";
      empty.textContent = "No chats yet.";
      sessionListEl.appendChild(empty);
      return;
    }

    for (const session of sorted) {
      const item = document.createElement("div");
      item.className = `session-item${session.localId === activeLocalId ? " active" : ""}`;

      const selectBtn = document.createElement("button");
      selectBtn.type = "button";
      selectBtn.className = "session-select-btn";
      selectBtn.setAttribute("data-select-session", session.localId);

      const title = document.createElement("span");
      title.className = "session-item-title";
      title.textContent = session.title;

      const meta = document.createElement("span");
      meta.className = "session-item-meta";
      meta.textContent = formatRelativeTime(session.updatedAt);

      selectBtn.appendChild(title);
      selectBtn.appendChild(meta);

      const deleteBtn = document.createElement("button");
      deleteBtn.type = "button";
      deleteBtn.className = "session-delete-btn";
      deleteBtn.setAttribute("data-delete-session", session.localId);
      deleteBtn.setAttribute("aria-label", `Delete ${session.title}`);
      deleteBtn.title = "Delete chat";
      deleteBtn.innerHTML = `
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6" />
        </svg>
      `;

      item.appendChild(selectBtn);
      item.appendChild(deleteBtn);
      sessionListEl.appendChild(item);
    }
  }

  function renderActiveChat() {
    const session = getActiveSession();
    if (!session) return;

    activeChatTitle.textContent = session.title;

    if (!session.messages.length && !isLoading) {
      welcomeScreen.hidden = false;
      messagesContainer.hidden = true;
      messagesContainer.innerHTML = "";
      return;
    }

    welcomeScreen.hidden = true;
    messagesContainer.hidden = false;
    messagesContainer.innerHTML = "";

    for (const msg of session.messages) {
      messagesContainer.appendChild(buildMessageElement(msg));
    }

    if (isLoading) {
      messagesContainer.appendChild(buildThinkingElement());
    }

    scrollToBottom();
  }

  function buildMessageElement(msg) {
    const row = document.createElement("article");
    row.className = `message-row ${msg.role}`;

    if (msg.role === "model") {
      const avatar = document.createElement("div");
      avatar.className = "avatar";
      avatar.setAttribute("aria-hidden", "true");
      avatar.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path d="M12 2L14.6 9.4L22 12L14.6 14.6L12 22L9.4 14.6L2 12L9.4 9.4L12 2Z" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>
        </svg>
      `;
      row.appendChild(avatar);
    }

    const wrap = document.createElement("div");
    wrap.className = "message-content-wrap";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";
    if (msg.role === "user") {
      bubble.textContent = msg.content;
    } else {
      bubble.innerHTML = renderMarkdown(msg.content);
    }

    const meta = document.createElement("div");
    meta.className = "message-meta";

    const time = document.createElement("span");
    time.textContent = formatClockTime(msg.timestamp);
    meta.appendChild(time);

    if (msg.role === "model") {
      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "copy-msg-btn";
      copyBtn.setAttribute("data-copy-text", msg.content);
      copyBtn.textContent = "Copy";
      meta.appendChild(copyBtn);
    }

    wrap.appendChild(bubble);
    wrap.appendChild(meta);
    row.appendChild(wrap);
    return row;
  }

  function buildThinkingElement() {
    const row = document.createElement("article");
    row.className = "message-row model thinking-row";
    row.setAttribute("aria-label", `${settings.botName} is typing`);

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.innerHTML = `
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
        <path d="M12 2L14.6 9.4L22 12L14.6 14.6L12 22L9.4 14.6L2 12L9.4 9.4L12 2Z" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round"/>
      </svg>
    `;

    const wrap = document.createElement("div");
    wrap.className = "message-content-wrap";
    wrap.innerHTML = `
      <div class="thinking-dots" aria-hidden="true">
        <span></span><span></span><span></span>
      </div>
    `;

    row.appendChild(avatar);
    row.appendChild(wrap);
    return row;
  }

  // --- Event Binding ---
  function bindEvents() {
    toggleSidebarBtn.addEventListener("click", () => {
      const currentlyOpen = appShell.getAttribute("data-sidebar") === "open";
      setSidebarOpen(!currentlyOpen);
    });

    closeSidebarBtn.addEventListener("click", () => setSidebarOpen(false));
    sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));

    newChatBtn.addEventListener("click", handleNewChat);
    topbarNewChatBtn.addEventListener("click", handleNewChat);
    clearAllBtn.addEventListener("click", handleClearAllSessions);

    sessionListEl.addEventListener("click", (e) => {
      const deleteTarget = e.target.closest("[data-delete-session]");
      if (deleteTarget) {
        deleteSessionById(deleteTarget.getAttribute("data-delete-session"));
        return;
      }

      const selectTarget = e.target.closest("[data-select-session]");
      if (selectTarget) {
        selectSessionById(selectTarget.getAttribute("data-select-session"));
      }
    });

    themeToggleBtn.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(current === "dark" ? "light" : "dark");
    });

    welcomeScreen.addEventListener("click", (e) => {
      const starter = e.target.closest("[data-prompt]");
      if (!starter || isLoading) return;
      const prompt = starter.getAttribute("data-prompt");
      if (prompt) {
        submitUserMessage(prompt);
      }
    });

    messagesContainer.addEventListener("click", (e) => {
      const copyCodeBtn = e.target.closest("[data-copy-code]");
      if (copyCodeBtn) {
        const pre = copyCodeBtn.closest(".code-block")?.querySelector("pre code");
        if (pre) {
          copyWithFeedback(pre.textContent || "", copyCodeBtn, "Copy");
        }
        return;
      }

      const copyMsgBtn = e.target.closest("[data-copy-text]");
      if (copyMsgBtn) {
        copyWithFeedback(copyMsgBtn.getAttribute("data-copy-text") || "", copyMsgBtn, "Copy");
      }
    });

    let ignoreNextNewlineInput = false;

    messageInput.addEventListener("input", () => {
      if (ignoreNextNewlineInput && messageInput.value === "\n") {
        messageInput.value = "";
      }
      ignoreNextNewlineInput = false;
      adjustTextareaHeight();
      updateSendButtonState();
    });

    messageInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        if (!isLoading && messageInput.value.trim()) {
          ignoreNextNewlineInput = true;
          setTimeout(() => {
            ignoreNextNewlineInput = false;
          }, 0);
          composerForm.requestSubmit();
        }
      }
    });

    composerForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const text = messageInput.value.trim();
      if (!text || isLoading) return;
      messageInput.value = "";
      adjustTextareaHeight();
      updateSendButtonState();
      submitUserMessage(text);
    });

    stopBtn.addEventListener("click", () => {
      if (activeAbortController) {
        activeAbortController.abort();
      }
    });

    retryBtn.addEventListener("click", () => {
      if (!lastFailedPrompt || isLoading) return;
      const retryText = lastFailedPrompt;
      hideError();
      submitUserMessage(retryText, { isRetry: true });
    });

    dismissErrorBtn.addEventListener("click", hideError);
    openSettingsBtn.addEventListener("click", openSettingsDialog);
    topbarSettingsBtn.addEventListener("click", openSettingsDialog);
    closeSettingsBtn.addEventListener("click", () => settingsDialog.close());

    resetSettingsBtn.addEventListener("click", () => {
      apiUrlInput.value = DEFAULT_SETTINGS.apiUrl;
      botNameInput.value = DEFAULT_SETTINGS.botName;
      settingsError.hidden = true;
    });

    settingsForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const urlVal = apiUrlInput.value.trim();
      const botVal = botNameInput.value.trim() || DEFAULT_SETTINGS.botName;

      if (!isValidEndpointUrl(urlVal)) {
        settingsError.textContent = "Please enter a valid web address.";
        settingsError.hidden = false;
        return;
      }

      settingsError.hidden = true;
      saveSettings({ apiUrl: urlVal, botName: botVal });
      settingsDialog.close();
      showToast("Preferences saved");
    });

    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "b") {
        e.preventDefault();
        const currentlyOpen = appShell.getAttribute("data-sidebar") === "open";
        setSidebarOpen(!currentlyOpen);
      } else if (e.key === "Escape") {
        const isMobile = window.matchMedia("(max-width: 820px)").matches;
        if (isMobile && appShell.getAttribute("data-sidebar") === "open") {
          setSidebarOpen(false);
        }
      }
    });
  }

  // --- Session Actions ---
  function handleNewChat() {
    if (isLoading && activeAbortController) {
      activeAbortController.abort();
    }
    lastFailedPrompt = null;
    hideError();
    if (statusPill.getAttribute("data-state") === "error") {
      setConnectionStatus("ready", "Online");
    }

    const current = getActiveSession();
    if (current && current.messages.length === 0 && !current.sessionId) {
      closeDrawerOnMobile();
      messageInput.focus();
      return;
    }

    const fresh = createSession();
    sessions.unshift(fresh);
    saveSessions();
    saveActiveSessionId(fresh.localId);
    renderAll();
    closeDrawerOnMobile();
    messageInput.focus();
  }

  function selectSessionById(localId) {
    if (!localId || localId === activeLocalId) {
      closeDrawerOnMobile();
      return;
    }
    if (isLoading && activeAbortController) {
      activeAbortController.abort();
    }
    lastFailedPrompt = null;
    hideError();
    if (statusPill.getAttribute("data-state") === "error") {
      setConnectionStatus("ready", "Online");
    }
    saveActiveSessionId(localId);
    renderAll();
    closeDrawerOnMobile();
    messageInput.focus();
  }

  function deleteSessionById(localId) {
    const idx = sessions.findIndex((s) => s.localId === localId);
    if (idx === -1) return;

    if (activeLocalId === localId) {
      lastFailedPrompt = null;
      hideError();
    }
    sessions.splice(idx, 1);
    saveSessions();
    ensureActiveSession();

    renderAll();
    showToast("Chat deleted");
  }

  function handleClearAllSessions() {
    if (isLoading && activeAbortController) {
      activeAbortController.abort();
    }
    lastFailedPrompt = null;
    sessions = [];
    const fresh = createSession();
    sessions.push(fresh);
    saveSessions();
    saveActiveSessionId(fresh.localId);
    hideError();
    setConnectionStatus("ready", "Online");
    renderAll();
    showToast("Chat history cleared");
  }

  function closeDrawerOnMobile() {
    if (window.matchMedia("(max-width: 820px)").matches) {
      setSidebarOpen(false);
    }
  }

  // --- Chat API Integration ---
  async function submitUserMessage(text, options = {}) {
    const session = getActiveSession();
    if (!session) return;

    hideError();
    lastFailedPrompt = null;

    if (!options.isRetry) {
      if (session.messages.length === 0) {
        session.title = truncateTitle(text);
      }
      session.messages.push({
        id: generateLocalId(),
        role: "user",
        content: text,
        timestamp: Date.now(),
      });
      session.updatedAt = Date.now();
      saveSessions();
    }

    setLoadingState(true);
    renderAll();

    activeAbortController = new AbortController();

    try {
      const data = await callBackendChat(
        settings.apiUrl,
        {
          session_id: session.sessionId,
          message: text,
        },
        activeAbortController.signal
      );

      if (data.session_id) {
        session.sessionId = data.session_id;
      }

      session.messages.push({
        id: generateLocalId(),
        role: "model",
        content: typeof data.reply === "string" ? data.reply : String(data.reply ?? ""),
        timestamp: Date.now(),
      });
      session.updatedAt = Date.now();
      saveSessions();

      setConnectionStatus("connected", "Online");
    } catch (err) {
      if (err && err.name === "AbortError") {
        setConnectionStatus("ready", "Online");
        showToast("Response stopped");
      } else {
        lastFailedPrompt = text;
        setConnectionStatus("error", "Offline");
        showError(err?.message || "Unable to get a response right now. Please try again.");
      }
    } finally {
      activeAbortController = null;
      setLoadingState(false);
      renderAll();
      messageInput.focus();
    }
  }

  async function callBackendChat(url, payload, signal) {
    let response;
    try {
      response = await fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
        signal,
      });
    } catch (networkErr) {
      if (networkErr && networkErr.name === "AbortError") {
        throw networkErr;
      }
      throw new Error("Couldn't connect right now. Please check that the service is running and try again.");
    }

    if (!response.ok) {
      throw new Error("Unable to get a response right now. Please try again in a moment.");
    }

    const data = await response.json();
    if (!data || typeof data.reply === "undefined") {
      throw new Error("Received an unexpected reply. Please try again.");
    }
    return data;
  }

  function setLoadingState(loading) {
    isLoading = loading;
    stopBtn.hidden = !loading;
    if (loading) {
      setConnectionStatus("loading", "Typing...");
    }
    updateSendButtonState();
  }

  function updateSendButtonState() {
    const hasText = messageInput.value.trim().length > 0;
    sendBtn.disabled = isLoading || !hasText;
  }

  function adjustTextareaHeight() {
    messageInput.style.height = "auto";
    messageInput.style.height = `${Math.min(messageInput.scrollHeight, 190)}px`;
  }

  function scrollToBottom() {
    requestAnimationFrame(() => {
      chatViewport.scrollTop = chatViewport.scrollHeight;
    });
  }

  function showError(message) {
    errorText.textContent = message;
    errorBanner.hidden = false;
  }

  function hideError() {
    errorBanner.hidden = true;
    if (!isLoading && statusPill.getAttribute("data-state") === "error") {
      setConnectionStatus("ready", "Online");
    }
  }

  function openSettingsDialog() {
    apiUrlInput.value = settings.apiUrl;
    botNameInput.value = settings.botName;
    settingsError.hidden = true;
    settingsDialog.showModal();
  }

  // --- Safe Markdown Renderer ---
  function renderMarkdown(rawText) {
    const text = String(rawText || "").replace(/\r\n/g, "\n");
    const codePlaceholders = [];

    const withPlaceholders = text.replace(
      /```([a-zA-Z0-9_+-]*)[ \t]*\n([\s\S]*?)```/g,
      (_, lang, code) => {
        const idx = codePlaceholders.length;
        const safeLang = escapeHtml((lang || "text").trim() || "text");
        const safeCode = escapeHtml(code.replace(/\n$/, ""));
        codePlaceholders.push(
          `<div class="code-block">` +
            `<div class="code-header">` +
              `<span>${safeLang}</span>` +
              `<button type="button" class="copy-code-btn" data-copy-code="1">Copy</button>` +
            `</div>` +
            `<pre><code>${safeCode}</code></pre>` +
          `</div>`
        );
        return `\n@@CODE_BLOCK_${idx}@@\n`;
      }
    );

    const lines = withPlaceholders.split("\n");
    const htmlParts = [];
    let i = 0;

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (!trimmed) {
        i += 1;
        continue;
      }

      const codeMatch = trimmed.match(/^@@CODE_BLOCK_(\d+)@@$/);
      if (codeMatch) {
        htmlParts.push(codePlaceholders[Number(codeMatch[1])]);
        i += 1;
        continue;
      }

      if (/^([-*_])\1{2,}$/.test(trimmed)) {
        htmlParts.push("<hr />");
        i += 1;
        continue;
      }

      const headingMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
      if (headingMatch) {
        const level = headingMatch[1].length;
        htmlParts.push(`<h${level}>${renderInlineMarkdown(headingMatch[2])}</h${level}>`);
        i += 1;
        continue;
      }

      if (trimmed.startsWith(">")) {
        const quoteLines = [];
        while (i < lines.length && lines[i].trim().startsWith(">")) {
          quoteLines.push(lines[i].trim().replace(/^>\s?/, ""));
          i += 1;
        }
        htmlParts.push(`<blockquote>${quoteLines.map(renderInlineMarkdown).join("<br />")}</blockquote>`);
        continue;
      }

      if (
        trimmed.includes("|") &&
        i + 1 < lines.length &&
        /^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$/.test(lines[i + 1])
      ) {
        const headerCells = splitTableRow(trimmed);
        i += 2;
        const bodyRows = [];
        while (i < lines.length && lines[i].trim().includes("|") && lines[i].trim() !== "") {
          bodyRows.push(splitTableRow(lines[i].trim()));
          i += 1;
        }

        const thead = `<thead><tr>${headerCells
          .map((c) => `<th>${renderInlineMarkdown(c)}</th>`)
          .join("")}</tr></thead>`;
        const tbody = bodyRows.length
          ? `<tbody>${bodyRows
              .map(
                (row) =>
                  `<tr>${headerCells
                    .map((_, colIdx) => `<td>${renderInlineMarkdown(row[colIdx] || "")}</td>`)
                    .join("")}</tr>`
              )
              .join("")}</tbody>`
          : "";

        htmlParts.push(`<div class="table-scroll"><table>${thead}${tbody}</table></div>`);
        continue;
      }

      if (/^[-*+]\s+/.test(trimmed)) {
        const items = [];
        while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*[-*+]\s+/, ""));
          i += 1;
        }
        htmlParts.push(`<ul>${items.map((item) => `<li>${renderInlineMarkdown(item)}</li>`).join("")}</ul>`);
        continue;
      }

      if (/^\d+\.\s+/.test(trimmed)) {
        const items = [];
        while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
          items.push(lines[i].replace(/^\s*\d+\.\s+/, ""));
          i += 1;
        }
        htmlParts.push(`<ol>${items.map((item) => `<li>${renderInlineMarkdown(item)}</li>`).join("")}</ol>`);
        continue;
      }

      const paraLines = [];
      while (
        i < lines.length &&
        lines[i].trim() !== "" &&
        !/^@@CODE_BLOCK_\d+@@$/.test(lines[i].trim()) &&
        !/^([-*_])\1{2,}$/.test(lines[i].trim()) &&
        !/^#{1,4}\s+/.test(lines[i].trim()) &&
        !lines[i].trim().startsWith(">") &&
        !/^\s*[-*+]\s+/.test(lines[i]) &&
        !/^\s*\d+\.\s+/.test(lines[i]) &&
        !(
          lines[i].includes("|") &&
          i + 1 < lines.length &&
          /^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$/.test(lines[i + 1])
        )
      ) {
        paraLines.push(lines[i]);
        i += 1;
      }
      htmlParts.push(`<p>${paraLines.map(renderInlineMarkdown).join("<br />")}</p>`);
    }

    return htmlParts.join("");
  }

  function renderInlineMarkdown(raw) {
    const inlineCodes = [];
    const withInlineTokens = String(raw).replace(/`([^`]+)`/g, (_, code) => {
      const idx = inlineCodes.length;
      inlineCodes.push(`<code class="inline-code">${escapeHtml(code)}</code>`);
      return `@@INLINE_CODE_${idx}@@`;
    });

    let escaped = escapeHtml(withInlineTokens);

    escaped = escaped.replace(
      /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      (_, label, href) =>
        `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>`
    );

    escaped = escaped
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>")
      .replace(/~~([^~]+)~~/g, "<del>$1</del>");

    return escaped.replace(/@@INLINE_CODE_(\d+)@@/g, (_, idx) => inlineCodes[Number(idx)]);
  }

  function splitTableRow(rowText) {
    return rowText
      .replace(/^\|/, "")
      .replace(/\|$/, "")
      .split("|")
      .map((cell) => cell.trim());
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  // --- Utilities ---
  function isValidEndpointUrl(value) {
    if (!value) return false;
    if (value.startsWith("/")) return true;
    try {
      const url = new URL(value);
      return url.protocol === "http:" || url.protocol === "https:";
    } catch {
      return false;
    }
  }

  function truncateTitle(text) {
    const clean = text.replace(/\s+/g, " ").trim();
    return clean.length > 38 ? `${clean.slice(0, 38)}…` : clean;
  }

  function formatClockTime(ts) {
    return new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function formatRelativeTime(ts) {
    const diffSec = Math.floor((Date.now() - ts) / 1000);
    if (diffSec < 60) return "Just now";
    const diffMin = Math.floor(diffSec / 60);
    if (diffMin < 60) return `${diffMin}m ago`;
    const diffHr = Math.floor(diffMin / 60);
    if (diffHr < 24) return `${diffHr}h ago`;
    const diffDay = Math.floor(diffHr / 24);
    return `${diffDay}d ago`;
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch {
      // Fallback below
    }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch {
      ok = false;
    }
    document.body.removeChild(ta);
    return ok;
  }

  function copyWithFeedback(text, btn, defaultLabel) {
    copyText(text).then((ok) => {
      if (!ok) return;
      btn.textContent = "Copied!";
      setTimeout(() => {
        btn.textContent = defaultLabel;
      }, 1400);
    });
  }

  function showToast(message) {
    toastEl.textContent = message;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toastEl.hidden = true;
    }, 2200);
  }
})();
