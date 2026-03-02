#!/usr/bin/env python3
"""
Voice Transcription Menu Bar Application
Uses global hotkey (Cmd+Shift+R) to record and transcribe voice to text
Automatically inserts transcribed text at cursor position
"""

import setproctitle
setproctitle.setproctitle('Voice Transcription')

# Set up logging to file
import logging
from pathlib import Path
log_dir = Path.home() / 'Library' / 'Logs' / 'VoiceTranscription'
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / 'app.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

# Set app name before importing rumps
from AppKit import NSApplication
from Foundation import NSBundle, NSProcessInfo
import sys
import os

# Get the bundle and set name early
try:
    bundle = NSBundle.mainBundle()
    if bundle:
        info = bundle.localizedInfoDictionary() or bundle.infoDictionary()
        if info:
            info['CFBundleName'] = 'Voice Transcription'
            info['CFBundleDisplayName'] = 'Voice Transcription'
            info['CFBundleExecutable'] = 'Voice Transcription'
except:
    pass

import rumps
import threading
import time
import numpy as np
import pyaudio
import pyperclip
import pyautogui
from faster_whisper import WhisperModel
from pynput import keyboard
from license_manager import LicenseManager
from settings_manager import SettingsManager
from hotkey_settings_window import HotkeySettingsWindow


