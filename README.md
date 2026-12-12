# EmmOS

EmmOS is a voice assistant with a physical body: a small desktop robot that
listens, thinks and talks back. An ESP32-S3 handles the microphone, speaker,
camera and animated eyes, while a FastAPI server processes speech and uses an
LLM to generate responses.

## Architecture

- **ESP32-S3 client (Seeed XIAO ESP32S3 Sense):** captures audio from the
  microphone, plays responses through the speaker, shows emotions on an OLED
  display, turns the head with a servo to follow people, and detects the wake
  word on-device.
- **FastAPI server (Docker):** receives audio from the device, converts speech
  to text, calls the LLM with tools and memory, and converts the answer back
  to speech.
- **LLM:** understands the request, decides which tools to use (weather, time,
  device control) and writes the response.
- **MQTT:** controls other devices in the home.

## Current pipeline (Stage 1, PC prototype)

```
microphone → Whisper (STT) → LLM → Piper (TTS) → speaker
```

| Step | Tool | Runs on |
|------|------|---------|
| Audio capture | `sounddevice`, 16 kHz mono `int16` | Local |
| Speech-to-text | `faster-whisper` (`base`, `int8`) | Local CPU |
| Language model | `openai/gpt-oss-20b` via Groq API | Cloud |
| Text-to-speech | Piper (`es_ES-davefx-medium`, 22.05 kHz) | Local CPU |

## Project structure

```
emmos/
├── src/
│   ├── record.py       # record audio from the microphone to test.wav
│   ├── transcribe.py   # speech-to-text with Whisper
│   ├── llm.py          # chat with the LLM (sliding window memory)
│   └── speak.py        # text-to-speech with Piper
├── models/             # downloaded voices (ignored by Git)
├── requirements.txt
├── .env                # API keys (ignored by Git)
└── README.md
```

## Roadmap

- [x] Stage 0: Development environment
- [ ] Stage 1: Voice assistant on PC
  - [x] Audio recording
  - [x] Speech-to-text (Whisper)
  - [x] LLM chat with memory (Groq)
  - [x] Text-to-speech (Piper)
  - [ ] Full voice-to-voice loop (`main.py`)
- [ ] Stage 2: FastAPI server in Docker
- [ ] Stage 3: ESP32-S3 client
- [ ] Stage 4: On-device wake word
- [ ] Stage 5: Vision
- [ ] Stage 6: MQTT and AWS deployment

## Setup (WSL)

1. System packages. Audio capture in WSL needs ALSA routed through PulseAudio:

```bash
sudo apt install -y python3-venv libportaudio2 libasound2-plugins pulseaudio-utils
printf 'pcm.!default { type pulse }\nctl.!default { type pulse }\n' > ~/.asoundrc
```

2. Python environment and dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. API key. Create a `.env` file in the project root (it is ignored by Git):

```
GROQ_API_KEY=your_key_here
```

4. Text-to-speech voice:

```bash
mkdir -p models && cd models && python3 -m piper.download_voices es_ES-davefx-medium && cd ..
```

## Benchmarks

All measurements on a laptop CPU (WSL2, no dedicated GPU).

### Speech-to-text (Whisper)

`faster-whisper` with `int8` quantization, on a 6 s recording at 16 kHz mono.

Test phrase (13 words):
"Hola EmmOS, ¿qué temperatura hace hoy en Barranquilla? Prende la luz del cuarto."

| Configuration            | Errors | WER  | Time   | RTF  |
|--------------------------|--------|------|--------|------|
| `base`                   | 3      | 23 % | 1.07 s | 0.18 |
| `small`                  | 3      | 23 % | 2.58 s | 0.43 |
| `base` + initial prompt  | 2      | 15 % | 1.47 s | 0.25 |
| `small` + initial prompt | 1      | 8 %  | 2.59 s | 0.43 |

- **WER** (Word Error Rate) = word errors / total words.
- **RTF** (Real-Time Factor) = processing time / audio duration.
  RTF < 1 means faster than real time.
- `initial_prompt="EmmOS, Barranquilla"` fixed the invented wake word
  ("hemos" → "EmmOS") at almost no cost.

**Decision:** `base` + initial prompt. Same accuracy class as `small` on this
test, ~2× faster, and it leaves room in the latency budget for the LLM and
text-to-speech.

**Limitations:** single phrase (n = 1) and single run per configuration.
To do: evaluate on ~20 phrases and average 5 runs each.

### LLM (Groq, `openai/gpt-oss-20b`, `reasoning_effort="low"`)

- Response time: 0.4–0.7 s per question.
- Sliding window of 10 messages: input tokens grow ~24 tokens per turn and
  stop growing once the window is full (239 → 234 tokens at turn 7).

### Text-to-speech (Piper)

- `es_ES-davefx-medium`: RTF 0.12 (~8× faster than real time), 22.05 kHz output.

### Latency budget

| Step           | Approx. latency |
|----------------|-----------------|
| Speech-to-text | ~1.5 s          |
| LLM            | ~0.6 s          |
| Text-to-speech | ~0.3 s          |
| **Total**      | **~2.4 s**      |

Target: under 3 s from end of speech to start of the spoken answer.

## Hardware

- Seeed Studio XIAO ESP32S3 Sense (camera + microphone)
- MAX98357A I2S amplifier + 3 W speaker
- SSD1306 0.96" OLED display (I2C)
- MG90S servo (head rotation)
- SK6812 RGBW LED strip (light halo)
- 3D-printed body (PLA/PETG)