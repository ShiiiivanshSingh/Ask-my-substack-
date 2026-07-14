const form = document.getElementById("ask-form");
const input = document.getElementById("query");
const ticketsEl = document.getElementById("tickets");
const emptyState = document.getElementById("empty-state");

const sidebar = document.getElementById("sidebar");
const sidebarCollapse = document.getElementById("sidebar-collapse");
const sidebarExpand = document.getElementById("sidebar-expand");
const sidebarBackdrop = document.getElementById("sidebar-backdrop");
const historyList = document.getElementById("history-list");
const historyEmpty = document.getElementById("history-empty");


const terminalFab = document.getElementById("terminal-fab");
const terminalPanel = document.getElementById("terminal-panel");
const terminalClose = document.getElementById("terminal-close");
const terminalBody = document.getElementById("terminal-body");

const HISTORY_KEY = "askWritesHistory";
let ticketCount = 0;
let apiCallCount = 0;

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
  } catch (e) {
    return [];
  }
}

function saveHistory(entries) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(entries.slice(0, 50)));
}

function pushHistory(query) {
  const entries = loadHistory();
  entries.unshift({ query, ts: Date.now() });
  saveHistory(entries);
}

function renderHistory() {
  const entries = loadHistory();
  historyList.innerHTML = "";
  if (entries.length === 0) {
    historyEmpty.style.display = "block";
    return;
  }
  historyEmpty.style.display = "none";
  for (const entry of entries) {
    const li = document.createElement("li");
    li.className = "history-item";
    const span = document.createElement("span");
    span.textContent = entry.query;
    li.appendChild(span);
    li.addEventListener("click", () => {
      input.value = entry.query;
      form.requestSubmit();
    });
    historyList.appendChild(li);
  }
}

const SIDEBAR_KEY = "askWritesSidebarOpen";
const isMobile = () => window.innerWidth <= 820;

function setSidebarOpen(open) {
  if (open) {
    sidebar.classList.remove("hidden");
    sidebar.classList.add("open");
    sidebarExpand.classList.add("hidden");
    document.body.classList.remove("sidebar-collapsed");
    if (isMobile()) sidebarBackdrop.classList.add("visible");
  } else {
    sidebar.classList.remove("open");
    sidebarExpand.classList.remove("hidden");
    document.body.classList.add("sidebar-collapsed");
    sidebarBackdrop.classList.remove("visible");
    // On mobile keep visible in DOM but slid out; on desktop hide it
    if (!isMobile()) sidebar.classList.add("hidden");
  }
  localStorage.setItem(SIDEBAR_KEY, open ? "1" : "0");
}

sidebarCollapse.addEventListener("click", () => setSidebarOpen(false));
sidebarExpand.addEventListener("click", () => setSidebarOpen(true));
sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));

// Restore saved state, but always start collapsed on mobile
const savedOpen = localStorage.getItem(SIDEBAR_KEY) === "1";
setSidebarOpen(!isMobile() && savedOpen);


renderHistory();

// History nudge in empty state opens the sidebar
const historyNudge = document.getElementById("history-nudge");
if (historyNudge) {
  historyNudge.addEventListener("click", () => setSidebarOpen(true));
}

terminalFab.addEventListener("click", () => {
  terminalPanel.classList.toggle("hidden");
});

terminalClose.addEventListener("click", () => {
  terminalPanel.classList.add("hidden");
});

function appendTerminal(text, cls) {
  const line = document.createElement("div");
  line.className = `terminal-line ${cls || ""}`.trim();
  line.textContent = text;
  terminalBody.appendChild(line);
  terminalBody.scrollTop = terminalBody.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

function inlineFormat(text) {
  return escapeHtml(text)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(?<!\*)\*([^*]+)\*(?!\*)/g, "<em>$1</em>");
}

function renderMarkdownLite(text) {
  const lines = text.split("\n");
  const blocks = [];
  let listBuffer = [];
  let listType = null;

  function flushList() {
    if (listBuffer.length === 0) return;
    const tag = listType === "ol" ? "ol" : "ul";
    blocks.push(`<${tag}>${listBuffer.map((li) => `<li>${inlineFormat(li)}</li>`).join("")}</${tag}>`);
    listBuffer = [];
    listType = null;
  }

  for (const raw of lines) {
    const line = raw.trim();
    if (!line) {
      flushList();
      continue;
    }
    const numbered = line.match(/^\d+\.\s+(.*)/);
    const bulleted = line.match(/^[-*]\s+(.*)/);
    if (numbered) {
      if (listType !== "ol") flushList();
      listType = "ol";
      listBuffer.push(numbered[1]);
    } else if (bulleted) {
      if (listType !== "ul") flushList();
      listType = "ul";
      listBuffer.push(bulleted[1]);
    } else {
      flushList();
      blocks.push(`<p>${inlineFormat(line)}</p>`);
    }
  }
  flushList();
  return blocks.join("");
}

