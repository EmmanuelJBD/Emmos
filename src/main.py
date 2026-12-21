import time

from record import record_until_silence
from transcribe import transcribe
from llm import ask
from speak import speak

EXIT_WORDS = ("adiós", "adios", "apágate", "salir")


def main():
    print("EmmOS listo. Di 'adiós' para terminar.")
    while True:
        print("\nEscuchando...")
        audio = record_until_silence()
        if audio.size == 0:
            continue

        start = time.time()
        text = transcribe(audio)
        stt_time = time.time() - start

        if not text:
            print("(No escuché nada)")
            continue
        print(f"Tú: {text}")

        if any(word in text.lower() for word in EXIT_WORDS):
            speak("Hasta luego, Emmanuel.")
            break

        answer, llm_time, _ = ask(text)
        print(f"EmmOS: {answer}")
        print(f"  [STT {stt_time:.2f} s | LLM {llm_time:.2f} s]")
        speak(answer)


if __name__ == "__main__":
    main()