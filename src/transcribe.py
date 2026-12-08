
import time

import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel

MODEL_SIZE = "base"

# 1. Load the recording
sample_rate, audio = wavfile.read("test.wav")
print("Loaded:", audio.shape, audio.dtype, sample_rate, "Hz")

# 2. Convert int16 -> float32 in [-1, 1]
audio = audio.astype(np.float32) / 32768

# 3. Make it 1-D
audio = audio.flatten()
print("Converted:", audio.shape, audio.dtype)

# 4. Load the model (slow, done once)
model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")

# 5. Transcribe and time it
start = time.time()
segments, info = model.transcribe(audio, language="es", initial_prompt="EmmOS, Barranquilla")
text = "".join(segment.text for segment in segments).strip()
elapsed = time.time() - start

print("Text:", text)
print(f"Took {elapsed:.2f} s")