import os
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-20b"
MAX_MESSAGES = 10  # sliding window: last 5 questions + 5 answers
SYSTEM_PROMPT = (
    "Eres EmmOS, un asistente de voz en español. "
    "Responde en una o dos frases cortas, sin listas, emojis ni markdown, "
    "porque tu respuesta se va a escuchar en voz alta. "
    "Escribe los números con palabras, por ejemplo 'dos coma ocho millones'."
    "No tienes acceso a internet ni a datos en tiempo real: si te preguntan "
     "el clima, la hora o noticias, dilo con honestidad en vez de inventar."
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
history = []


def ask(text):
    """Send text to the LLM with recent history and return the answer."""
    recent = history[-MAX_MESSAGES:]
    messages = (
        [{"role": "system", "content": SYSTEM_PROMPT}]
        + recent
        + [{"role": "user", "content": text}]
    )

    start = time.time()
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=500,
        reasoning_effort="low",
    )
    elapsed = time.time() - start

    answer = response.choices[0].message.content
    history.append({"role": "user", "content": text})
    history.append({"role": "assistant", "content": answer})
    return answer, elapsed, response.usage


if __name__ == "__main__":
    while True:
        text = input("Tú: ")
        if text.lower() == "salir":
            break
        answer, elapsed, usage = ask(text)
        print(f"EmmOS: {answer}")
        print(f"  [{elapsed:.2f} s | in: {usage.prompt_tokens} | out: {usage.completion_tokens}]")