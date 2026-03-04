# model.py
import os
from dotenv import load_dotenv
load_dotenv()

# Hugging Face emotion detection
from transformers import pipeline
# OpenAI
import openai
import time

OPENAI_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
if not OPENAI_KEY:
    raise RuntimeError("OPENAI_API_KEY not found in .env")
openai.api_key = OPENAI_KEY

# Lazy load HF emotion model
_EMO_PIPE = None
_MODEL_NAME = "j-hartmann/emotion-english-distilroberta-base"

def _get_emotion_pipeline():
    global _EMO_PIPE
    if _EMO_PIPE is None:
        print("⏳ Loading emotion detection model...")
        _EMO_PIPE = pipeline("text-classification", model=_MODEL_NAME)
        print("✅ Emotion model loaded.")
    return _EMO_PIPE

def detect_emotion(text: str) -> str:
    if not text or not text.strip():
        return "neutral"
    try:
        pipe = _get_emotion_pipeline()
        out = pipe(text, truncation=True, max_length=512)[0]
        label = out.get("label", "neutral").lower()
        return label
    except Exception as e:
        print("Emotion detection error:", e)
        return "neutral"

def openai_generate_reply(user_text: str, emotion: str, context: list=None) -> str:
    """
    Generate a short empathetic reply using OpenAI (Chat API).
    Returns a string (fallback on error).
    """
    try:
        # Prepare message with emotion hint and short context
        system = (
            "You are MindMate, a friendly supportive chatbot for students. "
            "Respond empathetically and concisely, tailored to the user's emotion."
        )
        mood_instructions = {
            "joy": "Celebrate the user's happiness and ask a short follow up.",
            "sadness": "Be comforting and offer small actions to help (breathing, music).",
            "anger": "Be calm, acknowledge frustration and suggest a short breathing exercise.",
            "fear": "Reassure and suggest small steps to feel safer and calmer.",
            "disgust": "Acknowledge and suggest stepping away from the trigger.",
            "surprise": "React positively and ask how they feel about it.",
            "neutral": "Be friendly and ask an engaging follow-up question.",
            "stressed": "Offer a short breathing exercise or calm suggestion."
        }
        mood = mood_instructions.get(emotion, "Be kind and supportive.")

        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"User (emotion: {emotion}): {user_text}"},
            {"role": "system", "content": mood}
        ]

        # include a small conversation context if provided
        if context:
            messages.append({"role": "system", "content": f"Conversation context (recent): {context[-5:]}"})

        # call OpenAI chat completion
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=messages,
            max_tokens=150,
            temperature=0.8,
            top_p=0.9
        )

        # extract text (supports standard ChatCompletion response)
        text = ""
        if resp and "choices" in resp and len(resp["choices"])>0:
            text = resp["choices"][0]["message"]["content"].strip()
        return text or "I'm here to listen. Tell me more."
    except Exception as e:
        print("OpenAI generation error:", e)
        return "I'm here to listen and support you."
