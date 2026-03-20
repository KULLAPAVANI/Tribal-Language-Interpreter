"""Offline/local interpreter pipeline with Google Translate (unofficial) for tribal languages.

This script records a short clip, transcribes it with OpenAI Whisper,
translates using unofficial Google Translate API (supports Bodo/Mizo/Santali), then plays
speech output using gTTS.

Run:
  python local_interpreter.py

Requirements:
  pip install -U openai-whisper transformers sentencepiece gTTS sounddevice scipy requests

Notes:
  - ASR is local (Whisper auto-detects).
  - Translation uses Google Translate web API (no key needed, supports tribal languages).
  - TTS is local (gTTS for Hindi/English).
  - Loop for "live" mode.
"""

import os
import platform
import requests

import whisper
from gtts import gTTS

# Use built-in winsound on Windows to avoid playsound installation issues.
if platform.system() == "Windows":
    import winsound
else:
    from playsound import playsound

import sounddevice as sd
from scipy.io.wavfile import write

# --- configuration ---
# Input audio language (for Whisper)
# Valid values include "en", "hi". Set to None for auto-detection (best for tribal languages).
INPUT_LANGUAGE = None  # Auto-detect language (Whisper will try to detect Bodo/Mizo/Santali if possible)

# Desired target output language:
#  - "hi" for Hindi
#  - "en" for English
TARGET_LANGUAGE = "hi"

# Audio recording settings
SAMPLE_RATE = 16000
RECORD_SECONDS = 5

# Translation: Uses Azure API (supports tribal languages like Bodo 'brx', Mizo 'lus', Santali 'sat')


def record_audio(path: str, seconds: int, samplerate: int):
    print(f"Recording {seconds} seconds (speak now)...")
    recording = sd.rec(int(seconds * samplerate), samplerate=samplerate, channels=1, dtype="int16")
    sd.wait()
    write(path, samplerate, recording)
    print(f"Saved recording to: {path}")


def transcribe_whisper(wav_path: str, language: str | None) -> str:
    print("Loading Whisper model...")
    model = whisper.load_model("small")
    print("Transcribing...")
    result = model.transcribe(wav_path, language=language)
    return result.get("text", "")


def translate_text_google(text: str, target_language: str) -> str:
    """Translate text using unofficial Google Translate API. Supports Bodo, Mizo, Santali, etc."""
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": "auto",  # auto-detect source language
        "tl": target_language,
        "dt": "t",
        "q": text,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    result = response.json()
    return result[0][0][0] if result[0] else text


def speak_text(text: str, lang: str, output_path: str):
    print("Generating speech...")
    tts = gTTS(text=text, lang=lang)
    tts.save(output_path)

    if platform.system() == "Windows":
        winsound.PlaySound(output_path, winsound.SND_FILENAME)
    else:
        playsound(output_path)


def main():
    print("Starting live interpreter mode. Press Ctrl+C to stop.")
    while True:
        wav_path = "speech.wav"
        out_path = "translated.mp3"

        record_audio(wav_path, RECORD_SECONDS, SAMPLE_RATE)

        detected = transcribe_whisper(wav_path, language=INPUT_LANGUAGE)
        print("Detected text:", detected)

        if not detected.strip():
            print("No speech detected. Try again.")
            continue

        # For tribal languages, use Google Translate (supports Bodo/Mizo/Santali)
        try:
            translated = translate_text_google(detected, TARGET_LANGUAGE)
            print("Translated text:", translated)
        except Exception as e:
            print(f"Translation failed: {e}. Outputting original text.")
            translated = detected

        tts_lang = TARGET_LANGUAGE
        speak_text(translated, lang=tts_lang, output_path=out_path)

        # Ask to continue
        try:
            input("Press Enter to record again, or Ctrl+C to stop...")
        except KeyboardInterrupt:
            print("\nStopping interpreter.")
            break


if __name__ == "__main__":
    main()
