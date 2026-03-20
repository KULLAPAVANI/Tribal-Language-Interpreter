"""Simple pipeline using Google Cloud APIs.

Requirements:
  pip install google-cloud-speech google-cloud-translate google-cloud-texttospeech sounddevice scipy

Setup:
  1) Create a Google Cloud project.
  2) Enable Speech-to-Text, Translate, and Text-to-Speech APIs.
  3) Create a service account key JSON and set:
       set GOOGLE_APPLICATION_CREDENTIALS=path\to\key.json

Usage:
  python gcp_interpreter.py

This script records a short clip, transcribes it, translates it, and plays the result.
"""

import os
import platform
import tempfile

import sounddevice as sd
from scipy.io.wavfile import write

from google.cloud import speech
from google.cloud import texttospeech
from google.cloud import translate_v2 as translate

# Use built-in winsound on Windows to avoid playsound installation issues.
if platform.system() == "Windows":
    import winsound
else:
    from playsound import playsound

# --- configuration ---
SOURCE_LANGUAGE = "en-US"   # use "hi-IN" for Hindi input
TARGET_LANGUAGE = "hi"     # output language for translation & TTS ("en" for English)
RECORD_SECONDS = 5
SAMPLE_RATE = 16000


def record_wav(path: str, seconds: int, samplerate: int):
    print(f"Recording {seconds}s of audio... (speak now)")
    recording = sd.rec(int(seconds * samplerate), samplerate=samplerate, channels=1, dtype="int16")
    sd.wait()
    write(path, samplerate, recording)
    print(f"Saved recording to: {path}")


def transcribe_google(path: str, language_code: str) -> str:
    client = speech.SpeechClient()

    with open(path, "rb") as f:
        content = f.read()

    audio = speech.RecognitionAudio(content=content)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
        sample_rate_hertz=SAMPLE_RATE,
        language_code=language_code,
    )

    response = client.recognize(config=config, audio=audio)
    if not response.results:
        return ""

    # take the first result (best match)
    return response.results[0].alternatives[0].transcript


def translate_text(text: str, target_language: str) -> str:
    client = translate.Client()
    result = client.translate(text, target_language=target_language)
    return result["translatedText"]


def synthesize_speech(text: str, language_code: str, output_path: str):
    client = texttospeech.TextToSpeechClient()

    input_text = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(
        language_code=language_code,
        ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL,
    )
    audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)

    response = client.synthesize_speech(
        input=input_text, voice=voice, audio_config=audio_config
    )

    with open(output_path, "wb") as out:
        out.write(response.audio_content)


def main():
    # Ensure credentials are configured
    if "GOOGLE_APPLICATION_CREDENTIALS" not in os.environ:
        raise SystemExit(
            "ERROR: Set the environment variable GOOGLE_APPLICATION_CREDENTIALS to your service account key JSON file."
        )

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = os.path.join(tmpdir, "speech.wav")
        out_mp3 = os.path.join(tmpdir, "translated.mp3")

        record_wav(wav_path, RECORD_SECONDS, SAMPLE_RATE)

        print("Transcribing...")
        detected_text = transcribe_google(wav_path, SOURCE_LANGUAGE)
        print("Detected text:", detected_text)

        if not detected_text:
            print("No speech detected. Try again.")
            return

        print("Translating...")
        translated = translate_text(detected_text, TARGET_LANGUAGE)
        print("Translated text:", translated)

        print("Synthesizing speech...")
        # language code for TTS should match the target language
        tts_lang_code = f"{TARGET_LANGUAGE}-{SOURCE_LANGUAGE.split('-')[-1]}" if "-" in SOURCE_LANGUAGE else TARGET_LANGUAGE
        # fallback for common settings
        tts_lang_code = "hi-IN" if TARGET_LANGUAGE == "hi" else "en-US"

        synthesize_speech(translated, tts_lang_code, out_mp3)

        print("Playing output...")
        if platform.system() == "Windows":
            winsound.PlaySound(out_mp3, winsound.SND_FILENAME)
        else:
            playsound(out_mp3)


if __name__ == "__main__":
    main()
