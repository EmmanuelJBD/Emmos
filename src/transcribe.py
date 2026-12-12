import time

import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel

MODEL_SIZE = "base"
INITIAL_PROMPT = "EmmOS, Emmanuel, Barranquilla"

model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")


def transcribe(audio):
    """Convert int16 samples at 16 kHz to text."""
    audio = audio.astype(np.float32).flatten() / 32768
    segments, _ = model.transcribe(audio, language="es", initial_prompt=INITIAL_PROMPT, vad_filter=True, condition_on_previous_text=False,)
    return "".join(segment.text for segment in segments).strip()


if __name__ == "__main__":
    _, audio = wavfile.read("test.wav")
    start = time.time()
    text = transcribe(audio)
    print("Text:", text)
    print(f"Took {time.time() - start:.2f} s")