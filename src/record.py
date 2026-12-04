import numpy as np
import sounddevice as sd
from scipy.io import wavfile

SAMPLE_RATE = 16000  # samples per second
DURATION = 3         # seconds

num_samples = SAMPLE_RATE * DURATION

print("Recording...")
audio = sd.rec(num_samples, samplerate=SAMPLE_RATE, channels=1, dtype="int16")
sd.wait()
print("Done.")

wavfile.write("test.wav", SAMPLE_RATE, audio)

print("Shape:", audio.shape)
print("Dtype:", audio.dtype)
print("Max abs value:", np.max(np.abs(audio.astype(np.int32))))