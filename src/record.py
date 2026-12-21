from collections import deque

import numpy as np
import sounddevice as sd
from scipy.io import wavfile

SAMPLE_RATE = 16000  # samples per second
DURATION = 6         # seconds, for fixed-length recording

# Voice activity detection, values chosen from measurements (see README)
FRAME_MS = 30
FRAME = SAMPLE_RATE * FRAME_MS // 1000  # 480 samples
THRESHOLD = 200       # RMS: silence ~1, speech ~800-1700
SILENCE_MS = 800      # longer than pauses between words (<= 0.6 s)
PRE_ROLL_MS = 300     # keep audio from just before speech starts
WAIT_SECONDS = 5      # give up if nobody speaks
MAX_SECONDS = 15      # safety limit


def frame_rms(frame):
    """Root mean square of one frame of int16 samples."""
    x = frame.astype(np.float32)
    return float(np.sqrt(np.mean(x ** 2)))


def record_audio(duration=DURATION):
    """Record a fixed duration and return 1-D int16 samples."""
    num_samples = SAMPLE_RATE * duration
    audio = sd.rec(num_samples, samplerate=SAMPLE_RATE, channels=1, dtype="int16")
    sd.wait()
    return audio.flatten()


def record_until_silence():
    """Record from when speech starts until the speaker stops.

    Returns 1-D int16 samples, or an empty array if nobody spoke.
    """
    pre_roll = deque(maxlen=PRE_ROLL_MS // FRAME_MS)
    frames = []
    speaking = False
    silent_frames = 0
    silence_limit = SILENCE_MS // FRAME_MS
    wait_limit = WAIT_SECONDS * 1000 // FRAME_MS
    max_frames = MAX_SECONDS * 1000 // FRAME_MS

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="int16") as stream:
        for i in range(max_frames):
            frame, _ = stream.read(FRAME)
            frame = frame.flatten()
            loud = frame_rms(frame) > THRESHOLD

            if not speaking:
                pre_roll.append(frame)
                if loud:
                    speaking = True
                    frames.extend(pre_roll)
                elif i >= wait_limit:
                    break
            else:
                frames.append(frame)
                silent_frames = 0 if loud else silent_frames + 1
                if silent_frames >= silence_limit:
                    break

    if not frames:
        return np.array([], dtype=np.int16)
    return np.concatenate(frames)


if __name__ == "__main__":
    print("Habla cuando quieras...")
    audio = record_until_silence()
    print(f"Recorded {len(audio) / SAMPLE_RATE:.2f} s")
    wavfile.write("test.wav", SAMPLE_RATE, audio)