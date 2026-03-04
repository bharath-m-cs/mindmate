// static/script.js
const sendBtn = document.getElementById("send-btn");
const micBtn = document.getElementById("mic-btn");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");
const calmOverlay = document.getElementById("calm-overlay");
const stopCalm = document.getElementById("stop-calm");
const dashboardBtn = document.getElementById("dashboard-btn");
const journalBtn = document.getElementById("journal-btn");

let CONTEXT = []; // short client-side context

function addMessage(sender, text) {
  const d = document.createElement("div");
  d.classList.add("message", sender);
  d.textContent = text;
  chatBox.appendChild(d);
  chatBox.scrollTop = chatBox.scrollHeight;
}

addMessage("bot", "👋 Hey! I'm MindMate. How are you feeling today?");

async function sendMessage(text) {
  if (!text) return;
  addMessage("user", text);
  userInput.value = "";
  const typing = document.createElement("div");
  typing.classList.add("message", "bot");
  typing.textContent = "MindMate is thinking...";
  chatBox.appendChild(typing);
  chatBox.scrollTop = chatBox.scrollHeight;

  // update context
  CONTEXT.push(text);
  if (CONTEXT.length > 6) CONTEXT.shift();

  try {
    const res = await fetch("/api/get_response", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, context: CONTEXT }),
    });
    const data = await res.json();
    typing.remove();
    addMessage("bot", data.reply || "I'm here to listen.");

    // update aura
    const mood = (data.emotion || "neutral").toLowerCase();
    const aura = document.getElementById("emotion-aura");
    switch (mood) {
      case "joy":
        aura.style.background = "linear-gradient(90deg,#00c853,#66ffb3)";
        break;
      case "sadness":
        aura.style.background = "linear-gradient(90deg,#2196F3,#90CAF9)";
        break;
      case "stressed":
        aura.style.background = "linear-gradient(90deg,#ff9a9e,#fecfef)";
        break;
      case "anger":
        aura.style.background = "linear-gradient(90deg,#ff5252,#ff9e80)";
        break;
      default:
        aura.style.background = "linear-gradient(90deg,#0000,#0000)";
        break;
    }

    // speak: remove emojis
    const clean = (data.reply || "").replace(/[^\w\s.,!?']/g, "");
    if (clean) {
      const u = new SpeechSynthesisUtterance(clean);
      u.rate = 1;
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(u);
    }

    // action: play music if server returned a url
    if (data.action && data.action.type === "play_music" && data.action.url) {
      const ok = confirm("Open Spotify playlist for you?");
      if (ok) window.open(data.action.url, "_blank");
    }

    // Calm mode trigger
    if (data.emotion && data.emotion.toLowerCase().includes("stress")) {
      calmOverlay.classList.remove("hidden");
      window.speechSynthesis.cancel();
    }
  } catch (err) {
    typing.remove();
    addMessage("bot", "⚠️ Error contacting server.");
    console.error(err);
  }
}

sendBtn.addEventListener("click", () => {
  const t = userInput.value.trim();
  if (t) sendMessage(t);
});

userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    const t = userInput.value.trim();
    if (t) sendMessage(t);
  }
});

// Voice input
micBtn.addEventListener("click", () => {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert("Speech input not supported in this browser.");
    return;
  }
  const rec = new SpeechRecognition();
  rec.lang = "en-US";
  rec.interimResults = false;
  rec.maxAlternatives = 1;
  rec.start();
  rec.onresult = (e) => {
    const text = e.results[0][0].transcript;
    sendMessage(text);
  };
  rec.onerror = (e) => console.warn("Speech error", e);
});

// Calm overlay stop
if (stopCalm)
  stopCalm.addEventListener("click", () => calmOverlay.classList.add("hidden"));

// Dashboard / Journal navigation
if (dashboardBtn)
  dashboardBtn.addEventListener(
    "click",
    () => (window.location = "/dashboard")
  );
if (journalBtn)
  journalBtn.addEventListener("click", () => (window.location = "/journal"));
