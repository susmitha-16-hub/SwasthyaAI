# backend/model/sentiment_model.py
# Robust sentiment analyzer:
# - Prefer VADER (works offline, stable)
# - If VADER not installed, use a simple rule-based fallback
# Returns: dict { "mood": str, "confidence": float (0..1), "advice": str }

def analyze_mood(text: str):
    text = (text or "").strip()
    if not text:
        return {
            "mood": "Neutral 😐",
            "confidence": 0.0,
            "advice": "Try writing a few words about how you feel — that helps start reflection."
        }

    # Try VADER first (recommended)
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        analyzer = SentimentIntensityAnalyzer()
        scores = analyzer.polarity_scores(text)   # dict with 'neg','neu','pos','compound'
        compound = float(scores.get("compound", 0.0))  # range -1..1
        confidence = min(1.0, abs(compound))

        if compound >= 0.25:
            mood = "Positive 😊"
            advice = (
                "You sound positive. Keep building on this by doing a short gratitude journaling "
                "exercise (write 3 things you're grateful for). Share your good mood with someone "
                "or channel it into a small creative task to reinforce it."
            )
        elif compound <= -0.25:
            mood = "Negative 😞"
            advice = (
                "It seems you're feeling low. Try 4-4-8 breathing (inhale 4s, hold 4s, exhale 8s) for "
                "two minutes, then drink water and step outside for a short walk. Consider writing "
                "one small thing you can control right now and try it — small wins help."
            )
        else:
            mood = "Neutral 😐"
            advice = (
                "You're relatively neutral. A short activity — a 5-minute stretching break, a quick "
                "walk, or a mindful breathing set — can lift your energy. Try a small hobby for 10 minutes."
            )

        return {"mood": mood, "confidence": confidence, "advice": advice}

    except Exception:
        # VADER unavailable — fallback to a simple rule-based approach
        text_low = text.lower()
        negative_tokens = ["sad", "tired", "lonely", "stressed", "anxious", "depressed", "upset", "down"]
        positive_tokens = ["happy", "good", "great", "joy", "excited", "grateful", "awesome"]

        neg = sum(1 for w in negative_tokens if w in text_low)
        pos = sum(1 for w in positive_tokens if w in text_low)

        if pos > neg:
            return {
                "mood": "Positive 😊",
                "confidence": 0.5,
                "advice": (
                    "You seem upbeat. Keep it going — try expressing gratitude, or spend 10 minutes on a "
                    "creative task you enjoy."
                )
            }
        elif neg > pos:
            return {
                "mood": "Negative 😞",
                "confidence": 0.5,
                "advice": (
                    "You may be feeling low. Take a brief break: breathe deeply, get some water, and step "
                    "outside. Consider talking to a trusted friend about how you feel."
                )
            }
        else:
            return {
                "mood": "Neutral 😐",
                "confidence": 0.3,
                "advice": "You're balanced for now — keep a short self-check schedule and relax with a small hobby."
            }
