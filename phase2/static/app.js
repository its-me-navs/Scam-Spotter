const log = document.getElementById("log");
const msgBox = document.getElementById("msg");
const stepsEl = document.getElementById("steps");
const traceEl = document.getElementById("trace");
const STEP_DELAY = 350;               // ms between rule steps (live-trace feel)

function newSessionId() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID();
  return "s" + Math.random().toString(36).slice(2) + Date.now().toString(36);
}
let sessionId = newSessionId();

function addMsg(text, who) {
  const div = document.createElement("div");
  div.className = "msg " + who;
  div.textContent = text;             // textContent only, never innerHTML
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
  return div;
}

async function post(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error("Server error " + res.status);
  return res.json();
}

function clearSteps() {
  stepsEl.innerHTML = "";
  const li = document.createElement("li");
  li.className = "muted";
  li.textContent = "No rules have fired yet.";
  stepsEl.appendChild(li);
}

function showSteps(steps) {
  stepsEl.innerHTML = "";
  if (!steps || steps.length === 0) { clearSteps(); return; }
  traceEl.open = true;
  steps.forEach((s, i) => {
    setTimeout(() => {
      const li = document.createElement("li");
      const id = document.createElement("span");
      id.className = "rid";
      id.textContent = s.rule + ": ";
      const code = document.createElement("code");
      code.textContent = s.text;
      li.append(id, code);
      stepsEl.appendChild(li);
    }, i * STEP_DELAY);
  });
}

async function send() {
  const text = msgBox.value.trim();
  if (!text) return;
  msgBox.value = "";
  const bubble = addMsg(text, "user");
  try {
    const out = await post("/api/chat", { message: text, session_id: sessionId });
    bubble.textContent = out.echo;    // shows the redacted version (OTP/phone hidden)
    addMsg(out.reply, "bot");
    showSteps(out.steps);
  } catch (e) {
    addMsg("Could not reach the server. Is it running on port 8001?", "bot");
  }
}

async function why() {
  try {
    const out = await post("/api/why", { session_id: sessionId });
    addMsg(out.why, "bot");
  } catch (e) {
    addMsg("Could not reach the server.", "bot");
  }
}

async function newChat() {
  try { await post("/api/reset", { session_id: sessionId }); } catch (e) { /* ignore */ }
  sessionId = newSessionId();
  log.innerHTML = "";
  clearSteps();
  addMsg("New chat started. Tell me what happened.", "bot");
}

document.getElementById("sendBtn").addEventListener("click", send);
document.getElementById("whyBtn").addEventListener("click", why);
document.getElementById("newBtn").addEventListener("click", newChat);
msgBox.addEventListener("keydown", (e) => { if (e.key === "Enter") send(); });
addMsg("Hi! Tell me about a call, message or link that worries you, and I'll check it against my scam rules.", "bot");
