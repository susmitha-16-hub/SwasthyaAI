from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime
import io
import speech_recognition as sr
from typing import Any, cast

# Local imports
from model.sentiment_model import analyze_mood
from model.voice_analyzer import analyze_voice_tone

# Flask setup
app = Flask(__name__, template_folder="templates", static_folder="static")
DB_PATH = "moods.db"   # store in current backend folder


# ---------- HOME PAGE ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- TEXT ANALYSIS ----------
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({
            "mood": "Undefined",
            "confidence": 0.0,
            "advice": "Please describe your feelings to get advice."
        })

    result = analyze_mood(text)
    mood = result["mood"]
    confidence = result["confidence"]
    advice = result["advice"]

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO moods (text, mood, confidence, timestamp) VALUES (?, ?, ?, ?)",
        (text, mood, confidence, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

    return jsonify({"mood": mood, "confidence": confidence, "advice": advice})


# ---------- VOICE ANALYSIS ----------
@app.route("/voice_analyze", methods=["POST"])
def voice_analyze():
    file = request.files.get("audio")
    if not file:
        return jsonify({"error": "No audio file uploaded"}), 400

    audio_bytes = file.read()
    r = cast(Any, sr.Recognizer())

    with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
        audio_data = r.record(source)
        try:
            text = r.recognize_google(audio_data)
        except sr.UnknownValueError:
            text = "Could not recognize speech"
        except Exception as e:
            text = str(e)

    tone_result = analyze_voice_tone(audio_bytes)
    text_result = analyze_mood(text)

    mood = f"{text_result['mood']} (Tone: {tone_result['mood']})"
    confidence = (tone_result["confidence"] + text_result["confidence"]) / 2
    advice = (
        f"{text_result['advice']}\n\n"
        f"Your voice tone suggests {tone_result['mood'].lower()} energy. "
        f"If energy feels low, stretch or step outside for fresh air. "
        f"Hydrate and listen to calm music to recenter. "
        f"Balance intensity with rest — mindful breaks refresh focus."
    )

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO moods (text, mood, confidence, timestamp) VALUES (?, ?, ?, ?)",
        (text, mood, confidence, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()

    return jsonify({
        "text": text,
        "mood": mood,
        "confidence": confidence,
        "advice": advice,
        "energy": tone_result["energy"]
    })


# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT * FROM moods ORDER BY timestamp DESC")
    data = c.fetchall()
    conn.close()
    return render_template("dashboard.html", data=data)


# ---------- INIT DATABASE ----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS moods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT,
            mood TEXT,
            confidence REAL,
            timestamp TEXT
        )
    """)
    conn.commit()
    conn.close()


# ---------- MAIN ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
