# TransVoiceToText 🎤

**Fast, private, offline voice-to-text transcription for Mac**

TransVoiceToText uses OpenAI's Whisper AI to transcribe audio files completely offline. Your audio never leaves your computer - no cloud uploads, no subscriptions, no privacy concerns.

## ✨ Features

- 🔒 **100% Private & Offline** - All processing happens on your Mac. Zero cloud uploads.
- ⚡ **25% Faster** - Smart silence detection skips quiet parts for faster transcription
- 🎯 **Real-time Display** - See transcription appear as it processes, no waiting
- 📊 **Smart History** - Track all transcriptions with statistics and search
- 🌍 **50+ Languages** - Auto-detect or choose: English, Spanish, French, German, Chinese, Japanese, Arabic, Russian, and 40+ more
- 💰 **Free & Open Source** - No subscriptions, no hidden costs, MIT license
- 📈 **Intelligent Progress** - Accurate time estimates based on your transcription history
- 💾 **Flexible Export** - Save partial or complete transcriptions anytime
- 🎨 **Native Mac UI** - Clean, intuitive interface that feels at home on macOS

## 📥 Installation

### Requirements

- macOS (10.15 or later)
- Python 3.12
- FFmpeg

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/transvoicetotext
cd transvoicetotext

# Install (automatically sets up virtualenv and dependencies)
make install

# Run
make run
```

That's it! The Makefile handles everything automatically.

### Manual Installation

If you prefer manual setup:

1. **Install FFmpeg**:
```bash
brew install ffmpeg
```

2. **Install Python 3.12** (if needed):
```bash
brew install python@3.12
```

3. **Clone and run**:
```bash
git clone https://github.com/yourusername/transvoicetotext
cd transvoicetotext
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python transcribe_app.py
```

## 🚀 Usage

1. **Select Audio File** - Choose any audio/video file (MP3, WAV, M4A, MP4, AVI, MKV, etc.)
2. **Choose Settings**:
   - **Model Size**: Base (fast), Small (balanced), Medium (accurate), Large (best quality)
   - **Language**: Auto-detect or search from 50+ languages
   - **Skip Silence**: Enable for 25% faster processing (recommended)
3. **Transcribe** - Click transcribe and watch results appear in real-time
4. **Save or Copy** - Export to text file or copy to clipboard anytime

### First Run
The first time you transcribe with a model, it will download (~75MB-3GB depending on model). Subsequent runs start instantly.

## 📊 Model Comparison

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| Base | 75MB | ⚡⚡⚡ Fast | Good | Quick transcriptions |
| Small | 150MB | ⚡⚡ Medium | Better | Balanced use |
| Medium | 1.5GB | ⚡ Slower | **Excellent** | **Recommended** |
| Large | 3GB | 🐌 Slow | Best | Critical accuracy |

**Recommendation**: Start with **Medium** for best quality-to-speed ratio. A 2-hour audio file takes ~40-45 minutes with silence detection enabled.

## 🆚 Comparison with Cloud Services

| Feature | TransVoiceToText | Transcribe.ai | Otter.ai | Rev.ai |
|---------|------------------|---------------|----------|---------|
| **Price** | Free | $20+/month | $17/month | $0.25/min |
| **Privacy** | 100% offline | Cloud | Cloud | Cloud |
| **Speed** | Instant start | Upload time | Upload time | Upload time |
| **Internet** | Not required | Required | Required | Required |
| **Data Limit** | Unlimited | Limited | Limited | Pay per min |
| **Quality** | Excellent | Excellent | Good | Excellent |
| **Languages** | 50+ | 50+ | 30+ | 10+ |

**Winner**: TransVoiceToText for privacy, cost, and offline use!

## 🔧 Advanced Features

### Real-time Transcription Display
- Text appears segment-by-segment as processing happens
- Live word count and character statistics
- No waiting 40+ minutes to see any results
- Save partial transcriptions while processing

### Intelligent Progress Tracking
- Learns from your transcription history
- Provides accurate time estimates per model
- Shows percentage and remaining time
- Animated progress during audio analysis phase

### Transcription History
- Automatic history of all transcriptions
- Statistics: duration, time taken, word count, model used
- Search and review past transcriptions
- One-click re-save or copy from history

### Smart Features
- Remembers last selected file between sessions
- Persistent settings (model, language, preferences)
- Searchable language dropdown with autocomplete
- Auto-scroll to show latest transcribed text

## 🌍 Supported Languages

**50+ languages** with auto-detection:

Afrikaans, Arabic, Armenian, Azerbaijani, Belarusian, Bosnian, Bulgarian, Catalan, Chinese, Croatian, Czech, Danish, Dutch, **English**, Estonian, Finnish, **French**, Galician, **German**, Greek, Hebrew, Hindi, Hungarian, Icelandic, Indonesian, Italian, **Japanese**, Kannada, Kazakh, **Korean**, Latvian, Lithuanian, Macedonian, Malay, Marathi, Maori, Nepali, Norwegian, Persian, Polish, **Portuguese**, Romanian, **Russian**, Serbian, Slovak, Slovenian, **Spanish**, Swahili, Swedish, Tagalog, Tamil, Thai, Turkish, Ukrainian, Urdu, Vietnamese, Welsh

**Type to search** - the language dropdown filters as you type!

## 💡 Use Cases

- 📝 **Journalists** - Transcribe interviews offline, maintain source privacy
- 🎙️ **Podcasters** - Generate transcripts for show notes and SEO
- 🎓 **Researchers** - Transcribe focus groups and interviews securely
- ⚖️ **Legal** - Transcribe depositions and hearings with complete privacy
- 🌐 **Content Creators** - Generate subtitles for videos
- 📚 **Students** - Transcribe lectures and study materials
- 💼 **Business** - Meeting notes and call transcriptions

## 🛠️ Development

```bash
# Install dependencies
make install

# Run the app
make run

# Clean build files
make clean
```

## ❓ FAQ

**Q: How accurate is TransVoiceToText?**
A: Using the Medium model, accuracy is comparable to commercial services like Transcribe.ai (95%+ for clear audio).

**Q: How long does transcription take?**
A: Roughly 30-50% of audio duration with silence detection. A 2-hour file takes ~40-45 minutes with Medium model.

**Q: Does it work offline?**
A: Yes! Once models are downloaded, TransVoiceToText works completely offline. No internet required.

**Q: What audio/video formats are supported?**
A: MP3, WAV, M4A, OGG, FLAC, AAC, WMA, MP4, AVI, MKV, and more.

**Q: How much disk space do I need?**
A: Models range from 75MB (Base) to 3GB (Large). Choose based on your quality needs.

**Q: Can I use this commercially?**
A: Yes! MIT license allows commercial use.

**Q: Is this better than cloud services?**
A: For privacy, cost, and offline use: absolutely. Quality is comparable to paid services.

## 📄 License

MIT License - see LICENSE file for details

Free for personal and commercial use!

## 🤝 Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## 🙏 Credits

- Built with [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- Powered by [OpenAI Whisper](https://github.com/openai/whisper)
- Uses [CTranslate2](https://github.com/OpenNMT/CTranslate2) for speed optimization

## 📧 Support

Having issues? [Open an issue](https://github.com/yourusername/transvoicetotext/issues) on GitHub.

---

**Made with ❤️ for privacy-conscious transcription**

⭐ **Star this repo if you find it useful!**
