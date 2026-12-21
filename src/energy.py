import numpy as np

from record import record_audio, frame_rms, SAMPLE_RATE

FRAME_MS = 100  # 100 ms per line, so the output is readable
FRAME = SAMPLE_RATE * FRAME_MS // 1000


def frame_rms(frame):
    """Root mean square of one frame of int16 samples."""
    x = frame.astype(np.float32)
    return float(np.sqrt(np.mean(x ** 2)))


if __name__ == "__main__":
    print("Quédate en silencio 2 s, luego habla 3 s...")
    audio = record_audio(5)
    for i in range(0, len(audio) - FRAME + 1, FRAME):
        rms = frame_rms(audio[i:i + FRAME])
        t = i / SAMPLE_RATE
        print(f"{t:4.1f} s  {rms:7.1f}  {'#' * int(rms / 50)}")