function truncate(text, max) {
  if (!text) return "";
  return text.length > max ? text.slice(0, max) + "..." : text;
}

function logInsights(query, result) {
  appendTerminal(`$ query: "${query}"`, "terminal-query");
  const sourceCls = result.source === "cache" ? "terminal-cache" : "terminal-api";
  appendTerminal(`> source: ${result.source} (score ${result.score.toFixed(3)})`, sourceCls);
  if (result.source === "cache" && result.cached_from) {
    appendTerminal(`> originally answered from: ${result.cached_from}`, "terminal-muted");
  }
  if (result.context) {
    appendTerminal(`> context retrieved:\n${truncate(result.context, 400)}`, "terminal-muted");
  }
  if (result.source === "kb" || result.source === "api") {
    apiCallCount += 1;
    appendTerminal(`> api calls this session: ${apiCallCount}`, "terminal-api");
  }
}

function stampLabel(source) {
  if (source === "kb") return "knowledge base";
  if (source === "cache") return "cache";
  return "no match";
}

function createTicket(query) {
  ticketCount += 1;
  const serial = String(ticketCount).padStart(4, "0");
  const ticket = document.createElement("div");
  ticket.className = "ticket loading";

  const serialEl = document.createElement("div");
  serialEl.className = "ticket-serial";
  serialEl.textContent = `No. ${serial}`;

  const questionEl = document.createElement("p");
  questionEl.className = "ticket-question";
  questionEl.textContent = query;

  const answerEl = document.createElement("div");
  answerEl.className = "ticket-answer";
  answerEl.textContent = "Flipping back through Shivansh's essays...";

  const footer = document.createElement("div");
  footer.className = "ticket-footer";

  ticket.appendChild(serialEl);
  ticket.appendChild(questionEl);
  ticket.appendChild(answerEl);
  ticket.appendChild(footer);
  ticketsEl.prepend(ticket);

  // Wait one frame for layout to settle (e.g. empty state hiding) then scroll
  requestAnimationFrame(() => {
    ticket.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  return { ticket, serialEl, answerEl, footer };
}

function finishTicket(refs, result) {
  refs.ticket.classList.remove("loading");
  let finalHtml = renderMarkdownLite(result.answer);
  refs.answerEl.innerHTML = finalHtml;

  if (result.source === "api" || result.source === "kb") {
    refs.serialEl.classList.add("ticket-serial-api");
  }

  if (result.context) {
    const urlMatch = result.context.match(/URL:\s*(https:\/\/sh1vansh\.substack\.com\/p\/[^\s\n]+)/);
    if (urlMatch) {
      const urlBtn = document.createElement("a");
      urlBtn.href = urlMatch[1];
      urlBtn.target = "_blank";
      urlBtn.className = "article-link-btn";
      urlBtn.textContent = "Read the entire article!";
      refs.footer.appendChild(urlBtn);
    }
  }
}

let allQuickBtns = Array.from(document.querySelectorAll(".quick-btn"));
const quickRow = document.querySelector(".quick-row");
const diceBtn = document.getElementById("quick-dice-btn");

function shuffleAndDisplayQuickBtns() {
  if (allQuickBtns.length > 0 && quickRow) {
    // Shuffle the array
    for (let i = allQuickBtns.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [allQuickBtns[i], allQuickBtns[j]] = [allQuickBtns[j], allQuickBtns[i]];
    }
    
    // Clear old buttons
    allQuickBtns.forEach(btn => btn.remove());
    
    // Append top 10
    allQuickBtns.slice(0, 10).forEach(btn => quickRow.appendChild(btn));
    
    // Ensure dice button is at the very end
    if (diceBtn) {
      quickRow.appendChild(diceBtn);
    }
  }
}

// Initial shuffle
shuffleAndDisplayQuickBtns();

if (diceBtn) {
  diceBtn.addEventListener("click", () => {
    shuffleAndDisplayQuickBtns();
  });
}

allQuickBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    input.value = btn.dataset.query;
    form.requestSubmit();
  });
});

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const query = input.value.trim();
  if (!query) return;

  emptyState.classList.add("hidden");
  const refs = createTicket(query);
  input.value = "";
  pushHistory(query);
  renderHistory();

  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const result = await res.json();
    if (result.error) {
      refs.ticket.classList.remove("loading");
      refs.answerEl.textContent = result.error;
      appendTerminal(`$ error: ${result.error}`, "terminal-api");
      return;
    }
    finishTicket(refs, result);
    logInsights(query, result);
  } catch (err) {
    refs.ticket.classList.remove("loading");
    refs.answerEl.textContent = "Something went wrong reaching the server.";
    appendTerminal(`$ request failed: ${err}`, "terminal-api");
  }
});
