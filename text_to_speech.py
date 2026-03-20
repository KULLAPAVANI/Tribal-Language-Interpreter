from gtts import gTTS
from playsound import playsound

text = "नमस्ते आप कैसे हैं"

tts = gTTS(text=text, lang="hi")

tts.save("output.mp3")

print("Audio generated successfully")

playsound("output.mp3")