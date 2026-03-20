from transformers import MarianMTModel, MarianTokenizer

print("Loading translation model...")

model_name = "Helsinki-NLP/opus-mt-en-hi"

tokenizer = MarianTokenizer.from_pretrained(model_name)
model = MarianMTModel.from_pretrained(model_name)

text = "Hello how are you"

inputs = tokenizer(text, return_tensors="pt")

translated = model.generate(**inputs)

result = tokenizer.decode(translated[0], skip_special_tokens=True)

print("Original Text:", text)
print("Hindi Translation:", result)