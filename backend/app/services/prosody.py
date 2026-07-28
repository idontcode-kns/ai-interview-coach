"""
Computes delivery metrics from audio + transcript timestamps:
words-per-minute, pause count/duration, pitch variance, volume variance.
"""
import librosa
import numpy as np

# Below this gap (seconds) between consecutive words, it's not a "pause"
PAUSE_THRESHOLD_SEC = 0.6


def analyze_prosody(audio_file_path: str, transcript: dict) -> dict:
    y, sr = librosa.load(audio_file_path, sr=16000)
    duration_sec = transcript["duration_sec"] or (len(y) / sr)

    # --- Pace ---
    word_count = transcript["word_count"]
    wpm = (word_count / duration_sec) * 60 if duration_sec > 0 else 0

    # --- Pauses (from word-level timestamps) ---
    all_words = [w for seg in transcript["segments"] for w in seg["words"]]
    pauses = []
    for i in range(1, len(all_words)):
        gap = all_words[i]["start"] - all_words[i - 1]["end"]
        if gap >= PAUSE_THRESHOLD_SEC:
            pauses.append(gap)

    avg_pause_ms = (sum(pauses) / len(pauses) * 1000) if pauses else 0.0

    # --- Pitch variance (proxy for monotone vs. expressive delivery) ---
    # pyin is more robust than simple autocorrelation for speech F0 tracking
    f0, voiced_flag, _ = librosa.pyin(
        y, fmin=librosa.note_to_hz("C2"), fmax=librosa.note_to_hz("C6"), sr=sr
    )
    voiced_f0 = f0[voiced_flag] if voiced_flag is not None else np.array([])
    pitch_variance = float(np.var(voiced_f0)) if len(voiced_f0) > 0 else 0.0

    # --- Volume variance (proxy for confident vs. trailing-off delivery) ---
    rms = librosa.feature.rms(y=y)[0]
    volume_variance = float(np.var(rms))

    return {
        "wpm": round(wpm, 1),
        "pause_count": len(pauses),
        "avg_pause_ms": round(avg_pause_ms, 1),
        "pitch_variance": round(pitch_variance, 2),
        "volume_variance": round(volume_variance, 6),
    }
