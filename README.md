# Real-Time Tribal Language Interpreter

A web-based application that provides real-time translation between tribal languages (Santali, Bodo, Mizo) and widely spoken languages (Hindi, English). This tool is designed to support government panchayat meetings and cross-cultural communication in India.

## Features

- **Real-time Speech Recognition**: Records and transcribes speech from tribal languages
- **Multi-language Support**: 
  - Input: Santali, Bodo, Mizo (with auto-detection)
  - Output: Hindi, English
- **Audio Playback**: Converts translated text to speech for accessibility
- **Web Interface**: Simple, user-friendly browser-based interface
- **Direct Translation**: Custom word mappings for accurate tribal language translation

## Supported Languages

### Input Languages (Tribal)
- **Santali** (sat) - Uses auto-detection
- **Bodo** (brx) - Uses auto-detection  
- **Mizo** (lus) - Uses auto-detection

### Output Languages
- **Hindi** (hi)
- **English** (en)

## Known Words Supported

### Santali
- जोहार / Johar → Hello / नमस्ते
- बाबा / Baba → Father / पिता
- Sabaykhor → Thank you / धन्यवाद
- Namaskar / नमस्ते → Hello / नमस्ते

### Bodo
- Sabaykhor → Thank you / धन्यवाद
- Baba → Father / पिता
- Namaskar → Hello / नमस्ते

### Mizo
- Kalpahna → Thank you / धन्यवाद
- Papa → Father / पिता
- Hello → Hello / नमस्ते

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or download the project**
   ```bash
   cd tribal-language-interpreter
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install required packages**
   ```bash
   pip install flask whisper gtts requests sounddevice scipy
   ```

4. **Run the application**
   ```bash
   python web_interpreter.py
   ```

5. **Open in browser**
   Navigate to http://localhost:5000

## Usage

1. **Select Input Language**: Choose Santali, Bodo, or Mizo from the dropdown
2. **Select Output Language**: Choose Hindi or English
3. **Start Recording**: Click "Start Recording" button
4. **Speak**: Say a word or phrase in the selected tribal language
5. **Stop Recording**: Click "Stop Recording" when finished
6. **View Results**: See transcribed text and translation
7. **Listen**: Audio playback of the translation will start automatically

## Technical Architecture

### Components

1. **Frontend**: HTML5 with JavaScript for audio recording
2. **Backend**: Flask web server
3. **Speech Recognition**: OpenAI Whisper model
4. **Translation**: 
   - Google Translate API for general translation
   - Custom word mappings for tribal languages
5. **Text-to-Speech**: Google Text-to-Speech (gTTS)

### Key Files

- `web_interpreter.py` - Main web application
- `main_interpreter.py` - Command-line version
- `local_interpreter.py` - Local processing version
- `gcp_interpreter.py` - Google Cloud Platform version
- `debug.log` - Debug information for troubleshooting

## How It Works

1. **Audio Capture**: Browser records audio via WebRTC MediaRecorder API
2. **Speech-to-Text**: Whisper transcribes audio (uses auto-detection for tribal languages)
3. **Language Detection**: System identifies tribal language based on user selection
4. **Translation**: 
   - Checks custom word dictionary for known tribal words
   - Falls back to Google Translate for unknown words
5. **Text-to-Speech**: Converts translated text to audio
6. **Audio Playback**: Returns audio as base64 for browser playback

## Limitations

- **Whisper Support**: Whisper doesn't natively support Santali, Bodo, or Mizo
- **Auto-detection**: Uses auto-detection which may not always be accurate
- **Word Database**: Limited to pre-defined word mappings
- **Internet Required**: Requires internet connection for Google Translate

## Troubleshooting

### Common Issues

1. **"undefined" Results**
   - Check debug.log file for error details
   - Ensure microphone permissions are granted
   - Verify internet connection

2. **Translation Not Working**
   - Verify target language selection (Hindi/English)
   - Check if word is in supported dictionary
   - Review debug.log for translation errors

3. **Audio Not Playing**
   - Check browser audio permissions
   - Ensure audio file was generated (check static/output.mp3)

### Debug Information

The application creates a `debug.log` file with detailed information about:
- Audio processing steps
- Language detection results
- Translation process
- Error messages

## Development

### Adding New Words

To add new tribal word translations, modify the `direct_translations` dictionary in `web_interpreter.py`:

```python
direct_translations = {
    'sat': {  # Santali
        'new_word': 'english_meaning',
        # Add more words...
    },
    # Add other languages...
}
```

### Adding New Languages

1. Add language code to tribal_language_map
2. Add word translations to direct_translations
3. Update HTML dropdown options
4. Test with audio samples

## Dependencies

- **Flask**: Web framework
- **Whisper**: Speech recognition
- **gTTS**: Text-to-speech
- **Requests**: HTTP requests for Google Translate
- **SoundDevice**: Audio processing
- **SciPy**: Audio file handling

## License

This project is developed for government and educational purposes. Please ensure compliance with local regulations when deploying in production environments.

## Support

For issues and support:
1. Check the debug.log file for error details
2. Verify all dependencies are installed correctly
3. Ensure proper microphone and audio permissions

## Future Enhancements

- Expand tribal language word database
- Add more tribal languages
- Offline translation capabilities
- Mobile application support
- Real-time conversation mode
- Voice activity detection
- Better audio quality optimization
