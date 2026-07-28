"""
Turns raw audio into a transcript with timestamps.

Key gotcha: WhisperModel.transcribe() returns a (generator, info) tuple.
The generator is LAZY — nothing actually runs until you iterate it. If you
forget to consume it (e.g. just do `segments = model.transcribe(path)` and
return that), you'll silently get an empty/unrun result downstream.
"""
from faster_whisper import WhisperModel


def transcribe(model: WhisperModel, audio_file_path: str) -> dict:
    segments_generator, info = model.transcribe(
        audio_file_path,
        word_timestamps=True,
    )

    # Consuming the generator here is what actually triggers inference
    segments = list(segments_generator)

    full_text = " ".join(seg.text.strip() for seg in segments).strip()
    word_count = len(full_text.split())

    return {
        "text": full_text,
        "language": info.language,
        "duration_sec": info.duration,
        "segments": [
            {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text.strip(),
                # word-level timestamps power the "pause detection" logic
                # in the prosody analyzer next milestone
                "words": [
                    {"word": w.word, "start": w.start, "end": w.end}
                    for w in (seg.words or [])
                ],
            }
            for seg in segments
        ],
        "word_count": word_count,
    }
