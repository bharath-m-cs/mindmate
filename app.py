# app.py
import os, json, time
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
load_dotenv()

from model import detect_emotion, openai_generate_reply

# Config
OPENAI_ENABLED = os.getenv("ENABLE_OPENAI_GEN", "True").lower() in ("1","true","yes")
LOG_PATH = "data/logs.json"
THOUGHTS_PATH = "data/thoughts.json"
os.makedirs("data", exist_ok=True)

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = os.getenv("SECRET_KEY", "mindmate-secret")

# load responses
with open("responses.json", "r", encoding="utf-8") as f:
    RESPONSES = json.load(f)

def append_log(entry):
    logs=[]
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, "r", encoding="utf-8") as f:
                logs = json.load(f)
        except:
            logs=[]
    logs.append(entry)
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)

def append_thought(th):
    thoughts=[]
    if os.path.exists(THOUGHTS_PATH):
        try:
            with open(THOUGHTS_PATH, "r", encoding="utf-8") as f:
                thoughts = json.load(f)
        except:
            thoughts=[]
    thoughts.append({"text": th, "ts": time.time()})
    with open(THOUGHTS_PATH, "w", encoding="utf-8") as f:
        json.dump(thoughts, f, ensure_ascii=False, indent=2)

@app.route("/")
def index():
    return render_template("login.html")

@app.route("/chat")
def chat_ui():
    return render_template("chat.html")

@app.route("/api/get_response", methods=["POST"])
def get_response():
    data = request.get_json() or request.form
    user_message = (data.get("message") or "").strip()
    personality = data.get("personality", "calm")
    context = data.get("context") or []

    if not user_message:
        return jsonify({"reply":"Please say something.", "emotion":"neutral"})

    # greetings shortcut
    low = user_message.lower()
    if any(w in low for w in ("hello","hi","hey")):
        reply = RESPONSES.get("greeting", ["Hey!"])[0]
        append_log({"text": user_message, "emotion":"greeting", "reply": reply, "ts": time.time()})
        return jsonify({"reply": reply, "emotion":"greeting"})

    # crisis detection
    crisis_keywords = ["suicide","kill myself","i want to die","can't handle","end my life"]
    if any(k in low for k in crisis_keywords):
        reply = ("I'm really sorry — please contact local emergency services or a helpline. "
                 "If you are in India, AASRA: 91-9820466726. If elsewhere, call your local emergency number.")
        append_log({"text": user_message, "emotion":"crisis", "reply": reply, "ts": time.time()})
        return jsonify({"reply": reply, "emotion":"crisis"})

    # detect emotion
    emotion = detect_emotion(user_message)
    # base reply from static set
    options = RESPONSES.get(emotion, RESPONSES.get("default"))
    base = options[0] if isinstance(options, list) else options

    # dynamic generation using OpenAI for richer replies (only sometimes)
    ai_reply = ""
    use_ai = OPENAI_ENABLED and (emotion in ["neutral","fear","surprise","stressed","sadness"])
    if use_ai:
        # keep a short in-memory context list (client may send context)
        ai_reply = openai_generate_reply(user_message, emotion, context)

    # compose final reply
    if ai_reply:
        reply = f"{base}\n\n{ai_reply}"
    else:
        reply = base

    # music triggers only when user explicitly asks (server does not auto-play)
    play_triggers = ["play music", "play song", "play a song", "play", "song please", "music please"]
    wants_music = any(phrase in low for phrase in play_triggers)
    action = None
    if wants_music:
        music_map = {
            "sadness": "https://open.spotify.com/playlist/37i9dQZF1DX7qK8ma5wgG1",
            "stressed": "https://open.spotify.com/playlist/37i9dQZF1DX3rxVfibe1L0",
            "joy": "https://open.spotify.com/playlist/37i9dQZF1DXdPec7aLTmlC",
            "bored": "https://open.spotify.com/playlist/37i9dQZF1DX0XUsuxWHRQd"
        }
        url = music_map.get(emotion, music_map.get("bored"))
        action = {"type":"play_music", "url": url}
        reply = reply + f"\n\nOpening music for you."

    # log and return
    entry = {"text": user_message, "emotion": emotion, "reply": reply, "ts": time.time(), "personality": personality}
    append_log(entry)

    return jsonify({"reply": reply, "emotion": emotion, "action": action})

@app.route("/api/mood_summary", methods=["GET"])
def mood_summary():
    counts={}
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            logs=json.load(f)
        for l in logs:
            emo=l.get("emotion","neutral")
            counts[emo]=counts.get(emo,0)+1
    return jsonify(counts)

@app.route("/api/save_thought", methods=["POST"])
def save_thought():
    data = request.get_json() or request.form
    text = data.get("text","").strip()
    if not text:
        return jsonify({"ok":False,"msg":"Empty"})
    append_thought(text)
    return jsonify({"ok":True})

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/journal")
def journal():
    return render_template("journal.html")

if __name__ == "__main__":
    print("🚀 Starting MindMate (OpenAI) ...")
    app.run(debug=True)
