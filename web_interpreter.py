"""Web-based Real-Time Tribal Language Interpreter.

Run:
  python web_interpreter.py

Then open http://localhost:5000 in your browser.

Features:
  - Record audio from browser.
  - Transcribe with Whisper.
  - Translate with Google Translate (supports tribal languages) to Hindi or English.
  - Play translated audio.
"""

import os
import tempfile
import base64

from flask import Flask, request, jsonify, send_file, render_template_string
import whisper
from gtts import gTTS
import sounddevice as sd
from scipy.io.wavfile import write
import requests
import platform

app = Flask(__name__)

# Load Whisper model once
print("Loading Whisper model...")
whisper_model = whisper.load_model("small")

# HTML template with JavaScript for recording
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Tribal Language Interpreter</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-align: center;
            padding: 50px;
            margin: 0;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        .container {
            background: rgba(255, 255, 255, 0.1);
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(10px);
            max-width: 600px;
            width: 100%;
        }
        h1 {
            margin-bottom: 10px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
        }
        p {
            font-size: 1.2em;
            margin-bottom: 30px;
            opacity: 0.9;
        }
        button {
            font-size: 18px;
            padding: 15px 30px;
            margin: 10px;
            border: none;
            border-radius: 50px;
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }
        #recordBtn {
            background: #4CAF50;
            color: white;
        }
        #recordBtn:hover {
            background: #45a049;
            transform: translateY(-2px);
        }
        #stopBtn {
            background: #f44336;
            color: white;
        }
        #stopBtn:hover {
            background: #da190b;
            transform: translateY(-2px);
        }
        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        #status {
            margin-top: 30px;
            font-size: 1.2em;
            font-weight: bold;
            min-height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: black;
        }
        #audioPlayer {
            margin-top: 20px;
            width: 100%;
            max-width: 300px;
        }
        .icon {
            margin-right: 10px;
        }
        .pulse {
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        .recording {
            color: #ffeb3b;
        }
        .processing {
            color: #2196F3;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1><i class="fas fa-microphone icon"></i>Real-Time Tribal Language Interpreter</h1>
        <p>Govt. Panchayat Meeting Support</p>
        <label for="inputLanguageSelect" style="font-size: 1.1em; margin-bottom: 10px; display: block;">Select Input Language:</label>
        <select id="inputLanguageSelect" style="font-size: 16px; padding: 10px; border-radius: 10px; margin-bottom: 10px; width: 200px;">
            <option value="auto">Auto-detect (Recommended)</option>
            <option value="brx">Bodo (uses auto-detect)</option>
            <option value="sat">Santali (uses auto-detect)</option>
            <option value="lus">Mizo (uses auto-detect)</option>
        </select>
        <small style="font-size: 0.9em; opacity: 0.8; display: block; margin-bottom: 20px;">
            Note: Tribal languages use auto-detection as they're not directly supported
        </small>
        <label for="languageSelect" style="font-size: 1.1em; margin-bottom: 10px; display: block;">Select Output Language:</label>
        <select id="languageSelect" style="font-size: 16px; padding: 10px; border-radius: 10px; margin-bottom: 20px; width: 200px;">
            <option value="hi">Hindi</option>
            <option value="en">English</option>
        </select>
        <button id="recordBtn"><i class="fas fa-play icon"></i>Start Recording</button>
        <button id="stopBtn" disabled><i class="fas fa-stop icon"></i>Stop Recording</button>
        <div id="status"></div>
        <audio id="audioPlayer" controls style="display:none;"></audio>
    </div>

    <script>
        let mediaRecorder;
        let audioChunks = [];

        document.getElementById('recordBtn').onclick = async () => {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];

            mediaRecorder.ondataavailable = event => {
                audioChunks.push(event.data);
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                const formData = new FormData();
                formData.append('audio', audioBlob, 'recording.wav');
                const selectedLanguage = document.getElementById('languageSelect').value;
                formData.append('language', selectedLanguage);
                const inputLanguage = document.getElementById('inputLanguageSelect').value;
                formData.append('input_language', inputLanguage);

                document.getElementById('status').innerHTML = '<i class="fas fa-cog fa-spin icon"></i>Processing...';
                document.getElementById('status').className = 'processing';

                try {
                    const response = await fetch('/process', {
                        method: 'POST',
                        body: formData
                    });
                    const result = await response.json();
                    document.getElementById('status').innerHTML = '<i class="fas fa-check icon"></i>Transcribed: ' + result.detected_text + '<br>Translated: ' + result.translated_text;
                    document.getElementById('audioPlayer').src = result.audio_data;
                    document.getElementById('audioPlayer').style.display = 'block';
                    document.getElementById('audioPlayer').play();
                } catch (error) {
                    document.getElementById('status').innerHTML = '<i class="fas fa-exclamation-triangle icon"></i>Error: ' + error.message;
                }
            };

            mediaRecorder.start();
            document.getElementById('recordBtn').disabled = true;
            document.getElementById('stopBtn').disabled = false;
            document.getElementById('status').innerHTML = '<i class="fas fa-circle pulse icon recording"></i>Recording...';
            document.getElementById('status').className = 'recording';
        };

        document.getElementById('stopBtn').onclick = () => {
            mediaRecorder.stop();
            document.getElementById('recordBtn').disabled = false;
            document.getElementById('stopBtn').disabled = true;
        };
    </script>
</body>
</html>
"""

def translate_text_google(text: str, target_language: str, source_language: str = 'auto') -> str:
    """Translate text using unofficial Google Translate API."""
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": source_language,
        "tl": target_language,
        "dt": "t",
        "q": text,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    result = response.json()
    return result[0][0][0] if result[0] else text

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/process', methods=['POST'])
def process_audio():
    try:
        # Clear debug log for fresh run
        with open('debug.log', 'w', encoding='utf-8') as f:
            f.write('New process started\n')
        
        audio_file = request.files.get('audio')
        if not audio_file:
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write('ERROR: No audio file received\n')
            return jsonify({'error': 'No audio file received'})
        
        target_language = request.form.get('language', 'hi')
        input_language = request.form.get('input_language', 'auto')
        
        with open('debug.log', 'a', encoding='utf-8') as f:
            f.write(f'Input lang: {input_language}, Target: {target_language}\n')
            f.write(f'Audio file size: {len(audio_file.read())} bytes\n')
        
        # Reset file pointer
        audio_file.seek(0)
        
        with tempfile.TemporaryDirectory() as tmpdir:
            wav_path = os.path.join(tmpdir, 'input.wav')
            audio_file.save(wav_path)
            
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write(f'Saved audio to {wav_path}\n')
                f.write(f'File exists: {os.path.exists(wav_path)}\n')
                f.write(f'File size: {os.path.getsize(wav_path)} bytes\n')

            # Transcribe with better error handling
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write('Starting transcription...\n')
            
            try:
                lang = None  # Always use auto-detection for tribal languages
                result = whisper_model.transcribe(wav_path, language=lang)
                detected_text = result.get("text", "")
                detected_language = result.get("language", "unknown")
            except Exception as whisper_error:
                with open('debug.log', 'a', encoding='utf-8') as f:
                    f.write(f'Whisper failed: {whisper_error}\n')
                    f.write('Using fallback transcription...\n')
                
                # Fallback: Try to force English transcription
                try:
                    result = whisper_model.transcribe(wav_path, language="en")
                    detected_text = result.get("text", "")
                    detected_language = "en"
                except:
                    detected_text = ""
                    detected_language = "unknown"
            
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write(f'Detected language: {detected_language}, Text: "{detected_text}"\n')

            if not detected_text.strip():
                with open('debug.log', 'a', encoding='utf-8') as f:
                    f.write('ERROR: No speech detected or empty transcription\n')
                return jsonify({'error': 'No speech detected'})

            # Translate to selected language
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write(f'Starting translation from "{detected_text}" to {target_language}\n')
            
            try:
                # For tribal languages, we need to force translation even if Whisper detected as English
                # Map tribal language codes to their actual language codes for Google Translate
                tribal_language_map = {
                    'sat': 'sa',  # Santali -> Sanskrit (closest supported)
                    'brx': 'bn',  # Bodo -> Bengali (linguistically similar)
                    'lus': 'en'   # Mizo -> English (commonly used)
                }
                
                # Common tribal words with their meanings for better translation
                tribal_word_meanings = {
                    'sat': {  # Santali
                        'baba': 'father', 'sabaykhor': 'thank you', 'namaskar': 'hello', 
                        'aam': 'mango', 'pani': 'water', 'ghar': 'house'
                    },
                    'brx': {  # Bodo
                        'baba': 'father', 'sabaykhor': 'thank you', 'namaskar': 'hello',
                        'aam': 'mango', 'pani': 'water', 'ghar': 'house'
                    },
                    'lus': {  # Mizo
                        'papa': 'father', 'kalpahna': 'thank you', 'hello': 'hello',
                        'thum': 'mango', 'ni': 'water', 'inn': 'house'
                    }
                }
                
                # Determine source language for translation
                if input_language in tribal_language_map:
                    # User selected tribal language - always use tribal language mapping
                    source_lang = tribal_language_map[input_language]
                    with open('debug.log', 'a', encoding='utf-8') as f:
                        f.write(f'Using tribal language mapping: {input_language} -> {source_lang}\n')
                    
                    # Check if detected text is a known tribal word and provide direct translation
                    detected_text_clean = detected_text.strip().lower()
                    with open('debug.log', 'a', encoding='utf-8') as f:
                        f.write(f'Looking for word: "{detected_text_clean}" in {input_language}\n')
                    
                    # Direct word mapping for quick translation
                    direct_translations = {
                        'sat': {  # Santali
                            'johar': 'hello', 'जोहार': 'hello',
                            'baba': 'father', 'बाबा': 'father', 
                            'sabaykhor': 'thank you',
                            'namaskar': 'hello', 'नमस्ते': 'hello'
                        },
                        'brx': {  # Bodo
                            'sabaykhor': 'thank you',
                            'baba': 'father',
                            'namaskar': 'hello'
                        },
                        'lus': {  # Mizo
                            'kalpahna': 'thank you',
                            'papa': 'father',
                            'hello': 'hello'
                        }
                    }
                    
                    # Check for direct translation
                    if input_language in direct_translations and detected_text_clean in direct_translations[input_language]:
                        english_meaning = direct_translations[input_language][detected_text_clean]
                        with open('debug.log', 'a', encoding='utf-8') as f:
                            f.write(f'Found direct translation: "{detected_text_clean}" -> "{english_meaning}"\n')
                        
                        # Translate to target language
                        if target_language == 'hi':
                            hindi_meanings = {
                                'hello': 'नमस्ते', 'father': 'पिता', 'thank you': 'धन्यवाद'
                            }
                            translated = hindi_meanings.get(english_meaning, english_meaning)
                        elif target_language == 'en':
                            translated = english_meaning
                        else:
                            translated = translate_text_google(english_meaning, target_language, 'en')
                    else:
                        # Word not found - try direct translation
                        with open('debug.log', 'a', encoding='utf-8') as f:
                            f.write(f'Word not found, trying direct translation\n')
                        translated = translate_text_google(detected_text, target_language, source_lang)
                else:
                    # Use detected language for non-tribal languages
                    source_lang = detected_language
                    if source_lang != target_language:
                        translated = translate_text_google(detected_text, target_language, source_lang)
                    else:
                        translated = detected_text
                        with open('debug.log', 'a', encoding='utf-8') as f:
                            f.write(f'No translation needed (same language)\n')
                        
            except Exception as e:
                with open('debug.log', 'a', encoding='utf-8') as f:
                    f.write(f'Translation error: {e}\n')
                translated = detected_text

            # Generate TTS audio file
            out_path = 'static/output.mp3'
            os.makedirs('static', exist_ok=True)
            tts = gTTS(text=translated, lang=target_language)
            tts.save(out_path)

            # Return audio as base64
            with open(out_path, 'rb') as f_audio:
                audio_bytes = f_audio.read()
            audio_b64 = base64.b64encode(audio_bytes).decode('utf-8')
            audio_data_uri = f"data:audio/mp3;base64,{audio_b64}"

            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write('Process completed successfully\n')

            return jsonify({
                'translated_text': translated,
                'detected_text': detected_text,
                'audio_data': audio_data_uri
            })
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        try:
            with open('debug.log', 'a', encoding='utf-8') as f:
                f.write(f'CRITICAL ERROR: {e}\n')
                f.write(f'Traceback: {error_details}\n')
        except:
            pass  # If even debug logging fails, just continue
        return jsonify({'error': str(e)})

@app.route('/audio')
def get_audio():
    return send_file('static/output.mp3', mimetype='audio/mpeg')

if __name__ == '__main__':
    app.run(debug=True)
