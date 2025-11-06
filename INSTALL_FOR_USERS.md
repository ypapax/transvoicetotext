# Voice Transcription - Installation Guide

## For End Users (Simple Installation)

### Option 1: Download Pre-Built App (Easiest) ⭐

1. Download `VoiceTranscription-1.0.dmg`
2. Double-click the DMG file
3. Drag "Voice Transcription" to your Applications folder
4. Launch from Applications
5. Done! 🎉

**Note:** First launch may take a moment as macOS verifies the app.

### Option 2: From Source (For Developers)

If you're comfortable with Terminal:

```bash
# 1. Navigate to the app folder
cd trans_voice_desktop

# 2. Run installation
make install

# 3. Run the app
make run
```

## System Requirements

- macOS 10.15 (Catalina) or later
- 4GB RAM minimum (8GB+ recommended for larger models)
- 500MB - 4GB free disk space (depending on model choice)
- Internet connection for first-time model download

## First Run

The first time you select a model size:
- The app will download the AI model (one-time)
- Download size depends on model:
  - Tiny: ~40MB
  - Base: ~75MB
  - Small: ~150MB (recommended)
  - Medium: ~1.5GB
  - Large: ~3GB

After download, the app works **completely offline**.

## Troubleshooting

### "App is damaged and can't be opened"

This happens because the app isn't signed. To fix:

1. Right-click the app → Open
2. Click "Open" in the dialog
3. The app will now work normally

Or use Terminal:
```bash
xattr -cr "/Applications/Voice Transcription.app"
```

### "ffmpeg not found"

Install Homebrew and ffmpeg:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install ffmpeg
```

### Slow Performance

- Try a smaller model (Tiny or Base)
- Close other applications
- Ensure you have enough free RAM

## Support

For issues or questions, [open an issue](https://github.com/ypapax/transvoicetotext/issues) on GitHub.
