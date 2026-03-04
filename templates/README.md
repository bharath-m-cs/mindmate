# MindMate — Emotion-Aware Student Companion (Flask)

## Features
- Text + voice chat UI (dark theme)
- Emotion detection (Hugging Face DistilRoBERTa)
- Empathetic replies via OpenAI Chat API
- Calm Mode breathing animation
- Spotify playlist opening (only when user asks)
- Local mood logging + dashboard
- Journal to save short thoughts

## Setup (local machine)
1. Clone or copy the MindMate folder.
2. Create a Python venv (recommended) and activate it.
3. Install dependencies:
   pip install -r requirements.txt
4. Create `.env` in project root and add:
   FLASK_ENV=development
   SECRET_KEY=mindmate-secret
   OPENAI_API_KEY=sk-...
   OPENAI_MODEL=gpt-4o-mini
5. Run the app:
   python app.py
6. Open browser: http://127.0.0.1:5000

## Notes
- Do not commit `.env` to source control.
- Spotify opens in a new tab (you need a Spotify account to play).
- For production, secure API keys and use HTTPS.

## Demo Flow (judges)
1. Start app and show console: "OPENAI_API_KEY loaded..."
2. Type "Hello" → greeting
3. Type "I'm stressed about exams" → Calm Mode and supportive reply
4. Type "Play some music" → Spotify playlist opens
5. Show Dashboard → mood counts and badges
6. Save a thought in Journal

