(() => {
  "use strict";

  const STORAGE_KEY = "prismmlx.web.conversation.v1";
  const $ = (id) => document.getElementById(id);
  const app = $("app");
  const emptyState = $("emptyState");
  const conversation = $("conversation");
  const messagesElement = $("messages");
  const bottomAnchor = $("bottomAnchor");
  const composerRegion = $("composerRegion");
  const homeComposerHost = $("homeComposerHost");
  const composerDock = $("composerDock");
  const prompt = $("prompt");
  const sendButton = $("sendButton");
  const thinkingToggle = $("thinkingToggle");
  const thinkingState = $("thinkingState");
  const modelName = $("modelName");
  const heroModel = $("heroModel");
  const modelDot = $("modelDot");
  const conversationName = $("conversationName");
  const newChat = $("newChat");

  const state = {
    config: null,
    messages: [],
    thinking: false,
    generating: false,
    controller: null,
    runId: 0,
    nodes: new Map(),
  };

  function newId() {
    return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 9)}`;
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    })[character]);
  }

  function renderInline(raw) {
    const inlineCode = [];
    let text = String(raw).replace(/`([^`\n]+)`/g, (_, code) => {
      const index = inlineCode.length;
      inlineCode.push(`<code>${escapeHtml(code)}</code>`);
      return `\uE200${index}\uE201`;
    });
    text = escapeHtml(text);
    text = text.replace(
      /\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>',
    );
    text = text.replace(/\*\*([^*\n]+)\*\*/g, "<strong>$1</strong>");
    text = text.replace(/~~([^~\n]+)~~/g, "<del>$1</del>");
    text = text.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, "$1<em>$2</em>");
    text = text.replace(/\uE200(\d+)\uE201/g, (_, index) => inlineCode[Number(index)]);
    return text;
  }

  function splitTableRow(line) {
    let value = line.trim();
    if (value.startsWith("|")) {
      value = value.slice(1);
    }
    if (value.endsWith("|")) {
      value = value.slice(0, -1);
    }
    return value.split("|").map((cell) => cell.trim());
  }

  function isTableSeparator(line) {
    if (!line || !line.includes("-")) {
      return false;
    }
    const cells = splitTableRow(line);
    return cells.length > 0 && cells.every((cell) => /^:?-{3,}:?$/.test(cell));
  }

  function isSpecialLine(lines, index) {
    const line = lines[index];
    const trimmed = line.trim();
    return (
      !trimmed ||
      /^\uE100\d+\uE101$/.test(trimmed) ||
      /^#{1,4}\s+/.test(trimmed) ||
      /^([-*+]|\d+[.)])\s+/.test(trimmed) ||
      /^>\s?/.test(trimmed) ||
      /^(-{3,}|\*{3,}|_{3,})$/.test(trimmed) ||
      (line.includes("|") && isTableSeparator(lines[index + 1] || ""))
    );
  }

  function renderMarkdown(markdown) {
    const codeBlocks = [];
    let working = String(markdown || "").replace(
      /```([^\n`]*)\n?([\s\S]*?)(?:```|$)/g,
      (_, language, code) => {
        const index = codeBlocks.length;
        const label = String(language || "code").trim().slice(0, 36) || "code";
        codeBlocks.push(
          `<div class="code-block"><div class="code-head"><span>${escapeHtml(label)}</span>` +
          `<button class="code-copy" type="button">Copy</button></div>` +
          `<pre><code>${escapeHtml(code.replace(/\n$/, ""))}</code></pre></div>`,
        );
        return `\n\n\uE100${index}\uE101\n\n`;
      },
    );
    const lines = working.replace(/\r\n?/g, "\n").split("\n");
    const output = [];
    let index = 0;

    while (index < lines.length) {
      const line = lines[index];
      const trimmed = line.trim();
      if (!trimmed) {
        index += 1;
        continue;
      }

      const codeToken = trimmed.match(/^\uE100(\d+)\uE101$/);
      if (codeToken) {
        output.push(codeBlocks[Number(codeToken[1])]);
        index += 1;
        continue;
      }

      const heading = trimmed.match(/^(#{1,4})\s+(.+)$/);
      if (heading) {
        const level = heading[1].length;
        output.push(`<h${level}>${renderInline(heading[2])}</h${level}>`);
        index += 1;
        continue;
      }

      if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
        output.push("<hr>");
        index += 1;
        continue;
      }

      if (line.includes("|") && isTableSeparator(lines[index + 1] || "")) {
        const headers = splitTableRow(line);
        index += 2;
        const rows = [];
        while (index < lines.length && lines[index].trim() && lines[index].includes("|")) {
          rows.push(splitTableRow(lines[index]));
          index += 1;
        }
        output.push(
          '<div class="table-scroll"><table><thead><tr>' +
          headers.map((cell) => `<th>${renderInline(cell)}</th>`).join("") +
          "</tr></thead><tbody>" +
          rows.map((row) => (
            "<tr>" +
            headers.map((_, column) => `<td>${renderInline(row[column] || "")}</td>`).join("") +
            "</tr>"
          )).join("") +
          "</tbody></table></div>",
        );
        continue;
      }

      const unordered = trimmed.match(/^[-*+]\s+(.+)$/);
      const ordered = trimmed.match(/^\d+[.)]\s+(.+)$/);
      if (unordered || ordered) {
        const tag = unordered ? "ul" : "ol";
        const expression = unordered ? /^[-*+]\s+(.+)$/ : /^\d+[.)]\s+(.+)$/;
        const items = [];
        while (index < lines.length) {
          const match = lines[index].trim().match(expression);
          if (!match) {
            break;
          }
          items.push(`<li>${renderInline(match[1])}</li>`);
          index += 1;
        }
        output.push(`<${tag}>${items.join("")}</${tag}>`);
        continue;
      }

      if (/^>\s?/.test(trimmed)) {
        const quotes = [];
        while (index < lines.length && /^\s*>\s?/.test(lines[index])) {
          quotes.push(lines[index].replace(/^\s*>\s?/, ""));
          index += 1;
        }
        output.push(`<blockquote>${quotes.map(renderInline).join("<br>")}</blockquote>`);
        continue;
      }

      const paragraph = [line.trim()];
      index += 1;
      while (index < lines.length && !isSpecialLine(lines, index)) {
        paragraph.push(lines[index].trim());
        index += 1;
      }
      output.push(`<p>${paragraph.map(renderInline).join("<br>")}</p>`);
    }

    return output.join("");
  }

  function splitAssistantText(raw, thinkingEnabled) {
    let text = String(raw || "");
    if (!thinkingEnabled) {
      return {
        reasoning: "",
        answer: text.replace(/^\s*<think>[\s\S]*?<\/think>\s*/i, ""),
      };
    }
    const closing = text.indexOf("</think>");
    if (closing === -1) {
      return {
        reasoning: text.replace(/^\s*<think>/i, "").trimStart(),
        answer: "",
      };
    }
    return {
      reasoning: text.slice(0, closing).replace(/^\s*<think>/i, "").trim(),
      answer: text.slice(closing + 8).replace(/^\s+/, ""),
    };
  }

  function formatSpeed(value) {
    if (!Number.isFinite(value)) {
      return "— tokens/s";
    }
    if (value >= 100) {
      return `${Math.round(value)} tokens/s`;
    }
    if (value >= 10) {
      return `${value.toFixed(1)} tokens/s`;
    }
    return `${value.toFixed(2)} tokens/s`;
  }

  function createMessageElement(message) {
    const root = document.createElement("article");
    root.className = `message ${message.role}`;
    root.dataset.messageId = message.id;
    if (message.role === "user") {
      const bubble = document.createElement("div");
      bubble.className = "user-bubble";
      bubble.textContent = message.content;
      root.append(bubble);
      messagesElement.append(root);
      state.nodes.set(message.id, { root, bubble });
      return state.nodes.get(message.id);
    }

    root.innerHTML = `
      <div class="assistant-inner">
        <details class="reasoning" hidden>
          <summary class="reasoning-summary">Thinking</summary>
          <div class="reasoning-content markdown"></div>
        </details>
        <div class="answer markdown"></div>
        <div class="message-error" hidden></div>
        <div class="message-footer">
          <div class="message-actions">
            <button class="icon-button copy-message" type="button" aria-label="Copy response">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="11" height="11" rx="2"></rect><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"></path></svg>
              <span class="copy-label">Copy</span>
            </button>
          </div>
          <div class="message-metrics"></div>
        </div>
      </div>
    `;
    messagesElement.append(root);
    const nodes = {
      root,
      reasoning: root.querySelector(".reasoning"),
      reasoningSummary: root.querySelector(".reasoning-summary"),
      reasoningContent: root.querySelector(".reasoning-content"),
      answer: root.querySelector(".answer"),
      error: root.querySelector(".message-error"),
      metrics: root.querySelector(".message-metrics"),
      copy: root.querySelector(".copy-message"),
      copyLabel: root.querySelector(".copy-label"),
    };
    nodes.reasoning.addEventListener("toggle", () => {
      message.reasoningOpen = nodes.reasoning.open;
    });
    nodes.copy.addEventListener("click", async () => {
      const parts = splitAssistantText(message.content, message.thinkingEnabled);
      await copyText(parts.answer || message.content);
      nodes.copyLabel.textContent = "Copied";
      window.setTimeout(() => {
        nodes.copyLabel.textContent = "Copy";
      }, 1200);
    });
    state.nodes.set(message.id, nodes);
    return nodes;
  }

  function renderAssistant(message) {
    const nodes = state.nodes.get(message.id);
    if (!nodes) {
      return;
    }
    const parts = splitAssistantText(message.content, message.thinkingEnabled);
    const hasReasoning = message.thinkingEnabled && Boolean(parts.reasoning);
    nodes.reasoning.hidden = !hasReasoning;
    if (hasReasoning) {
      if (message.reasoningOpen === undefined) {
        message.reasoningOpen = !parts.answer;
      }
      if (parts.answer && message.reasoningOpen && !message.autoCollapsedReasoning) {
        message.reasoningOpen = false;
        message.autoCollapsedReasoning = true;
      }
      nodes.reasoning.open = Boolean(message.reasoningOpen);
      nodes.reasoningSummary.textContent = message.generating && !parts.answer
        ? "Thinking…"
        : "Thought for a moment";
      nodes.reasoningContent.innerHTML = renderMarkdown(parts.reasoning);
    } else {
      nodes.reasoningContent.replaceChildren();
    }

    if (parts.answer) {
      nodes.answer.innerHTML = renderMarkdown(parts.answer);
    } else if (message.generating && !hasReasoning) {
      nodes.answer.innerHTML = '<span class="typing-dots" aria-label="Generating"><span></span><span></span><span></span></span>';
    } else {
      nodes.answer.replaceChildren();
    }

    nodes.error.hidden = !message.error;
    nodes.error.textContent = message.error || "";
    nodes.copy.hidden = message.generating || !message.content;
    nodes.metrics.replaceChildren();

    if (message.generating) {
      const status = document.createElement("span");
      status.className = "message-status";
      status.textContent = parts.answer
        ? "Writing…"
        : hasReasoning
          ? "Reasoning through the response…"
          : "Waiting for the model…";
      nodes.metrics.append(status);
      return;
    }

    if (message.metrics) {
      const speed = document.createElement("span");
      speed.className = "speed-value";
      speed.textContent = formatSpeed(Number(message.metrics.decodeTokS));
      nodes.metrics.append(speed);
      if (Number.isFinite(Number(message.metrics.completionTokens))) {
        const divider = document.createElement("span");
        divider.className = "metric-divider";
        divider.textContent = "•";
        const count = document.createElement("span");
        count.textContent = `${Number(message.metrics.completionTokens).toLocaleString()} tokens`;
        nodes.metrics.append(divider, count);
      }
      if (message.thinkingEnabled) {
        const divider = document.createElement("span");
        divider.className = "metric-divider";
        divider.textContent = "•";
        const note = document.createElement("span");
        note.textContent = "Thinking on";
        nodes.metrics.append(divider, note);
      }
    } else if (message.stopped) {
      const status = document.createElement("span");
      status.className = "message-status";
      status.textContent = "Stopped · tokens/s unavailable";
      nodes.metrics.append(status);
    }
  }

  function renderMessage(message) {
    let nodes = state.nodes.get(message.id);
    if (!nodes) {
      nodes = createMessageElement(message);
    }
    if (message.role === "user") {
      nodes.bubble.textContent = message.content;
    } else {
      renderAssistant(message);
    }
  }

  function renderAllMessages() {
    messagesElement.replaceChildren();
    state.nodes.clear();
    for (const message of state.messages) {
      createMessageElement(message);
      renderMessage(message);
    }
  }

  function conversationIsNearBottom() {
    return conversation.scrollHeight - conversation.scrollTop - conversation.clientHeight < 160;
  }

  function scrollToBottom(force = false) {
    if (force || conversationIsNearBottom()) {
      window.requestAnimationFrame(() => bottomAnchor.scrollIntoView({ block: "end" }));
    }
  }

  function queueAssistantRender(message, forceScroll = false) {
    if (message.renderQueued) {
      return;
    }
    message.renderQueued = true;
    window.requestAnimationFrame(() => {
      message.renderQueued = false;
      if (!state.messages.includes(message)) {
        return;
      }
      renderAssistant(message);
      scrollToBottom(forceScroll);
    });
  }

  function serializableMessages() {
    return state.messages.map((message) => ({
      id: message.id,
      role: message.role,
      content: message.content,
      thinkingEnabled: Boolean(message.thinkingEnabled),
      metrics: message.metrics || null,
      finishReason: message.finishReason || null,
      stopped: Boolean(message.stopped),
      error: message.error || null,
    }));
  }

  function saveConversation() {
    if (!state.config || !state.messages.length) {
      return;
    }
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify({
        version: 1,
        model: state.config.model,
        title: conversationName.textContent,
        thinking: state.thinking,
        messages: serializableMessages(),
      }));
    } catch (_) {
      // Conversation remains usable when storage is unavailable or full.
    }
  }

  function restoreConversation() {
    if (!state.config) {
      return false;
    }
    try {
      const saved = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || "null");
      if (
        !saved ||
        saved.version !== 1 ||
        saved.model !== state.config.model ||
        !Array.isArray(saved.messages) ||
        !saved.messages.length
      ) {
        return false;
      }
      const restored = saved.messages
        .filter((message) => (
          message &&
          ["user", "assistant"].includes(message.role) &&
          typeof message.content === "string"
        ))
        .map((message) => ({
          id: typeof message.id === "string" ? message.id : newId(),
          role: message.role,
          content: message.content,
          thinkingEnabled: Boolean(message.thinkingEnabled),
          metrics: message.metrics && typeof message.metrics === "object" ? message.metrics : null,
          finishReason: message.finishReason || null,
          stopped: Boolean(message.stopped || (message.role === "assistant" && !message.content)),
          error: typeof message.error === "string" ? message.error : null,
          generating: false,
        }));
      if (!restored.length) {
        return false;
      }
      state.messages = restored;
      state.thinking = Boolean(saved.thinking);
      if (typeof saved.title === "string" && saved.title) {
        conversationName.textContent = saved.title;
      } else {
        updateConversationTitle();
      }
      return true;
    } catch (_) {
      return false;
    }
  }

  function updateConversationTitle() {
    const first = state.messages.find((message) => message.role === "user");
    if (!first) {
      conversationName.textContent = "New chat";
      return;
    }
    const compact = first.content.replace(/\s+/g, " ").trim();
    conversationName.textContent = compact.length > 43 ? `${compact.slice(0, 43)}…` : compact;
  }

  function showEmptyState() {
    app.classList.add("is-empty");
    emptyState.hidden = false;
    conversation.hidden = true;
    homeComposerHost.append(composerRegion);
    conversationName.textContent = "New chat";
  }

  function showConversation() {
    app.classList.remove("is-empty");
    emptyState.hidden = true;
    conversation.hidden = false;
    composerDock.append(composerRegion);
  }

  function updateComposer() {
    const hasText = Boolean(prompt.value.trim());
    sendButton.disabled = state.generating ? false : (!hasText || !state.config);
    sendButton.setAttribute(
      "aria-label",
      state.generating ? "Stop generating" : "Send message",
    );
    app.classList.toggle("is-generating", state.generating);
    thinkingToggle.setAttribute("aria-pressed", String(state.thinking));
    thinkingState.textContent = state.thinking ? "On" : "Off";
  }

  function requestMessages(excludedId) {
    return state.messages
      .filter((message) => (
        message.id !== excludedId &&
        (message.role === "user" || (message.role === "assistant" && message.content.trim()))
      ))
      .map((message) => ({ role: message.role, content: message.content }));
  }

  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      try {
        await navigator.clipboard.writeText(text);
        return;
      } catch (_) {
        // Fall through to the legacy path.
      }
    }
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.className = "clipboard-fallback";
    document.body.append(area);
    area.select();
    document.execCommand("copy");
    area.remove();
  }

  function parseMetric(payload, assistant) {
    const usage = payload.usage || assistant.metrics || {};
    const engine = payload.engine_stats || {};
    assistant.metrics = {
      promptTokens: usage.prompt_tokens ?? assistant.metrics?.promptTokens ?? null,
      completionTokens: usage.completion_tokens ?? assistant.metrics?.completionTokens ?? null,
      totalTokens: usage.total_tokens ?? assistant.metrics?.totalTokens ?? null,
      ttftS: engine.ttft_s ?? assistant.metrics?.ttftS ?? null,
      decodeTokS: engine.decode_tok_s ?? assistant.metrics?.decodeTokS ?? null,
    };
  }

  function consumeEventBlock(block, assistant) {
    const data = block
      .split(/\r?\n/)
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).trimStart())
      .join("\n");
    if (!data) {
      return false;
    }
    if (data === "[DONE]") {
      assistant.done = true;
      return true;
    }
    let payload;
    try {
      payload = JSON.parse(data);
    } catch (_) {
      return false;
    }
    if (payload.error) {
      throw new Error(payload.error.message || "The model returned an error.");
    }
    if (payload.usage || payload.engine_stats) {
      parseMetric(payload, assistant);
    }
    for (const choice of payload.choices || []) {
      if (choice.finish_reason) {
        assistant.finishReason = choice.finish_reason;
      }
      const delta = choice.delta || {};
      const text = typeof delta.content === "string"
        ? delta.content
        : typeof delta.reasoning_content === "string"
          ? delta.reasoning_content
          : "";
      if (text) {
        assistant.content += text;
        queueAssistantRender(assistant);
      }
    }
    return false;
  }

  async function streamResponse(assistant, runId) {
    const controller = new AbortController();
    state.controller = controller;
    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-PrismMLX-UI": "1",
        },
        body: JSON.stringify({
          messages: requestMessages(assistant.id),
          thinking: assistant.thinkingEnabled,
        }),
        signal: controller.signal,
      });
      if (!response.ok) {
        let message = `Model request failed (HTTP ${response.status}).`;
        try {
          const payload = await response.json();
          message = payload.error?.message || message;
        } catch (_) {
          // Keep the status-based message for non-JSON errors.
        }
        throw new Error(message);
      }
      if (!response.body) {
        throw new Error("The browser cannot read the streamed response.");
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      while (true) {
        const { value, done } = await reader.read();
        buffer += decoder.decode(value || new Uint8Array(), { stream: !done });
        buffer = buffer.replace(/\r\n/g, "\n");
        let boundary = buffer.indexOf("\n\n");
        while (boundary !== -1) {
          const block = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary + 2);
          if (consumeEventBlock(block, assistant)) {
            await reader.cancel();
            buffer = "";
            break;
          }
          boundary = buffer.indexOf("\n\n");
        }
        if (done || assistant.done) {
          break;
        }
      }
      if (!assistant.done && buffer.trim()) {
        consumeEventBlock(buffer, assistant);
      }
    } catch (error) {
      if (error?.name === "AbortError") {
        assistant.stopped = true;
      } else if (state.messages.includes(assistant)) {
        assistant.error = error instanceof Error ? error.message : String(error);
      }
    } finally {
      if (state.runId === runId) {
        state.generating = false;
        state.controller = null;
        assistant.generating = false;
        assistant.done = true;
        if (!assistant.metrics && !assistant.error && assistant.stopped) {
          assistant.metrics = null;
        }
        renderAssistant(assistant);
        updateComposer();
        saveConversation();
        prompt.focus();
      }
    }
  }

  function sendMessage(textOverride) {
    if (state.generating) {
      state.controller?.abort();
      return;
    }
    const content = String(textOverride ?? prompt.value).trim();
    if (!content || !state.config) {
      return;
    }
    const userMessage = {
      id: newId(),
      role: "user",
      content,
      generating: false,
    };
    const assistant = {
      id: newId(),
      role: "assistant",
      content: "",
      thinkingEnabled: state.thinking,
      metrics: null,
      finishReason: null,
      stopped: false,
      error: null,
      generating: true,
      reasoningOpen: undefined,
      autoCollapsedReasoning: false,
    };
    state.messages.push(userMessage, assistant);
    prompt.value = "";
    if (!conversationName.textContent || conversationName.textContent === "New chat") {
      updateConversationTitle();
    }
    showConversation();
    createMessageElement(userMessage);
    renderMessage(userMessage);
    createMessageElement(assistant);
    renderAssistant(assistant);
    state.generating = true;
    state.runId += 1;
    const runId = state.runId;
    updateComposer();
    saveConversation();
    scrollToBottom(true);
    streamResponse(assistant, runId);
  }

  function startNewChat() {
    state.runId += 1;
    state.controller?.abort();
    state.controller = null;
    state.generating = false;
    state.messages = [];
    state.nodes.clear();
    messagesElement.replaceChildren();
    prompt.value = "";
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch (_) {
      // Ignore unavailable storage.
    }
    showEmptyState();
    updateComposer();
    prompt.focus();
  }

  function toggleThinking() {
    state.thinking = !state.thinking;
    updateComposer();
    saveConversation();
  }

  function bindEvents() {
    $("brand").addEventListener("click", (event) => {
      event.preventDefault();
      startNewChat();
    });
    newChat.addEventListener("click", startNewChat);
    thinkingToggle.addEventListener("click", toggleThinking);
    sendButton.addEventListener("click", () => sendMessage());
    prompt.addEventListener("input", updateComposer);
    prompt.addEventListener("keydown", (event) => {
      if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        sendMessage();
      }
    });
    for (const suggestion of document.querySelectorAll("[data-prompt]")) {
      suggestion.addEventListener("click", () => {
        prompt.value = suggestion.dataset.prompt || "";
        updateComposer();
        prompt.focus();
      });
    }
    document.addEventListener("click", async (event) => {
      const button = event.target.closest?.(".code-copy");
      if (!button) {
        return;
      }
      const code = button.closest(".code-block")?.querySelector("pre code")?.textContent || "";
      await copyText(code);
      button.textContent = "Copied";
      window.setTimeout(() => {
        button.textContent = "Copy";
      }, 1200);
    });
  }

  async function initialize() {
    bindEvents();
    updateComposer();
    try {
      const response = await fetch("/api/config", { cache: "no-store" });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      state.config = await response.json();
      modelName.textContent = state.config.model;
      heroModel.textContent = state.config.model;
      modelDot.classList.add("is-ready");
      document.title = `${state.config.model} · PrismMLX`;
      state.thinking = Boolean(state.config.thinking_default);
    } catch (_) {
      modelName.textContent = "Model unavailable";
      heroModel.textContent = "model unavailable";
      state.config = null;
    }
    if (restoreConversation()) {
      showConversation();
      renderAllMessages();
      updateComposer();
      window.requestAnimationFrame(() => {
        conversation.scrollTop = conversation.scrollHeight;
      });
    } else {
      showEmptyState();
      updateComposer();
    }
    saveConversation();
    prompt.focus();
  }

  initialize();
})();
