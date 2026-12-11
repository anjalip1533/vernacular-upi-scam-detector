let displayedLogs = [];
let editingLogId = null;

function setSample(text, channel) {
  document.getElementById("msgInput").value = text;
  document.getElementById("inputType").value = channel;
}

function startVoiceInput() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert("Aapka browser Speech Recognition support nahi karta. Chrome ya Edge use karein!");
    return;
  }

  const recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.interimResults = false;

  const micBtn = document.getElementById("micBtn");
  const statusEl = document.getElementById("micStatus");

  recognition.onstart = () => {
    document.getElementById("inputType").value = "VOICE_CALL";
    micBtn.classList.add("listening");
    micBtn.innerText = "🔴 Listening...";
    statusEl.innerText = "Mic ON hai — ab Hinglish mein bolein...";
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    document.getElementById("msgInput").value = transcript;
    statusEl.innerText = "Voice captured! Scanning...";
    runScan();
  };

  recognition.onerror = (event) => {
    statusEl.innerText = "Mic error: " + event.error;
  };

  recognition.onend = () => {
    micBtn.classList.remove("listening");
    micBtn.innerText = "🎤 Speak Call Audio";
  };

  recognition.start();
}

// Poori screen clear karega (Database mein sab safe rahega)
function deleteFrontendView() {
  displayedLogs = [];
  document.getElementById("resultPanel").classList.add("hidden");
  renderTable();
}

// Single row sirf frontend screen se hatayega (Database mein safe rahega)
function deleteSingleRowFrontendOnly(id) {
  if (editingLogId === id) cancelEdit();
  displayedLogs = displayedLogs.filter(item => item.id !== id);
  renderTable();
}

// Single row ko edit karne ke liye input box mein load karega (Save karne par DB mein update hoga)
function startEditRow(id) {
  const row = displayedLogs.find(item => item.id === id);
  if (!row) return;

  editingLogId = id;
  document.getElementById("msgInput").value = row.message_text;
  document.getElementById("inputType").value = row.input_type;
  document.getElementById("formHeading").innerText = `Editing Message #${id} (Updates Database)`;
  document.getElementById("submitBtn").innerText = "Update in DB & Re-Analyze";
  document.getElementById("cancelEditBtn").classList.remove("hidden");
  document.getElementById("msgInput").focus();
}

function cancelEdit() {
  editingLogId = null;
  document.getElementById("msgInput").value = "";
  document.getElementById("formHeading").innerText = "1. Real-Time SMS & Voice Call Analyzer";
  document.getElementById("submitBtn").innerText = "Scan & Analyze Risk";
  document.getElementById("cancelEditBtn").classList.add("hidden");
}

async function runScan() {
  const message = document.getElementById("msgInput").value.trim();
  const input_type = document.getElementById("inputType").value;
  if (!message) {
    alert("Pehle koi message enter karein ya Mic button se bolein!");
    return;
  }

  const isEditing = editingLogId !== null;
  const url = isEditing ? `/api/scan/${editingLogId}` : "/api/scan";
  const method = isEditing ? "PUT" : "POST";

  const response = await fetch(url, {
    method: method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, input_type })
  });
  const data = await response.json();

  const panel = document.getElementById("resultPanel");
  panel.classList.remove("hidden", "scam", "safe");
  panel.classList.add(data.is_scam ? "scam" : "safe");

  document.getElementById("resTitle").innerText = data.is_scam
    ? "⚠️ Fraud Alert Detected"
    : "✅ Legitimate Message";
  document.getElementById("resBadge").innerText = `${data.risk_level} (${data.confidence}%)`;
  document.getElementById("resKeywords").innerText =
    "Matched Triggers: " + (data.matched_keywords.length ? data.matched_keywords.join(", ") : "None");
  document.getElementById("resAdvice").innerText = data.advice;

  const now = new Date().toISOString().slice(0, 19).replace("T", " ");

  if (isEditing) {
    displayedLogs = displayedLogs.map(item =>
      item.id === data.id
        ? {
            ...item,
            input_type,
            message_text: message,
            is_scam: data.is_scam ? 1 : 0,
            risk_level: data.risk_level,
            confidence_score: data.confidence,
            created_at: now
          }
        : item
    );
    cancelEdit();
  } else {
    displayedLogs.unshift({
      id: data.id,
      input_type,
      message_text: message,
      is_scam: data.is_scam ? 1 : 0,
      risk_level: data.risk_level,
      confidence_score: data.confidence,
      created_at: now
    });
  }

  renderTable();
}

function renderTable() {
  const total = displayedLogs.length;
  const scams = displayedLogs.filter(x => x.is_scam === 1).length;
  document.getElementById("statTotal").innerText = total;
  document.getElementById("statScam").innerText = scams;
  document.getElementById("statSafe").innerText = total - scams;

  const tbody = document.getElementById("logsTableBody");
  if (!displayedLogs.length) {
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; color:#94a3b8;">Display empty (Database history safe hai — wapas lane ke liye "Refresh DB" dabayein).</td></tr>';
    return;
  }

  tbody.innerHTML = displayedLogs.map(row => `
    <tr>
      <td>#${row.id}</td>
      <td>${row.input_type}</td>
      <td title="${row.message_text}">${row.message_text.substring(0, 26)}...</td>
      <td class="${row.is_scam ? 'badge-scam' : 'badge-safe'}">${row.risk_level}</td>
      <td>${row.confidence_score}%</td>
      <td>${row.created_at}</td>
      <td class="action-cell">
        <button class="row-edit-btn" onclick="startEditRow(${row.id})">Edit</button>
        <button class="row-del-btn" onclick="deleteSingleRowFrontendOnly(${row.id})">Delete</button>
      </td>
    </tr>
  `).join("");
}

// Database se poori history wapas load karega
async function loadHistory() {
  const response = await fetch("/api/history");
  const data = await response.json();
  displayedLogs = data.logs;
  renderTable();
}

window.onload = loadHistory;