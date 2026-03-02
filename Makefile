.PHONY: install run rerun run-menubar rerun-menubar clean build package help

# Default Python (use 3.12 for better compatibility)
PYTHON := python3.12
VENV := venv
BIN := $(VENV)/bin

help:
	@echo "Voice Transcription Desktop App - Makefile Commands"
	@echo ""
	@echo "Setup (first time):"
	@echo "  make install        - Install all dependencies and setup environment"
	@echo ""
	@echo "Usage:"
	@echo "  make run            - Run the GUI application"
	@echo "  make rerun          - Kill running GUI app and restart"
	@echo "  make run-menubar    - Run the menu bar app (global hotkey: Option+→)"
	@echo "  make rerun-menubar  - Kill running menu bar app and restart"
	@echo ""
	@echo "Distribution:"
	@echo "  make build-app      - Build Voice Transcription.app with PyInstaller"
	@echo "  make reinstall-app  - Rebuild and launch Voice Transcription.app"
	@echo "  make build          - Build standalone Mac app with py2app (legacy)"
	@echo "  make package        - Create distributable DMG file"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean          - Remove virtual environment and build files"
	@echo ""

# Check if ffmpeg is installed
check-ffmpeg:
	@command -v ffmpeg >/dev/null 2>&1 || { \
		echo "❌ ffmpeg is not installed!"; \
		echo ""; \
		echo "Installing ffmpeg..."; \
		brew install ffmpeg || { \
			echo ""; \
			echo "⚠️  Please install Homebrew first:"; \
			echo "   /bin/bash -c \"\$$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""; \
			echo ""; \
			echo "Then run 'make install' again"; \
			exit 1; \
		}; \
	}
	@echo "✅ ffmpeg is installed"

# Check if portaudio is installed (required for PyAudio)
check-portaudio:
	@brew list portaudio >/dev/null 2>&1 || { \
		echo "❌ portaudio is not installed!"; \
		echo ""; \
		echo "Installing portaudio (required for microphone recording)..."; \
		brew install portaudio || { \
			echo ""; \
			echo "⚠️  Please install Homebrew first:"; \
			echo "   /bin/bash -c \"\$$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""; \
			echo ""; \
			echo "Then run 'make install' again"; \
			exit 1; \
		}; \
	}
	@echo "✅ portaudio is installed"

# Create virtual environment and install dependencies
install: check-ffmpeg check-portaudio
	@echo "🔧 Setting up Voice Transcription App..."
	@echo ""
	@if [ -d "$(VENV)" ]; then \
		echo "⚠️  Virtual environment already exists. Removing..."; \
		rm -rf $(VENV); \
	fi
	@echo "📦 Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "📥 Installing dependencies..."
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements.txt
	@echo ""
	@echo "✅ Installation complete!"
	@echo ""
	@echo "Run the app with: make run"
	@echo ""

# Run the application
run:
	@if [ ! -d "$(VENV)" ]; then \
		echo "❌ Virtual environment not found!"; \
		echo "Run 'make install' first"; \
		exit 1; \
	fi
	@echo "🚀 Starting Voice Transcription App..."
	@echo ""
	$(BIN)/python transcribe_app.py

# Kill and restart the application
rerun:
	@echo "🔄 Restarting Voice Transcription App..."
	@echo ""
	@echo "🛑 Killing running instances..."
	@pkill -f "transcribe_app.py" || true
	@sleep 1
	@echo ""
	@$(MAKE) run

# Run the menu bar application
run-menubar:
	@if [ ! -d "$(VENV)" ]; then \
		echo "❌ Virtual environment not found!"; \
		echo "Run 'make install' first"; \
		exit 1; \
	fi
	@echo "🚀 Starting Voice Transcription Menu Bar App..."
	@echo ""
	@echo "Press Option+→ to start/stop recording (or use menu)"
	@echo ""
	$(BIN)/python menubar_transcribe.py

# Kill and restart the menu bar application
rerun-menubar:
	@echo "🔄 Restarting Voice Transcription Menu Bar App..."
	@echo ""
	@echo "🛑 Killing running instances..."
	@pkill -f "menubar_transcribe.py" || true
	@sleep 1
	@echo ""
	@$(MAKE) run-menubar

# Build .app bundle with PyInstaller
build-app:
	@if [ ! -d "$(VENV)" ]; then \
		echo "❌ Virtual environment not found!"; \
		echo "Run 'make install' first"; \
		exit 1; \
	fi
	@echo "🔨 Building Voice Transcription.app bundle..."
	@echo ""
	@$(BIN)/pip install -q pyinstaller
	@rm -rf "dist/Voice Transcription.app" build "Voice Transcription.spec"
	@$(BIN)/pyinstaller --name="Voice Transcription" \
		--windowed \
		--onedir \
		--icon=mic_icon.png \
		--add-data="mic_icon.png:." \
		--hidden-import=rumps \
		--hidden-import=AppKit \
		--hidden-import=Foundation \
		--osx-bundle-identifier=com.voicetranscription.menubar \
		menubar_transcribe.py \
		--noconfirm
	@echo ""
	@echo "🔏 Signing app bundle with entitlements..."
	@codesign --force --deep --sign - \
		--entitlements entitlements.plist \
		--options runtime \
		"dist/Voice Transcription.app"
	@echo ""
	@echo "✅ App bundle built and signed successfully!"
	@echo "📦 Location: dist/Voice Transcription.app"
	@echo ""

# Reinstall .app bundle (rebuild and launch)
reinstall-app:
	@echo "🔄 Reinstalling Voice Transcription.app..."
	@echo ""
	@pkill -f "Voice Transcription" || true
	@sleep 1
	@$(MAKE) build-app
	@echo "🚀 Launching Voice Transcription.app..."
	@open "dist/Voice Transcription.app"
	@echo ""
	@echo "✅ App reinstalled and launched!"

# Build standalone Mac app
build:
	@if [ ! -d "$(VENV)" ]; then \
		echo "❌ Virtual environment not found!"; \
		echo "Run 'make install' first"; \
		exit 1; \
	fi
	@echo "🔨 Building Mac application..."
	$(BIN)/pip install py2app
	$(BIN)/python setup.py py2app
	@echo ""
	@echo "✅ App built successfully!"
	@echo "📦 Location: dist/Voice Transcription.app"
	@echo ""
	@echo "To create a DMG for distribution, run: make package"
	@echo ""

# Create DMG package
package: build
	@echo "📦 Creating DMG package..."
	@if [ ! -d "dist/Voice Transcription.app" ]; then \
		echo "❌ App not found. Run 'make build' first"; \
		exit 1; \
	fi
	@mkdir -p dist/dmg
	@cp -r "dist/Voice Transcription.app" dist/dmg/
	@hdiutil create -volname "Voice Transcription" \
		-srcfolder dist/dmg \
		-ov -format UDZO \
		"dist/VoiceTranscription-1.0.dmg"
	@rm -rf dist/dmg
	@echo ""
	@echo "✅ DMG created successfully!"
	@echo "📦 Location: dist/VoiceTranscription-1.0.dmg"
	@echo ""
	@echo "This DMG can be distributed to users!"
	@echo ""

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	rm -rf $(VENV)
	rm -rf build
	rm -rf dist
	rm -rf *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✅ Cleanup complete!"
	@echo ""
