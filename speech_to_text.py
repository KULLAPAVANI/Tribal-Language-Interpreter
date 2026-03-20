import whisper

print("Loading Whisper model...")

model = whisper.load_model("small")

print("Transcribing audio...")

result = model.transcribe("speech.wav")

print("Detected Text:")
print(result["text"])