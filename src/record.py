import numpy as np
import sounddevice as sd
from scipy.io import wavfile

SAMPLE_RATE = 16000  # samples per second
DURATION = 6         # seconds

def record_audio(duration=DURATION):
    """Record from the default microphone and return 1-D int16 samples."""
    num_samples = SAMPLE_RATE * duration
    audio = sd.rec(num_samples, samplerate=SAMPLE_RATE, channels=1, dtype="int16")
    sd.wait()
    return audio.flatten()


if __name__ == "__main__":
    print("Recording...")
    audio = record_audio()
    print("Done.")
    wavfile.write("test.wav", SAMPLE_RATE, audio)
    print("Shape:", audio.shape)
    print("Max abs value:", np.max(np.abs(audio.astype(np.int32))))