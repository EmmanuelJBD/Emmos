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
microphone → endpointing → Whisper (STT) → LLM → Piper (TTS) → speaker
```

| Step | Tool | Runs on |
|------|------|---------|
| Audio capture | `sounddevice`, 16 kHz mono `int16`, RMS endpointing | Local |
| Speech-to-text | `faster-whisper` (`base`, `int8`, VAD filter) | Local CPU |
| Language model | `openai/gpt-oss-20b` via Groq API | Cloud |
| Text-to-speech | Piper (`es_ES-davefx-medium`, 22.05 kHz) | Local CPU |

## Project structure

```
emmos/
├── src/
│   ├── main.py         # voice-to-voice loop: listen → transcribe → think → speak
│   ├── record.py       # microphone capture and end-of-speech detection
│   ├── energy.py       # RMS measurement tool used to tune the threshold
│   ├── transcribe.py   # speech-to-text with Whisper
│   ├── llm.py          # chat with the LLM (sliding window memory)
│   └── speak.py        # text-to-speech with Piper
├── models/             # downloaded voices (ignored by Git)
├── requirements.txt
├── .env                # API keys (ignored by Git)
└── README.md
```

Each module can be run on its own as a test (`python3 src/record.py`) or
imported by `main.py`.

## Usage

```bash
source .venv/bin/activate
python3 src/main.py
```

Speak after "Escuchando...". Recording stops automatically when you stop
talking. Say "adiós" to exit.

## Roadmap

- [x] Stage 0: Development environment
- [ ] Stage 1: Voice assistant on PC
  - [x] Audio recording
  - [x] Speech-to-text (Whisper)
  - [x] LLM chat with memory (Groq)
  - [x] Text-to-speech (Piper)
  - [x] Full voice-to-voice loop (`main.py`)
  - [x] End-of-speech detection (RMS endpointing)
  - [ ] Tool calling (time, weather)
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
- `initial_prompt` with uncommon names ("EmmOS, Emmanuel, Barranquilla") fixed
  their transcription at almost no cost.

**Decision:** `base` + initial prompt. Same accuracy class as `small` on this
test, ~2× faster, and it leaves room in the latency budget for the LLM and
text-to-speech.

**Limitations:** single phrase (n = 1) and single run per configuration.
To do: evaluate on ~20 phrases and average 5 runs each.

#### Hallucination on silence

On a 6 s recording with ~1 s of speech and ~5 s of silence, Whisper produced a
repetition loop ("Hola Hola Hola…", 7.96 s). Enabling `vad_filter=True` and
`condition_on_previous_text=False` fixed it on the same audio:
correct text ("Buenos días, Emmos.") in 0.95 s.

### Endpointing (end-of-speech detection)

Frame RMS measured in a quiet room: silence ~1, speech ~800–1700, pauses
between words up to ~0.6 s.

| Parameter    | Value  | Reason                                   |
|--------------|--------|------------------------------------------|
| Frame        | 30 ms  | 480 samples at 16 kHz                    |
| Threshold    | 200    | well above silence, below speech         |
| Silence stop | 800 ms | longer than pauses between words         |
| Pre-roll     | 300 ms | keeps the start of the first syllable    |
| Max length   | 15 s   | safety limit if noise never drops        |

Recording now stops ~0.8 s after the user stops talking, instead of a fixed 6 s.

### LLM (Groq, `openai/gpt-oss-20b`, `reasoning_effort="low"`)

- Response time: 0.4–0.7 s per question.
- Sliding window of 10 messages: input tokens grow ~24 tokens per turn and
  stop growing once the window is full (239 → 234 tokens at turn 7).
- The system prompt tells the model it has no real-time data, so it no longer
  invents the weather or the date. It can still mix up facts (e.g. planet
  sizes), so answers are not guaranteed to be correct.

### Text-to-speech (Piper)

- `es_ES-davefx-medium`: RTF 0.12 (~8× faster than real time), 22.05 kHz output.

###