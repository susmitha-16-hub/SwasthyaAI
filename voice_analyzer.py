import io
import numpy as np
import soundfile as sf

def analyze_voice_tone(audio_bytes):
    """
    Analyze the tone and energy of a voice sample.
    Returns a dictionary with mood, confidence, and energy level.
    """

    try:
        data, samplerate = sf.read(io.BytesIO(audio_bytes))
        data = np.array(data, dtype=float)
        if data.ndim > 1:
            data = np.mean(data, axis=1)
        energy = float(np.sqrt(np.mean(data ** 2)))

        # --- Compute pitch (simplified frequency domain) ---
        fft = np.fft.fft(data)
        freqs = np.fft.fftfreq(len(fft), 1 / samplerate)
        magnitude = np.abs(fft)
        peak_freq = float(freqs[np.argmax(magnitude)])

        # --- Analyze mood based on tone characteristics ---
        if energy > 0.05 and 100 < abs(peak_freq) < 300:
            mood = "Energetic"
            confidence = min(1.0, energy * 15)
        elif energy > 0.02:
            mood = "Calm"
            confidence = min(1.0, energy * 10)
        else:
            mood = "Tired"
            confidence = min(1.0, energy * 8)

        return {
            "mood": mood,
            "confidence": round(confidence, 2),
            "energy": round(energy, 4)
        }

    except Exception as e:
        return {
            "mood": "Unknown",
            "confidence": 0.0,
            "energy": 0.0,
            "error": str(e)
        }
