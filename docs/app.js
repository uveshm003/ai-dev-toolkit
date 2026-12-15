const guide = "https://github.com/uveshm003/ai-dev-toolkit";
const localFile = location.protocol === "file:";
const byId = new Map(catalog.map((tool) => [tool.id, tool]));
const recipes = {
  "Solo builder": [
    "gstack",
    "karpathy-guidelines",
    "context7",
    "impeccable",
    "ccusage",
  ],
  "Flutter dev": [
    "flutter-agent-plugins",
    "dart-skills",
    "marionette-mcp",
    "context7",
    "matt-pococks-skills",
  ],
  "Team lead": [
    "spec-kitty",
    "elephant-goldfish-model",
    "claude-code-action",
    "claude-code-security-review",
    "skillspector",
  ],
  Writer: [
    "humanizer",
    "marketing-skills",
    "anthropic-document-skills",
    "diagram-design",
  ],
  "Learning AI": [
    "nn-zero-to-hero",
    "learnharness",
    "llm-council",
    "autoresearch",
  ],
};
const compatibility = {
  "Claude Code": /Claude Code/i,
  Codex: /\bCodex\b/i,
  Cursor: /\bCursor\b/i,
  Copilot: /\bCopilot\b/i,
  "Gemini CLI": /\bGemini(?: CLI)?\b/i,
  OpenCode: /\bOpenCode\b/i,
  "Any MCP client": /any MCP client/i,
  "Any skills agent": /any skills agent|any agent that supports skills/i,
  "Any coding agent": /any coding agent|any agent or chat/i,
  "GitHub Actions": /GitHub Actions/i,
};
const $ = (id) => document.getElementById(id);
const controls = ["search", "stage", "agent", "publisher"].map($);
const selected = new Set();

function button(label, action) {
  const el = document.createElement("button");
  el.textContent = label;
  el.addEventListener("click", action);
  return el;
}

function readStack() {
  selected.clear();
  const ids = new URLSearchParams(location.hash.slice(1)).get("stack") || "";
  for (const id of ids.split(",")) {
    if (byId.has(id)) selected.add(id);
  }
  renderStack();
  renderResults();
}

function stackHash() {
  return selected.size ? "#stack=" + [...selected].join(",") : "";
}

function updateStack() {
  const hash = stackHash();
  try {
    history.replaceState(null, "", location.pathname + location.search + hash);
  } catch {
    location.hash = hash;
  }
  renderStack();
  updateButtons();
}

function toggle(id) {
  if (selected.has(id)) selected.delete(id);
  else selected.add(id);
  updateStack();
}

function renderStack() {
  $("stack-count").textContent = selected.size;
  $("share").disabled = !selected.size;
  $("share-status").textContent = "";
  $("manual-link").hidden = true;
  const pills = [...selected].map((id) => {
    const name = byId.get(id).name;
    const pill = button(name + " ×", () => {
      const next = pill.nextElementSibling || pill.previousElementSibling;
      toggle(id);
      const target =
        next &&
        [...$("picked").children].find(
          (item) => item.dataset.id === next.dataset.id,
        );
      (target || $("recipes").firstElementChild).focus();
    });
    pill.dataset.id = id;
    pill.setAttribute("aria-label", "Remove " + name + " from stack");
    return pill;
  });
  $("picked").replaceChildren(...pills);
  if (!selected.size)
    $("picked").textContent =
      "Add tools from the index or start with a recipe.";
}

async function share() {
  const value = localFile
    ? [...selected]
        .map((id) => byId.get(id))
        .map((tool) => tool.name + " — " + guide + "#" + tool.anchor)
        .join("\n")
    : location.href;
  try {
    await navigator.clipboard.writeText(value);
    $("share-status").textContent = localFile
      ? "Tool list copied."
      : "Stack link copied.";
  } catch {
    const input = $("manual-link");
    input.hidden = false;
    input.value = value;
    input.select();
    $("share-status").textContent = "Copy the selected text.";
  }
}

function compatible(tool, agent) {
  if (!agent) return true;
  const tags = tool.tags.split("(sister projects")[0];
  if (compatibility[agent].test(tags)) return true;
  const codingAgents = [
    "Claude Code",
    "Codex",
    "Cursor",
    "Copilot",
    "Gemini CLI",
    "OpenCode",
  ];
  return (
    codingAgents.includes(agent) &&
    /any MCP client|any coding agent|any agent or chat|any skills agent|any agent that supports skills/i.test(
      tags,
    )
  );
}

function matches(tool) {
  const [search, stage, agent, publisher] = controls.map(
    (control) => control.value,
  );
  const haystack = [tool.name, tool.stage, tool.summary, tool.repo, tool.tags]
    .join(" ")
    .toLowerCase();
  return (
    search
      .trim()
      .toLowerCase()
      .split(/\s+/)
      .every((term) => haystack.includes(term)) &&
    (!stage || stage === tool.stage) &&
    compatible(tool, agent) &&
    (!publisher || (publisher === "official") === tool.official)
  );
}

function card(tool) {
  const article = document.createElement("article");
  const category = document.createElement("p");
  category.className = "category";
  category.textContent = tool.stage;
  const title = document.createElement("h3");
  title.textContent = tool.name;
  const summary = document.createElement("p");
  summary.className = "summary";
  summary.textContent = tool.summary;
  const footer = document.createElement("div");
  footer.className = "card-foot";
  const detail = document.createElement("a");
  detail.href = guide + "#" + tool.anchor;
  detail.textContent = "Guide ↗";
  detail.setAttribute("aria-label", tool.name + " guide");
  const add = button("", () => toggle(tool.id));
  add.dataset.id = tool.id;
  footer.append(detail, add);
  article.append(category, title, summary, footer);
  return article;
}

function updateButtons() {
  for (const el of $("results").querySelectorAll("button")) {
    const active = selected.has(el.dataset.id);
    el.textContent = active ? "✓ Added" : "+ Add";
    el.setAttribute("aria-label", byId.get(el.dataset.id).name + " in stack");
    el.setAttribute("aria-pressed", active);
  }
}

function renderResults() {
  const tools = catalog.filter(matches);
  $("count").textContent =
    tools.length + (tools.length === 1 ? " tool" : " tools");
  $("results").replaceChildren(...tools.map(card));
  $("empty").hidden = tools.length > 0;
  updateButtons();
}

for (const stage of [...new Set(catalog.map((tool) => tool.stage))].sort()) {
  $("stage").add(new Option(stage, stage));
}
for (const agent of Object.keys(compatibility))
  $("agent").add(new Option(agent, agent));
for (const [name, ids] of Object.entries(recipes)) {
  $("recipes").append(
    button(name, () => {
      ids.forEach((id) => selected.add(id));
      updateStack();
    }),
  );
}
controls.forEach((control) => control.addEventListener("input", renderResults));
$("reset").addEventListener("click", () => {
  controls.forEach((control) => {
    control.value = "";
  });
  renderResults();
  $("search").focus();
});
if (localFile) $("share").textContent = "Copy tool list";
$("share").addEventListener("click", share);
window.addEventListener("hashchange", readStack);
readStack();
