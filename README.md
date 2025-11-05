# Voice Transcription Desktop App

Offline voice-to-text transcription for macOS using OpenAI's Whisper.

## Features

- **Offline transcription** - No internet required after setup
- **Multiple model sizes** - From Tiny (40MB) to Large (3GB)
- **99+ languages** - Including Russian and English
- **GPU acceleration** - Uses Mac GPU for faster processing
- **Export options** - Copy to clipboard or save as TXT
- **Native Mac UI** - Clean, simple interface

## Installation

### Quick Start (Using Makefile)

```bash
cd trans_voice_desktop

# Install everything (including ffmpeg)
make install

# Run the app
make run
```

That's it! The Makefile handles all dependencies automatically.

### Manual Installation

If you prefer manual setup:

1. **Install ffmpeg**:
```bash
brew install ffmpeg
```

2. **Setup virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

3. **Run**:
```bash
python transcribe_app.py
```

### How to use:

1. Click "Choose Audio File" and select your audio/video file
2. Select model size (Small recommended for best balance)
3. Choose language or use auto-detect
4. Click "Start Transcription"
5. Wait for processing (first run downloads the model)
6. Copy result or save to file

## Model Sizes

| Model  | Size   | Speed      | Accuracy | Best For              |
|--------|--------|------------|----------|-----------------------|
| Tiny   | ~40MB  | Very Fast  | Low      | Quick drafts          |
| Base   | ~75MB  | Fast       | Good     | English, quick tasks  |
| Small  | ~150MB | Medium     | Good     | **Recommended**       |
| Medium | ~1.5GB | Slow       | High     | Important transcripts |
| Large  | ~3GB   | Very Slow  | Highest  | Maximum accuracy      |

**Recommendation**: Use "Small" for best balance of speed and accuracy.

## Performance

- **First run**: Downloads model (takes a few minutes)
- **Subsequent runs**: Model is cached, starts immediately
- **GPU acceleration**: Automatically uses Mac GPU if available
- **Processing time**: ~1-3 minutes per 10 minutes of audio (Small model)

## Supported Formats

Audio: MP3, WAV, M4A, OGG, FLAC, AAC, WMA
Video: MP4, AVI, MKV (extracts audio)

## Building for Distribution

Create a standalone Mac app (.app bundle):

```bash
make build
```

Create a DMG installer for users:

```bash
make package
```

This creates `VoiceTranscription-1.0.dmg` that users can simply download, open, and drag to Applications folder.

### For Selling the App

1. Build the DMG: `make package`
2. The DMG in `dist/` folder is ready to distribute
3. Users just download and drag to Applications
4. No Python or dependencies needed on user's machine!

**Recommended platforms for selling:**
- Gumroad (easiest)
- Your own website with Stripe/Paddle
- Lemonsqueezy
- Direct sales

## License

Uses OpenAI's Whisper model (MIT License)

## Troubleshooting

**"No module named 'whisper'"**
- Make sure you activated the virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

**"ffmpeg not found"**
- Install ffmpeg: `brew install ffmpeg`

**Model download fails**
- Check internet connection (only needed for first run)
- Try a smaller model first

**Slow transcription**
- Use a smaller model (Tiny or Base)
- Close other applications
- Ensure GPU acceleration is working