class VoiceTranscribeApp(rumps.App):
    def __init__(self):
        super(VoiceTranscribeApp, self).__init__("🎤", quit_button=None)

        # Set application dock icon
        self.set_app_icon("mic_icon.png")

        # Initialize license manager and record install date
        self.license_manager = LicenseManager()
        self.license_manager.record_install()  # Only records on first run

        # Initialize settings manager
        self.settings_manager = SettingsManager()

        # Model configuration - define early for menu display
        self.model_name = "medium"  # Using medium model for better quality
        # Other models available: "tiny", "small", "base", "large"

        # Get user's access level
        access_level = self.license_manager.get_access_level()
        status_msg = self.license_manager.get_status_message()

        # Get custom hotkey from settings
        hotkey_display = self.settings_manager.get_hotkey_display()

        self.status_item = rumps.MenuItem(f"Status: {status_msg}", callback=None)
        self.record_item = rumps.MenuItem("Start Recording", callback=self.toggle_recording_menu)
        self.hotkey_info = rumps.MenuItem(f"Hotkey: {hotkey_display}", callback=None)
        self.model_info = rumps.MenuItem(f"Model: {self.model_name}", callback=None)
        self.settings_item = rumps.MenuItem("Settings...", callback=self.show_settings)
        self.quit_item = rumps.MenuItem("Quit", callback=self.quit_app)

        self.menu = [
            self.status_item,
            None,
            self.record_item,
            self.hotkey_info,
            self.model_info,
            None,
            self.settings_item,
            None,
            self.quit_item
        ]

        self.is_recording = False
        self.recorded_audio_data = []
        self.recording_thread = None
        self.audio = None
        self.stream = None

        # Model configuration (model_name defined earlier)
        self.model = None
        self.device = "cpu"
        self.compute_type = "int8"

        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000

        self.hotkey_listener = None
        self.start_hotkey_listener()

        logging.info("Voice Transcribe Menu Bar App started")
        logging.info(f"Press {hotkey_display} to start/stop recording (or use menu)")

    def set_app_icon(self, icon_path):
        """Set the application dock icon and name"""
        try:
            from AppKit import NSApplication, NSImage
            from Foundation import NSBundle, NSProcessInfo
            import os

            ns_app = NSApplication.sharedApplication()

            # Set application icon
            if os.path.exists(icon_path):
                icon = NSImage.alloc().initWithContentsOfFile_(icon_path)
                if icon:
                    ns_app.setApplicationIconImage_(icon)
                    logging.info(f"✅ Application icon set")
                else:
                    logging.warning(f"⚠️ Failed to load icon")
            else:
                logging.warning(f"⚠️ Icon file not found: {icon_path}")

            # Try multiple methods to set application name
            app_name = 'Voice Transcription'

            # Method 1: Set process name
            try:
                proc_info = NSProcessInfo.processInfo()
                proc_info.setProcessName_(app_name)
                logging.info(f"✅ Process name set to: {app_name}")
            except Exception as e:
                logging.warning(f"⚠️ Could not set process name: {e}")

            # Method 2: Set bundle info
            try:
                bundle = NSBundle.mainBundle()
                if bundle:
                    info = bundle.localizedInfoDictionary() or bundle.infoDictionary()
                    if info:
                        info['CFBundleName'] = app_name
                        info['CFBundleDisplayName'] = app_name
            except Exception as e:
                logging.warning(f"⚠️ Could not set bundle name: {e}")

        except Exception as e:
            logging.warning(f"⚠️ Could not set application icon/name: {e}")

    def start_hotkey_listener(self):
        def on_activate():
            self.toggle_recording()

        def for_canonical(f):
            return lambda k: f(self.hotkey_listener.canonical(k))

        # Get custom hotkey from settings
        hotkey_string = self.settings_manager.get_hotkey()

        hotkey = keyboard.HotKey(
            keyboard.HotKey.parse(hotkey_string),
            on_activate
        )

        self.hotkey_listener = keyboard.Listener(
            on_press=for_canonical(hotkey.press),
            on_release=for_canonical(hotkey.release)
        )
        self.hotkey_listener.start()

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def toggle_recording_menu(self, _):
        """Called when user clicks menu item"""
        self.toggle_recording()

    def show_settings(self, _):
        """Show settings window"""
        settings_window = HotkeySettingsWindow(
            self.settings_manager,
            self.reload_hotkey
        )
        settings_window.show_settings()

    def reload_hotkey(self):
        """Reload hotkey after settings change"""
        # Stop current listener
        if self.hotkey_listener:
            self.hotkey_listener.stop()

        # Update display
        hotkey_display = self.settings_manager.get_hotkey_display()
        self.hotkey_info.title = f"Hotkey: {hotkey_display}"

        # Restart listener with new hotkey
        self.start_hotkey_listener()

        logging.info(f"Hotkey updated to: {hotkey_display}")

    def start_recording(self):
        if self.is_recording:
            return

        logging.info("\n🔴 Starting recording...")
        self.status_item.title = "Status: 🔴 Recording..."
        self.record_item.title = "⏹ Stop Recording"
        self.title = "🔴"

        self.is_recording = True
        self.recorded_audio_data = []

        try:
            self.audio = pyaudio.PyAudio()
            self.stream = self.audio.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK
            )

            self.recording_thread = threading.Thread(target=self.record_audio)
            self.recording_thread.daemon = True
            self.recording_thread.start()

            logging.info("✅ Recording started")

        except Exception as e:
            logging.error(f"❌ Error starting recording: {e}")
            self.is_recording = False
            self.status_item.title = "Status: Error"
            self.title = "❌"

    def record_audio(self):
        logging.info("🎙️  Recording thread started")
        try:
            while self.is_recording:
                try:
                    data = self.stream.read(self.CHUNK, exception_on_overflow=False)
                    audio_chunk = np.frombuffer(data, dtype=np.int16)
                    self.recorded_audio_data.extend(audio_chunk)
                except Exception as e:
                    logging.info(f"Error reading audio: {e}")
                    break
        finally:
            logging.info("🎙️  Recording thread finished")

    def stop_recording(self):
        if not self.is_recording:
            return

        logging.info("\n⏹️  Stopping recording...")
        stop_start = time.time()

        self.status_item.title = "Status: Processing..."
        self.title = "⏳"

        self.is_recording = False

        if self.recording_thread:
            self.recording_thread.join(timeout=2)

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()

        if self.audio:
            self.audio.terminate()

        if len(self.recorded_audio_data) == 0:
            logging.info("⚠️  No audio recorded")
            self.status_item.title = "Status: Ready"
            self.record_item.title = "Start Recording"
            self.title = "🎤"
            return

        logging.info(f"📝 Processing {len(self.recorded_audio_data)} audio samples...")

        audio_data = np.array(self.recorded_audio_data, dtype=np.int16)
        audio_float = audio_data.astype(np.float32) / 32768.0

        threading.Thread(target=self.transcribe_and_insert, args=(audio_float,), daemon=True).start()

        total_stop_time = time.time() - stop_start
        logging.info(f"✅ Recording stopped (total: {total_stop_time:.2f}s)")

    def transcribe_and_insert(self, audio_data):
        try:
            logging.info("🔄 Loading Whisper model...")
            transcribe_start = time.time()

            if self.model is None:
                model_load_start = time.time()
                self.model = WhisperModel(
                    self.model_name,
                    device=self.device,
                    compute_type=self.compute_type
                )
                model_load_time = time.time() - model_load_start
                logging.info(f"✅ Model loaded in {model_load_time:.2f}s")

            logging.info(f"🎯 Transcribing {len(audio_data)/self.RATE:.1f}s of audio...")

            segments, info = self.model.transcribe(
                audio_data,
                language="ru",
                beam_size=3,
                vad_filter=False
            )

            text_parts = []
            for segment in segments:
                text_parts.append(segment.text.strip())

            transcribed_text = " ".join(text_parts).strip()

            transcribe_time = time.time() - transcribe_start
            logging.info(f"⏱️  Transcription completed in {transcribe_time:.2f}s")

            if transcribed_text:
                logging.info(f"📝 Transcribed: {transcribed_text}")

                pyperclip.copy(transcribed_text)

                # Wait for clipboard to update
                time.sleep(0.3)

                # Use more reliable paste method with AppleScript
                try:
                    import subprocess
                    subprocess.run([
                        'osascript', '-e',
                        'tell application "System Events" to keystroke "v" using command down'
                    ], check=True, timeout=2)
                except Exception as e:
                    # Fallback to pyautogui if AppleScript fails
                    logging.info(f"AppleScript paste failed, using fallback: {e}")
                    time.sleep(0.2)
                    pyautogui.hotkey('command', 'v')

                logging.info("✅ Text inserted at cursor position")
                self.status_item.title = "Status: Ready"
                self.record_item.title = "Start Recording"
                self.title = "🎤"
            else:
                logging.info("⚠️  No speech detected")
                self.status_item.title = "Status: No speech"
                self.title = "⚠️"

                time.sleep(2)
                self.status_item.title = "Status: Ready"
                self.record_item.title = "Start Recording"
                self.title = "🎤"

        except Exception as e:
            logging.error(f"❌ Transcription error: {e}", exc_info=True)
            self.status_item.title = "Status: Error"
            self.title = "❌"

            time.sleep(2)
            self.status_item.title = "Status: Ready"
            self.record_item.title = "Start Recording"
            self.title = "🎤"

    def quit_app(self, _):
        logging.info("\n👋 Shutting down...")

        if self.is_recording:
            self.is_recording = False
            if self.recording_thread:
                self.recording_thread.join(timeout=2)
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.audio:
                self.audio.terminate()

        if self.hotkey_listener:
            self.hotkey_listener.stop()

        rumps.quit_application()


if __name__ == "__main__":
    app = VoiceTranscribeApp()
    app.run()
