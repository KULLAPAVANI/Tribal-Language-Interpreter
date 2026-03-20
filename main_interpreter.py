import whisper
from transformers import MBartForConditionalGeneration, MBart50TokenizerFast
from gtts import gTTS
from playsound import playsound

print("Loading Whisper model...")
whisper_model = whisper.load_model("base")

print("Loading Translation model...")
model_name = "facebook/mbart-large-50-many-to-many-mmt"
tokenizer = MBart50TokenizerFast.from_pretrained(model_name)
translation_model = MBartForConditionalGeneration.from_pretrained(model_name)

print("Processing speech...")

# Step 1: Speech to Text
result = whisper_model.transcribe("speech.wav")
detected_text = result["text"]

print("Detected Text:", detected_text)

# Step 2: Translation
tokenizer.src_lang = "en_XX"

encoded = tokenizer(detected_text, return_tensors="pt")

generated_tokens = translation_model.generate(
    **encoded,
    forced_bos_token_id=tokenizer.lang_code_to_id["hi_IN"]
)

translated_text = tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]

print("Translated Text:", translated_text)

# Step 3: Text to Speech
tts = gTTS(text=translated_text, lang="hi")
tts.save("translated_audio.mp3")

print("Playing translated speech...")

playsound("translated_audio.mp3")