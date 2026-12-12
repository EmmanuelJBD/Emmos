import time

import numpy as np
import sounddevice as sd
from piper_tts import PiperVoice

VOICE_PATH = "models/es_ES-davefx-medium.onnx"

voice = PiperVoice.load(VOICE_PATH)

text = "Hola Emmanuel, ¿que hay para hoy?"

start = time.time()
chunks = list(voice.synthesize(text))
elapsed = time.time() - start

sample_rate = chunks[0].sample_rate
audio = np.frombuffer(b"".join(c.audio_int16_bytes for c in chunks), dtype=np.int16)
duration = len(audio) / sample_rate

print(f"Sample rate: {sample_rate} Hz")
print(f"Audio: {duration:.2f} s, synthesized in {elapsed:.2f} s")
print(f"RTF: {elapsed / duration:.2f}")

sd.play(audio, samplerate=sample_rate)
sd.wait()