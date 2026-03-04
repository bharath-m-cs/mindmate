// static/dashboard.js
async function loadMood() {
  const res = await fetch("/api/mood_summary");
  const counts = await res.json();
  // Basic rendering - console
  console.log("Mood summary", counts);
}
document.addEventListener("DOMContentLoaded", loadMood);
