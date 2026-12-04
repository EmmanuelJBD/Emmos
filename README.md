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

## Roadmap

- [x] Stage 0: Development environment
- [ ] Stage 1: Voice assistant on PC
- [ ] Stage 2: FastAPI server in Docker
- [ ] Stage 3: ESP32-S3 client
- [ ] Stage 4: On-device wake word
- [ ] Stage 5: Vision
- [ ] Stage 6: MQTT and AWS deployment

## Hardware

- Seeed Studio XIAO ESP32S3 Sense (camera + microphone)
- MAX98357A I2S amplifier + 3 W speaker
- SSD1306 0.96" OLED display (I2C)
- MG90S servo (head rotation)
- SK6812 RGBW LED strip (light halo)
- 3D-printed body (PLA/PETG)

## Setup (WSL)

Audio capture in WSL needs ALSA routed through PulseAudio:

```bash
sudo apt install -y libportaudio2 libasound2-plugins
printf 'pcm.!default { type pulse }\nctl.!default { type pulse }\n' > ~/.asoundrc
```