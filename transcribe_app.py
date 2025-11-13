#!/usr/bin/env python3
"""
TransVoiceToText - Offline Voice Transcription
Fast, private voice-to-text using OpenAI's Whisper
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
import json
import time
import wave
import numpy as np
from datetime import datetime
from faster_whisper import WhisperModel
from pathlib import Path

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False
    print("Warning: PyAudio not installed. Recording feature will be disabled.")


class TranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TransVoiceToText - Offline Voice Transcription")
        self.root.geometry("900x700")

        # Paths
        self.config_dir = Path.home() / ".transvoicetotext"
        self.config_dir.mkdir(exist_ok=True)
        self.config_file = self.config_dir / "settings.json"
        self.history_file = self.config_dir / "history.json"

        # Migrate old data if exists
        self.migrate_old_data()

        # Supported languages by Whisper
        self.languages = {
            "Auto-detect": "auto",
            "Afrikaans": "af", "Arabic": "ar", "Armenian": "hy", "Azerbaijani": "az",
            "Belarusian": "be", "Bosnian": "bs", "Bulgarian": "bg", "Catalan": "ca",
            "Chinese": "zh", "Croatian": "hr", "Czech": "cs", "Danish": "da",
            "Dutch": "nl", "English": "en", "Estonian": "et", "Finnish": "fi",
            "French": "fr", "Galician": "gl", "German": "de", "Greek": "el",
            "Hebrew": "he", "Hindi": "hi", "Hungarian": "hu", "Icelandic": "is",
            "Indonesian": "id", "Italian": "it", "Japanese": "ja", "Kannada": "kn",
            "Kazakh": "kk", "Korean": "ko", "Latvian": "lv", "Lithuanian": "lt",
            "Macedonian": "mk", "Malay": "ms", "Marathi": "mr", "Maori": "mi",
            "Nepali": "ne", "Norwegian": "no", "Persian": "fa", "Polish": "pl",
            "Portuguese": "pt", "Romanian": "ro", "Russian": "ru", "Serbian": "sr",
            "Slovak": "sk", "Slovenian": "sl", "Spanish": "es", "Swahili": "sw",
            "Swedish": "sv", "Tagalog": "tl", "Tamil": "ta", "Thai": "th",
            "Turkish": "tr", "Ukrainian": "uk", "Urdu": "ur", "Vietnamese": "vi",
            "Welsh": "cy"
        }
        self.language_names = list(self.languages.keys())

        # Variables
        self.selected_file = None
        self.model = None
        self.is_transcribing = False
        self.transcription_start_time = None
        self.audio_duration = 0
        self.estimated_time = None
        self.progress_thread = None
        self.is_analyzing = False
        self.analysis_start_time = None
        self.selected_history_entry = None

        # Recording variables
        self.is_recording = False
        self.recording_start_time = None
        self.audio_stream = None
        self.audio_frames = []
        self.recorded_audio_data = None
        self.recording_thread = None
        self.transcription_buffer = []
        self.recording_pulse_state = 0

        # Load settings
        self.settings = self.load_settings()
        self.history = self.load_history()

        # Setup UI
        self.setup_ui()

        # Apply saved settings
        self.apply_settings()

        # Bring window to front
        self.bring_to_front()

    def migrate_old_data(self):
        """Migrate data from old .voice_transcription directory if it exists"""
        old_config_dir = Path.home() / ".voice_transcription"
        if not old_config_dir.exists():
            return

        # Migrate history if not already in new location
        old_history = old_config_dir / "history.json"
        if old_history.exists() and not self.history_file.exists():
            try:
                import shutil
                shutil.copy2(old_history, self.history_file)
                print(f"Migrated history from {old_history}")
            except Exception as e:
                print(f"Failed to migrate history: {e}")

        # Migrate settings if not already in new location
        old_settings = old_config_dir / "settings.json"
        if old_settings.exists() and not self.config_file.exists():
            try:
                import shutil
                shutil.copy2(old_settings, self.config_file)
                print(f"Migrated settings from {old_settings}")
            except Exception as e:
                print(f"Failed to migrate settings: {e}")

    def bring_to_front(self):
        """Bring application window to front on startup"""
        try:
            # Raise window above others
            self.root.lift()
            # Temporarily set as topmost, then remove to avoid staying always on top
            self.root.attributes('-topmost', True)
            self.root.after(100, lambda: self.root.attributes('-topmost', False))
            # Force focus on window
            self.root.focus_force()
        except Exception as e:
            print(f"Could not bring window to front: {e}")

    def load_settings(self):
        """Load saved settings from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {
            "model_size": "medium",
            "language": "auto",  # Saved as code, displayed as "Auto-detect"
            "last_directory": str(Path.home()),
            "skip_silence": True,
            "last_file": None,
            "record_model_size": "small",
            "record_language": "auto",
            "live_transcribe": True,
            "current_tab": 0  # Default to first tab (Transcribe)
        }

    def save_settings(self):
        """Save current settings to file"""
        # Convert language name to code for saving
        lang_name = self.lang_var.get()
        lang_code = self.languages.get(lang_name, "auto")

        # Convert record language name to code for saving
        record_lang_name = self.record_lang_var.get()
        record_lang_code = self.languages.get(record_lang_name, "auto")

        self.settings = {
            "model_size": self.model_var.get(),
            "language": lang_code,
            "last_directory": self.settings.get("last_directory", str(Path.home())),
            "skip_silence": self.skip_silence_var.get(),
            "last_file": self.selected_file,
            "record_model_size": self.record_model_var.get(),
            "record_language": record_lang_code,
            "live_transcribe": self.live_transcribe_var.get(),
            "current_tab": self.notebook.index(self.notebook.select())
        }
        with open(self.config_file, 'w') as f:
            json.dump(self.settings, f, indent=2)

    def load_history(self):
        """Load transcription history"""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []

    def save_history(self):
        """Save transcription history"""
        with open(self.history_file, 'w') as f:
            json.dump(self.history, f, indent=2)

    def add_to_history(self, filename, text, audio_duration, transcription_time, model_size, language, audio_file=None):
        """Add transcription to history"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "filename": filename,
            "text": text,
            "audio_duration_minutes": round(audio_duration / 60, 2),
            "transcription_time_minutes": round(transcription_time / 60, 2),
            "word_count": len(text.split()),
            "char_count": len(text),
            "model_size": model_size,
            "language": language
        }
        # Add audio file path if provided (for recordings)
        if audio_file and os.path.exists(audio_file):
            entry["audio_file"] = audio_file

        self.history.insert(0, entry)  # Add to beginning
        # Keep only last 100 entries
        self.history = self.history[:100]
        self.save_history()
        self.refresh_history_tab()

    def estimate_transcription_time(self, audio_duration, model_size):
        """Estimate transcription time based on history"""
        if not self.history:
            return None

        # Find similar transcriptions with same model
        similar = [
            h for h in self.history
            if h['model_size'] == model_size
        ]

        if not similar:
            # Try any model if no exact match
            similar = self.history

        if not similar:
            return None

        # Calculate average ratio of transcription_time / audio_duration
        ratios = []
        for h in similar:
            audio_min = h['audio_duration_minutes']
            trans_min = h['transcription_time_minutes']
            if audio_min > 0:
                ratios.append(trans_min / audio_min)

        if not ratios:
            return None

        # Use average ratio to estimate
        avg_ratio = sum(ratios) / len(ratios)
        estimated_minutes = (audio_duration / 60) * avg_ratio

        return estimated_minutes * 60  # Return in seconds

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="🎤 Voice Transcription",
            font=('Helvetica', 24, 'bold')
        )
        title_label.grid(row=0, column=0, pady=(0, 20))

        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Tab 1: Transcribe
        self.transcribe_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.transcribe_tab, text="Transcribe")

        # Tab 2: Record
        self.record_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.record_tab, text="Record")

        # Tab 3: History
        self.history_tab = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.history_tab, text="History")

        # Setup tabs
        self.setup_transcribe_tab()
        self.setup_record_tab()
        self.setup_history_tab()

        # Bind tab change event to save settings
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_changed)

    def setup_transcribe_tab(self):
        tab = self.transcribe_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(5, weight=1)

        # File selection frame
        file_frame = ttk.LabelFrame(tab, text="Audio File", padding="10")
        file_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(0, weight=1)

        self.file_label = ttk.Label(file_frame, text="No file selected")
        self.file_label.grid(row=0, column=0, sticky=tk.W, padx=5)

        select_btn = ttk.Button(file_frame, text="Choose Audio File", command=self.select_file)
        select_btn.grid(row=0, column=1, padx=5)

        # Settings frame
        settings_frame = ttk.LabelFrame(tab, text="Settings", padding="10")
        settings_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Model selection
        ttk.Label(settings_frame, text="Model Size:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.model_var = tk.StringVar(value="medium")
        model_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.model_var,
            values=["base", "small", "medium", "large"],
            state="readonly",
            width=40
        )
        model_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        model_combo.bind('<<ComboboxSelected>>', lambda e: self.save_settings())

        # Language selection
        ttk.Label(settings_frame, text="Language:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=(5, 0))
        self.lang_var = tk.StringVar(value="Auto-detect")
        self.lang_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.lang_var,
            values=self.language_names,
            state="readonly",
            width=40
        )
        self.lang_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=(5, 0))
        self.lang_combo.bind('<<ComboboxSelected>>', lambda e: self.save_settings())

        # Skip silence option
        self.skip_silence_var = tk.BooleanVar(value=True)
        skip_silence_check = ttk.Checkbutton(
            settings_frame,
            text="Skip silent parts (faster transcription)",
            variable=self.skip_silence_var,
            command=self.save_settings
        )
        skip_silence_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(5, 0))

        # Action buttons
        button_frame = ttk.Frame(tab)
        button_frame.grid(row=2, column=0, pady=(0, 10))

        self.transcribe_btn = ttk.Button(
            button_frame,
            text="Start Transcription",
            command=self.start_transcription,
            state=tk.DISABLED
        )
        self.transcribe_btn.grid(row=0, column=0, padx=5)

        # Progress
        self.progress_var = tk.StringVar(value="")
        self.progress_label = ttk.Label(tab, textvariable=self.progress_var)
        self.progress_label.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))

        self.progress_bar = ttk.Progressbar(tab, mode='determinate', maximum=100)
        self.progress_bar.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Results frame
        results_frame = ttk.LabelFrame(tab, text="Transcription Result", padding="10")
        results_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(2, weight=1)

        # Stats label
        self.stats_var = tk.StringVar(value="")
        stats_label = ttk.Label(results_frame, textvariable=self.stats_var, font=('Helvetica', 9))
        stats_label.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        # Action buttons for results
        result_buttons = ttk.Frame(results_frame)
        result_buttons.grid(row=1, column=0, sticky=tk.W, pady=(0, 5))

        self.copy_btn = ttk.Button(
            result_buttons,
            text="📋 Copy to Clipboard",
            command=self.copy_to_clipboard,
            state=tk.DISABLED
        )
        self.copy_btn.grid(row=0, column=0, padx=(0, 5))

        self.save_btn = ttk.Button(
            result_buttons,
            text="💾 Save as TXT",
            command=self.save_to_file,
            state=tk.DISABLED
        )
        self.save_btn.grid(row=0, column=1)

        # Text area
        self.result_text = scrolledtext.ScrolledText(
            results_frame,
            wrap=tk.WORD,
            height=12,
            font=('Helvetica', 11)
        )
        self.result_text.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Info label
        info_label = ttk.Label(
            tab,
            text="Offline transcription using OpenAI's Whisper • 99+ languages supported",
            font=('Helvetica', 9),
            foreground='gray'
        )
        info_label.grid(row=6, column=0, pady=(5, 0))

    def setup_record_tab(self):
        tab = self.record_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(4, weight=1)

        # Title
        title_frame = ttk.Frame(tab)
        title_frame.grid(row=0, column=0, pady=(0, 20))
        title_label = ttk.Label(
            title_frame,
            text="🎙️ Record & Transcribe Live",
            font=('Helvetica', 18, 'bold')
        )
        title_label.grid(row=0, column=0)
        subtitle_label = ttk.Label(
            title_frame,
            text="Record from microphone and see transcription appear in real-time",
            font=('Helvetica', 10)
        )
        subtitle_label.grid(row=1, column=0)

        # Recording status
        self.record_status_var = tk.StringVar(value="Ready to record")
        status_label = ttk.Label(
            tab,
            textvariable=self.record_status_var,
            font=('Helvetica', 12, 'bold'),
            foreground='#ef4444'
        )
        status_label.grid(row=1, column=0, pady=(0, 10))

        # Settings
        settings_frame = ttk.LabelFrame(tab, text="Recording Settings", padding="10")
        settings_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Model selection
        ttk.Label(settings_frame, text="Model Size:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.record_model_var = tk.StringVar(value="small")
        record_model_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.record_model_var,
            values=["base", "small", "medium", "large"],
            state="readonly",
            width=40
        )
        record_model_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        record_model_combo.bind('<<ComboboxSelected>>', lambda e: self.save_settings())

        # Language selection
        ttk.Label(settings_frame, text="Language:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=(5, 0))
        self.record_lang_var = tk.StringVar(value="Auto-detect")
        record_lang_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.record_lang_var,
            values=self.language_names,
            state="readonly",
            width=40
        )
        record_lang_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=(5, 0))
        record_lang_combo.bind('<<ComboboxSelected>>', lambda e: self.save_settings())

        # Live transcribe option
        self.live_transcribe_var = tk.BooleanVar(value=True)
        live_transcribe_check = ttk.Checkbutton(
            settings_frame,
            text="Transcribe while recording (live mode)",
            variable=self.live_transcribe_var,
            command=self.save_settings
        )
        live_transcribe_check.grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=5, pady=(5, 0))

        # Stats
        self.record_stats_var = tk.StringVar(value="")
        stats_label = ttk.Label(tab, textvariable=self.record_stats_var, font=('Helvetica', 9))
        stats_label.grid(row=3, column=0, sticky=tk.W, pady=(0, 5))

        # Results frame
        results_frame = ttk.LabelFrame(tab, text="Live Transcription", padding="10")
        results_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)

        # Buttons for recording control and transcription actions
        record_buttons = ttk.Frame(results_frame)
        record_buttons.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

        # Recording control button (toggles between Start/Stop)
        self.record_toggle_btn = ttk.Button(
            record_buttons,
            text="🔴 Start Recording",
            command=self.toggle_recording
        )
        self.record_toggle_btn.grid(row=0, column=0, padx=(0, 5))

        # Copy button
        self.record_copy_btn = ttk.Button(
            record_buttons,
            text="📋 Copy to Clipboard",
            command=self.copy_from_record,
            state=tk.DISABLED
        )
        self.record_copy_btn.grid(row=0, column=1, padx=(0, 5))

        self.record_save_btn = ttk.Button(
            record_buttons,
            text="💾 Save Recording",
            command=self.save_recording,
            state=tk.DISABLED
        )
        self.record_save_btn.grid(row=0, column=2, padx=(0, 5))

        # Text area
        self.record_text = scrolledtext.ScrolledText(
            results_frame,
            wrap=tk.WORD,
            height=15,
            font=('Helvetica', 11)
        )
        self.record_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def setup_history_tab(self):
        tab = self.history_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        # Header
        header_frame = ttk.Frame(tab)
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(0, weight=1)

        ttk.Label(
            header_frame,
            text="Transcription History",
            font=('Helvetica', 14, 'bold')
        ).grid(row=0, column=0, sticky=tk.W)

        clear_btn = ttk.Button(header_frame, text="Clear History", command=self.clear_history)
        clear_btn.grid(row=0, column=1, padx=5)

        # History list with scrollbar
        list_frame = ttk.Frame(tab)
        list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Treeview for history
        columns = ('Date', 'File', 'Duration', 'Time', 'Speed', 'Words', 'Model', 'Language')
        self.history_tree = ttk.Treeview(list_frame, columns=columns, show='tree headings', height=15)

        # Configure columns
        self.history_tree.heading('#0', text='')
        self.history_tree.column('#0', width=0, stretch=False)

        self.history_tree.heading('Date', text='Date & Time')
        self.history_tree.column('Date', width=130)

        self.history_tree.heading('File', text='Audio File')
        self.history_tree.column('File', width=150)

        self.history_tree.heading('Duration', text='Audio (min)')
        self.history_tree.column('Duration', width=75, anchor='center')

        self.history_tree.heading('Time', text='Trans. (min)')
        self.history_tree.column('Time', width=75, anchor='center')

        self.history_tree.heading('Speed', text='Speed')
        self.history_tree.column('Speed', width=60, anchor='center')

        self.history_tree.heading('Words', text='Words')
        self.history_tree.column('Words', width=55, anchor='center')

        self.history_tree.heading('Model', text='Model')
        self.history_tree.column('Model', width=60, anchor='center')

        self.history_tree.heading('Language', text='Lang')
        self.history_tree.column('Language', width=60, anchor='center')

        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscroll=scrollbar.set)

        self.history_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Bind selection
        self.history_tree.bind('<<TreeviewSelect>>', self.on_history_select)

        # Detail view
        detail_frame = ttk.LabelFrame(tab, text="Transcription Text", padding="10")
        detail_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.rowconfigure(1, weight=1)

        # Detail stats
        self.history_stats_var = tk.StringVar(value="Select an entry to view details")
        ttk.Label(detail_frame, textvariable=self.history_stats_var, font=('Helvetica', 9)).grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )

        # Detail text
        self.history_text = scrolledtext.ScrolledText(
            detail_frame,
            wrap=tk.WORD,
            height=8,
            font=('Helvetica', 10),
            state=tk.DISABLED
        )
        self.history_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Buttons frame for history actions
        history_buttons_frame = ttk.Frame(detail_frame)
        history_buttons_frame.grid(row=2, column=0, pady=(5, 0))

        # Copy from history button
        self.history_copy_btn = ttk.Button(
            history_buttons_frame,
            text="📋 Copy Text",
            command=self.copy_from_history,
            state=tk.DISABLED
        )
        self.history_copy_btn.pack(side=tk.LEFT, padx=(0, 5))

        # Save from history button
        self.history_save_btn = ttk.Button(
            history_buttons_frame,
            text="💾 Save to File",
            command=self.save_from_history,
            state=tk.DISABLED
        )
        self.history_save_btn.pack(side=tk.LEFT, padx=(0, 5))

        # Download audio button (only shown for recordings)
        self.history_audio_btn = ttk.Button(
            history_buttons_frame,
            text="🎵 Open Audio File",
            command=self.open_audio_from_history,
            state=tk.DISABLED
        )
        self.history_audio_btn.pack(side=tk.LEFT)

        # Populate history
        self.refresh_history_tab()

    def refresh_history_tab(self):
        """Refresh the history treeview"""
        # Clear existing items
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        # Add history entries
        for entry in self.history:
            timestamp = datetime.fromisoformat(entry['timestamp']).strftime('%Y-%m-%d %H:%M')
            # Get language, display "auto" for auto-detect or missing
            language = entry.get('language', 'auto')
            lang_display = 'auto' if language in ['auto', None] else language

            # Calculate speed ratio (transcription_time / audio_duration)
            audio_min = entry['audio_duration_minutes']
            trans_min = entry['transcription_time_minutes']
            speed_ratio = trans_min / audio_min if audio_min > 0 else 0
            speed_display = f"{speed_ratio:.2f}x"

            self.history_tree.insert('', 'end', values=(
                timestamp,
                entry['filename'],
                f"{audio_min:.1f}",
                f"{trans_min:.1f}",
                speed_display,
                entry['word_count'],
                entry['model_size'],
                lang_display
            ))

    def on_history_select(self, event):
        """Handle history item selection"""
        selection = self.history_tree.selection()
        if not selection:
            return

        # Get index of selected item
        item = selection[0]
        index = self.history_tree.index(item)

        if index < len(self.history):
            entry = self.history[index]
            self.selected_history_entry = entry

            # Update stats
            language = entry.get('language', 'auto')
            lang_display = 'auto' if language in ['auto', None] else language

            # Calculate speed ratio
            audio_min = entry['audio_duration_minutes']
            trans_min = entry['transcription_time_minutes']
            speed_ratio = trans_min / audio_min if audio_min > 0 else 0

            stats = (
                f"File: {entry['filename']} | "
                f"Audio: {audio_min:.1f} min | "
                f"Transcription: {trans_min:.1f} min ({speed_ratio:.2f}x) | "
                f"Words: {entry['word_count']} | "
                f"Characters: {entry['char_count']} | "
                f"Model: {entry['model_size']} | "
                f"Language: {lang_display}"
            )
            self.history_stats_var.set(stats)

            # Update text
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete(1.0, tk.END)
            self.history_text.insert(1.0, entry['text'])
            self.history_text.config(state=tk.DISABLED)

            # Enable buttons
            self.history_copy_btn.config(state=tk.NORMAL)
            self.history_save_btn.config(state=tk.NORMAL)

            # Enable audio button only if this entry has an audio file
            if entry.get('audio_file') and os.path.exists(entry.get('audio_file')):
                self.history_audio_btn.config(state=tk.NORMAL)
            else:
                self.history_audio_btn.config(state=tk.DISABLED)

    def copy_from_history(self):
        """Copy selected history text to clipboard"""
        text = self.history_text.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            # Animate button feedback
            self._animate_copy_button(self.history_copy_btn)

    def save_from_history(self):
        """Save selected history text to file"""
        text = self.history_text.get(1.0, tk.END).strip()
        if not text or not self.selected_history_entry:
            return

        # Use original filename without extension as base
        original_filename = self.selected_history_entry['filename']
        base_name = Path(original_filename).stem
        suggested_name = f"{base_name}_transcription.txt"

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=suggested_name
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(text)
                messagebox.showinfo("Saved", f"Transcription saved to {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file: {str(e)}")

    def open_audio_from_history(self):
        """Open the audio file from selected history entry"""
        if not self.selected_history_entry:
            return

        audio_file = self.selected_history_entry.get('audio_file')
        if not audio_file:
            messagebox.showwarning("No Audio", "This entry does not have an associated audio file.")
            return

        if not os.path.exists(audio_file):
            messagebox.showerror("File Not Found", f"Audio file not found:\n{audio_file}\n\nIt may have been moved or deleted.")
            return

        try:
            # Open file with default application
            import subprocess
            import platform

            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.run(['open', audio_file])
            elif system == "Windows":
                os.startfile(audio_file)
            else:  # Linux
                subprocess.run(['xdg-open', audio_file])

        except Exception as e:
            messagebox.showerror("Error", f"Failed to open audio file: {str(e)}")

    def clear_history(self):
        """Clear all history"""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all history?"):
            self.history = []
            self.selected_history_entry = None
            self.save_history()
            self.refresh_history_tab()
            self.history_stats_var.set("Select an entry to view details")
            self.history_text.config(state=tk.NORMAL)
            self.history_text.delete(1.0, tk.END)
            self.history_text.config(state=tk.DISABLED)
            self.history_copy_btn.config(state=tk.DISABLED)
            self.history_save_btn.config(state=tk.DISABLED)
            self.history_audio_btn.config(state=tk.DISABLED)

    def on_tab_changed(self, event):
        """Handle tab change event"""
        self.save_settings()

    def apply_settings(self):
        """Apply loaded settings to UI"""
        self.model_var.set(self.settings.get("model_size", "medium"))

        # Convert old language codes to new format
        saved_lang = self.settings.get("language", "auto")
        if saved_lang == "auto":
            self.lang_var.set("Auto-detect")
        else:
            # Find language name from code
            lang_name = next((name for name, code in self.languages.items() if code == saved_lang), "Auto-detect")
            self.lang_var.set(lang_name)

        self.skip_silence_var.set(self.settings.get("skip_silence", True))

        # Apply Record tab settings
        self.record_model_var.set(self.settings.get("record_model_size", "small"))

        saved_record_lang = self.settings.get("record_language", "auto")
        if saved_record_lang == "auto":
            self.record_lang_var.set("Auto-detect")
        else:
            # Find language name from code
            record_lang_name = next((name for name, code in self.languages.items() if code == saved_record_lang), "Auto-detect")
            self.record_lang_var.set(record_lang_name)

        self.live_transcribe_var.set(self.settings.get("live_transcribe", True))

        # Restore last selected tab
        current_tab = self.settings.get("current_tab", 0)
        if 0 <= current_tab < self.notebook.index("end"):
            self.notebook.select(current_tab)

        # Restore last selected file if it exists
        last_file = self.settings.get("last_file")
        if last_file and os.path.exists(last_file):
            self.selected_file = last_file
            self.file_label.config(text=f"📁 {os.path.basename(last_file)}")
            self.transcribe_btn.config(state=tk.NORMAL)

    def select_file(self):
        initial_dir = self.settings.get("last_directory", str(Path.home()))
        filename = filedialog.askopenfilename(
            title="Select Audio File",
            initialdir=initial_dir,
            filetypes=[
                ("Audio Files", "*.mp3 *.wav *.m4a *.ogg *.flac *.aac *.wma *.mp4 *.avi *.mkv"),
                ("All Files", "*.*")
            ]
        )
        if filename:
            self.selected_file = filename
            self.file_label.config(text=f"📁 {os.path.basename(filename)}")
            self.transcribe_btn.config(state=tk.NORMAL)

            # Save directory and file
            self.settings["last_directory"] = str(Path(filename).parent)
            self.save_settings()

    def update_analysis_progress(self):
        """Show progress during initial audio analysis phase"""
        while self.is_analyzing:
            elapsed = time.time() - self.analysis_start_time
            elapsed_sec = int(elapsed)

            # Cycle through animation states
            animation_state = elapsed_sec % 4
            if animation_state == 0:
                dots = ""
            elif animation_state == 1:
                dots = "."
            elif animation_state == 2:
                dots = ".."
            else:
                dots = "..."

            self.root.after(0, self.progress_var.set,
                f"Analyzing audio and detecting speech{dots} ({elapsed_sec}s elapsed)")

            time.sleep(0.5)

    def update_progress(self):
        """Update progress bar and estimate remaining time"""
        while self.is_transcribing:
            elapsed = time.time() - self.transcription_start_time

            if self.estimated_time and self.estimated_time > 0:
                progress = min((elapsed / self.estimated_time) * 100, 99)
                remaining = max(0, self.estimated_time - elapsed)
                remaining_min = remaining / 60

                self.root.after(0, self.progress_bar.config, {'value': progress})
                self.root.after(0, self.progress_var.set,
                    f"Transcribing... {progress:.0f}% - estimated {remaining_min:.1f} min remaining")
            else:
                # No estimate available, show elapsed time
                elapsed_min = elapsed / 60
                self.root.after(0, self.progress_var.set,
                    f"Transcribing... {elapsed_min:.1f} min elapsed")

            time.sleep(0.5)

    def start_transcription(self):
        if not self.selected_file:
            messagebox.showwarning("No File", "Please select an audio file first.")
            return

        if self.is_transcribing:
            return

        # Start transcription in separate thread
        self.is_transcribing = True
        self.transcribe_btn.config(state=tk.DISABLED)
        self.result_text.delete(1.0, tk.END)
        self.copy_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.stats_var.set("")
        self.progress_bar['value'] = 0

        thread = threading.Thread(target=self.transcribe)
        thread.daemon = True
        thread.start()

    def transcribe(self):
        try:
            model_size = self.model_var.get()

            # Convert language name to code
            lang_name = self.lang_var.get()
            lang_code = self.languages.get(lang_name, "auto")
            language = None if lang_code == "auto" else lang_code

            # Update progress
            self.progress_var.set(f"Loading Whisper {model_size} model...")

            # Load model with faster-whisper (uses CTranslate2 for speed)
            self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

            # Start analysis progress tracking
            skip_silence = self.skip_silence_var.get()
            self.is_analyzing = True
            self.analysis_start_time = time.time()

            # Set progress bar to indeterminate (pulsing) mode during analysis
            self.root.after(0, self.progress_bar.config, {'mode': 'indeterminate'})
            self.root.after(0, self.progress_bar.start, 10)

            # Start analysis progress thread
            analysis_thread = threading.Thread(target=self.update_analysis_progress)
            analysis_thread.daemon = True
            analysis_thread.start()

            # Analyze audio and start transcription
            segments_probe, info = self.model.transcribe(
                self.selected_file,
                language=language,
                beam_size=5,
                vad_filter=skip_silence,
                vad_parameters=dict(min_silence_duration_ms=500) if skip_silence else None
            )

            # Analysis complete - stop analysis progress
            self.is_analyzing = False

            # Switch back to determinate mode
            self.root.after(0, self.progress_bar.stop)
            self.root.after(0, self.progress_bar.config, {'mode': 'determinate', 'value': 0})

            # Get audio duration
            self.audio_duration = info.duration

            # Estimate transcription time based on history
            self.estimated_time = self.estimate_transcription_time(self.audio_duration, model_size)

            # Start timer after we have estimate
            self.transcription_start_time = time.time()

            # Start progress tracking thread
            self.progress_thread = threading.Thread(target=self.update_progress)
            self.progress_thread.daemon = True
            self.progress_thread.start()

            # Notify user that text will start appearing
            self.root.after(0, self.progress_var.set, "Starting transcription - text will appear shortly...")

            # Collect segments and display in real-time
            full_text_parts = []
            for segment in segments_probe:
                segment_text = segment.text
                full_text_parts.append(segment_text)

                # Update UI with new segment in real-time
                full_text_so_far = " ".join(full_text_parts)
                self.root.after(0, self.update_transcription_text, full_text_so_far)

            # Final text
            full_text = " ".join(full_text_parts)

            # Calculate transcription time
            transcription_time = time.time() - self.transcription_start_time

            # Stop progress thread before displaying final results
            self.is_transcribing = False
            time.sleep(0.1)  # Give progress thread time to stop

            # Display final results
            self.root.after(0, self.display_result, full_text, transcription_time, model_size, language or "auto")

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.is_analyzing = False  # Stop analysis progress if error
            self.is_transcribing = False  # Stop progress thread
            self.root.after(0, self.show_error, error_msg)
        finally:
            self.root.after(0, self.transcription_complete)

    def update_transcription_text(self, text):
        """Update transcription text in real-time as segments arrive"""
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        # Auto-scroll to the end to show latest transcribed text
        self.result_text.see(tk.END)

        # Enable copy and save buttons as soon as we have text
        if text.strip():
            self.copy_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)

        # Update live stats
        word_count = len(text.split())
        char_count = len(text)
        elapsed = time.time() - self.transcription_start_time
        elapsed_min = elapsed / 60

        stats = f"Transcribing... Words: {word_count} | Characters: {char_count} | Elapsed: {elapsed_min:.1f} min"
        self.stats_var.set(stats)

    def display_result(self, text, transcription_time, model_size, language):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        self.copy_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)

        # Set progress to 100% on completion
        self.progress_bar['value'] = 100

        # Update stats
        word_count = len(text.split())
        char_count = len(text)
        audio_min = self.audio_duration / 60
        trans_min = transcription_time / 60

        stats = (
            f"Audio: {audio_min:.1f} min | "
            f"Transcription time: {trans_min:.1f} min | "
            f"Words: {word_count} | "
            f"Characters: {char_count}"
        )
        self.stats_var.set(stats)

        self.progress_var.set(
            f"✅ Transcription complete! Processed {audio_min:.1f} min of audio in {trans_min:.1f} min"
        )

        # Add to history
        self.add_to_history(
            os.path.basename(self.selected_file),
            text,
            self.audio_duration,
            transcription_time,
            model_size,
            language
        )

    def show_error(self, error_msg):
        self.progress_var.set(error_msg)
        self.progress_bar['value'] = 0
        messagebox.showerror("Transcription Error", error_msg)

    def transcription_complete(self):
        self.is_transcribing = False
        self.progress_bar['value'] = 100
        self.transcribe_btn.config(state=tk.NORMAL)

    def copy_to_clipboard(self):
        text = self.result_text.get(1.0, tk.END).strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        # Animate button feedback
        self._animate_copy_button(self.copy_btn)

    def copy_from_record(self):
        """Copy recording transcription to clipboard"""
        text = self.record_text.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            # Animate button feedback
            self._animate_copy_button(self.record_copy_btn)

    def _animate_copy_button(self, button):
        """Animate button to show copy action completed"""
        original_text = button.cget("text")
        # Change to checkmark
        button.config(text="✅ Copied!")
        # Reset after 1.5 seconds
        self.root.after(1500, lambda: button.config(text=original_text))

    def save_to_file(self):
        text = self.result_text.get(1.0, tk.END).strip()
        if not text:
            return

        # Suggest filename with indicator if transcription is still in progress
        if self.is_transcribing:
            base_name = f"{Path(self.selected_file).stem}_partial_transcription.txt"
        else:
            base_name = f"{Path(self.selected_file).stem}_transcription.txt"

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=base_name
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    # Add header if saving partial transcription
                    if self.is_transcribing:
                        f.write(f"[Partial transcription - In progress]\n\n")
                    f.write(text)

                if self.is_transcribing:
                    messagebox.showinfo("Saved", f"Partial transcription saved to {os.path.basename(filename)}\n\nTranscription is still in progress.")
                else:
                    messagebox.showinfo("Saved", f"Transcription saved to {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file: {str(e)}")

    # Recording methods
    def toggle_recording(self):
        """Toggle between start and stop recording"""
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Start microphone recording"""
        if not PYAUDIO_AVAILABLE:
            messagebox.showerror("Error", "PyAudio is not installed.\n\nInstall it with:\npip install pyaudio")
            return

        if self.is_recording:
            return

        print("🎙️  Starting recording...")
        self.is_recording = True
        self.recording_start_time = time.time()
        self.audio_frames = []
        self.transcription_buffer = []
        self.record_text.delete(1.0, tk.END)

        # Update UI
        self.record_toggle_btn.config(text="⏹️ Stop Recording")
        self.record_save_btn.config(state=tk.DISABLED)
        self.record_copy_btn.config(state=tk.DISABLED)
        self.recording_pulse_state = 0
        self.record_status_var.set("🔴 Recording...")

        # Start recording thread
        self.recording_thread = threading.Thread(target=self.record_audio)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        print(f"📝 Live transcription enabled: {self.live_transcribe_var.get()}")

        # Start timer and pulse animation
        self.update_recording_timer()
        self.update_recording_pulse()

    def record_audio(self):
        """Record audio from microphone"""
        CHUNK = 4096  # Larger buffer size to prevent overflow
        FORMAT = pyaudio.paInt16  # 16-bit resolution
        CHANNELS = 1  # Mono
        RATE = 16000  # 16kHz sample rate for Whisper

        try:
            print("🎤 Opening audio stream...")
            audio = pyaudio.PyAudio()

            # Open stream
            stream = audio.open(
                format=FORMAT,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                frames_per_buffer=CHUNK
            )
            print("✅ Audio stream opened successfully")

            self.audio_stream = stream

            # Record in chunks and transcribe if live mode is on
            chunk_buffer = []
            chunk_count = 0
            transcription_count = 0  # Track how many transcriptions we've done

            # Adaptive transcription intervals: start very small for quick feedback
            # First: 1.5s, Second: 3s, Third: 6s, Then: 10s
            transcription_intervals = [1.5, 3, 6, 10]

            while self.is_recording:
                try:
                    # Read with exception_on_overflow=False to handle buffer overflow gracefully
                    data = stream.read(CHUNK, exception_on_overflow=False)
                    self.audio_frames.append(data)
                    chunk_buffer.append(data)
                    chunk_count += 1

                    # Calculate how much audio we have in the buffer
                    buffer_duration = len(chunk_buffer) * CHUNK / RATE

                    # Get current interval based on how many transcriptions we've done
                    if transcription_count < len(transcription_intervals):
                        current_interval = transcription_intervals[transcription_count]
                    else:
                        current_interval = transcription_intervals[-1]  # Keep at 15s

                    # Check if it's time to transcribe
                    if self.live_transcribe_var.get() and buffer_duration >= current_interval:
                        transcription_count += 1
                        print(f"🔄 Transcribing {buffer_duration:.1f}s of audio (transcription #{transcription_count}, next interval: {transcription_intervals[min(transcription_count, len(transcription_intervals)-1)]}s)...")
                        # Transcribe accumulated buffer in a separate thread to not block recording
                        audio_data = b''.join(chunk_buffer)
                        threading.Thread(target=self.transcribe_chunk, args=(audio_data, RATE), daemon=True).start()
                        chunk_buffer = []

                except IOError as e:
                    # Handle buffer overflow - just log and continue
                    print(f"⚠️  Audio buffer overflow (skipping): {e}")
                    continue

            # Stop and close stream
            print(f"⏹️  Stopping recording. Total chunks recorded: {chunk_count}")
            print(f"📊 Total audio frames: {len(self.audio_frames)}")
            stream.stop_stream()
            stream.close()
            audio.terminate()
            self.audio_stream = None

        except Exception as e:
            print(f"❌ Recording error: {e}")
            self.root.after(0, lambda: messagebox.showerror("Recording Error", f"Failed to record: {str(e)}"))
            self.is_recording = False
            self.root.after(0, self.update_recording_ui_after_stop)

    def transcribe_chunk(self, audio_data, sample_rate):
        """Transcribe an audio chunk in real-time"""
        try:
            chunk_start = time.time()
            print(f"🔍 Transcribing chunk ({len(audio_data)} bytes)...")

            # Convert bytes to numpy array
            convert_start = time.time()
            audio_np = np.frombuffer(audio_data, dtype=np.int16)
            # Normalize to float32
            audio_float = audio_np.astype(np.float32) / 32768.0
            audio_duration = len(audio_float) / sample_rate
            convert_time = time.time() - convert_start
            print(f"   Audio duration: {audio_duration:.1f}s, conversion took {convert_time*1000:.0f}ms")

            # Load model if not loaded
            if self.model is None:
                model_load_start = time.time()
                model_size = self.record_model_var.get()
                print(f"📥 Loading {model_size} model (first time)...")
                self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
                model_load_time = time.time() - model_load_start
                print(f"✅ Model loaded in {model_load_time:.2f}s")

            # Transcribe
            lang_name = self.record_lang_var.get()
            lang_code = self.languages.get(lang_name, "auto")
            language = None if lang_code == "auto" else lang_code

            print(f"🎯 Starting transcription (language: {lang_name})...")
            transcribe_start = time.time()

            segments, info = self.model.transcribe(
                audio_float,
                language=language,
                beam_size=3,  # Balanced speed/quality for live mode
                vad_filter=True
            )

            # Collect text from segments
            collect_start = time.time()
            text = " ".join([segment.text for segment in segments])
            collect_time = time.time() - collect_start
            transcribe_time = time.time() - transcribe_start

            print(f"⏱️  Transcription: {transcribe_time:.2f}s (collect text: {collect_time*1000:.0f}ms)")
            print(f"📝 Result: '{text[:100]}{'...' if len(text) > 100 else ''}'")

            if text.strip():
                self.transcription_buffer.append(text)
                # Update UI
                ui_start = time.time()
                self.root.after(0, self.update_recording_transcription, text)
                ui_time = time.time() - ui_start
                total_time = time.time() - chunk_start
                print(f"✅ Text added (UI update: {ui_time*1000:.0f}ms, total: {total_time:.2f}s)")
            else:
                print("⚠️  No text detected in this chunk (silence or noise)")

        except Exception as e:
            print(f"❌ Transcription error: {e}")
            import traceback
            traceback.print_exc()

    def update_recording_transcription(self, new_text):
        """Update recording transcription text in UI"""
        current_text = self.record_text.get(1.0, tk.END).strip()
        if current_text:
            self.record_text.insert(tk.END, " " + new_text)
        else:
            self.record_text.insert(tk.END, new_text)
        self.record_text.see(tk.END)
        # Enable copy button when text is added
        self.record_copy_btn.config(state=tk.NORMAL)

    def update_recording_timer(self):
        """Update recording timer"""
        if self.is_recording:
            elapsed = time.time() - self.recording_start_time
            minutes = int(elapsed // 60)
            seconds = int(elapsed % 60)
            self.record_stats_var.set(f"Recording time: {minutes:02d}:{seconds:02d}")
            # Update every second
            self.root.after(1000, self.update_recording_timer)

    def update_recording_pulse(self):
        """Animate pulsing recording indicator"""
        if self.is_recording:
            # Cycle through different sized dots for pulsing effect
            pulse_frames = ["🔴 Recording...", "🔸 Recording...", "🔴 Recording..."]
            self.recording_pulse_state = (self.recording_pulse_state + 1) % len(pulse_frames)
            self.record_status_var.set(pulse_frames[self.recording_pulse_state])
            # Update every 600ms for smooth pulsing
            self.root.after(600, self.update_recording_pulse)

    def stop_recording(self):
        """Stop microphone recording"""
        if not self.is_recording:
            return

        stop_start = time.time()
        print("🛑 Stopping recording...")
        self.is_recording = False
        self.record_status_var.set("⏳ Processing final transcription...")

        # Wait for recording thread to finish
        if self.recording_thread:
            thread_wait_start = time.time()
            print("⏳ Waiting for recording thread to finish...")
            self.recording_thread.join(timeout=2)
            thread_wait_time = time.time() - thread_wait_start
            print(f"✅ Recording thread finished ({thread_wait_time*1000:.0f}ms)")

        # Convert audio frames to numpy array
        if self.audio_frames:
            convert_start = time.time()
            print(f"💾 Converting {len(self.audio_frames)} audio frames...")
            audio_data = b''.join(self.audio_frames)
            audio_np = np.frombuffer(audio_data, dtype=np.int16)
            self.recorded_audio_data = audio_np.astype(np.float32) / 32768.0
            convert_time = time.time() - convert_start
            print(f"✅ Audio data ready ({len(self.recorded_audio_data)} samples, conversion: {convert_time*1000:.0f}ms)")

            # Always do final transcription to catch everything
            print(f"📝 Current transcription buffer has {len(self.transcription_buffer)} chunks")
            print("🎯 Transcribing complete recording...")
            transcribe_call_start = time.time()
            self.transcribe_final_recording(audio_data)
            transcribe_call_time = time.time() - transcribe_call_start
            print(f"✅ Transcription call completed ({transcribe_call_time:.2f}s)")
        else:
            print("⚠️  No audio frames recorded!")

        # Update UI
        ui_start = time.time()
        self.update_recording_ui_after_stop()
        ui_time = time.time() - ui_start
        total_stop_time = time.time() - stop_start
        print(f"✅ Recording stopped successfully (UI update: {ui_time*1000:.0f}ms, total: {total_stop_time:.2f}s)")

    def transcribe_final_recording(self, audio_data):
        """Transcribe the complete recording after stopping"""
        try:
            final_start = time.time()
            SAMPLE_RATE = 16000

            # Convert bytes to numpy array
            convert_start = time.time()
            audio_np = np.frombuffer(audio_data, dtype=np.int16)
            audio_float = audio_np.astype(np.float32) / 32768.0
            audio_duration = len(audio_float) / SAMPLE_RATE
            convert_time = time.time() - convert_start
            print(f"   Total audio duration: {audio_duration:.1f}s, conversion took {convert_time*1000:.0f}ms")

            # Load model if not loaded
            if self.model is None:
                model_load_start = time.time()
                model_size = self.record_model_var.get()
                print(f"📥 Loading {model_size} model...")
                self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
                model_load_time = time.time() - model_load_start
                print(f"✅ Model loaded in {model_load_time:.2f}s")

            # Transcribe
            lang_name = self.record_lang_var.get()
            lang_code = self.languages.get(lang_name, "auto")
            language = None if lang_code == "auto" else lang_code

            print(f"🎯 Starting full transcription (language: {lang_name})...")
            transcribe_start = time.time()

            segments, info = self.model.transcribe(
                audio_float,
                language=language,
                beam_size=3,  # Balanced speed/quality for final transcription
                vad_filter=True
            )

            # Collect text from segments
            collect_start = time.time()
            text = " ".join([segment.text for segment in segments])
            collect_time = time.time() - collect_start
            transcribe_time = time.time() - transcribe_start

            print(f"⏱️  Transcription: {transcribe_time:.2f}s (collect text: {collect_time*1000:.0f}ms)")
            print(f"📝 Result: '{text[:200]}{'...' if len(text) > 200 else ''}'")

            # Update UI with complete transcription
            if text.strip():
                ui_start = time.time()
                self.root.after(0, self._replace_recording_text, text)
                ui_time = time.time() - ui_start
                total_time = time.time() - final_start
                print(f"✅ Complete transcription added ({len(text)} chars, UI update: {ui_time*1000:.0f}ms)")
                print(f"⏱️  TOTAL final transcription time: {total_time:.2f}s")
                self.record_status_var.set("✅ Recording stopped - Transcription complete")
            else:
                print("⚠️  No speech detected in recording")
                self.record_status_var.set("✅ Recording stopped - No speech detected")

        except Exception as e:
            print(f"❌ Final transcription error: {e}")
            import traceback
            traceback.print_exc()
            self.record_status_var.set("✅ Recording stopped - Transcription failed")

    def _replace_recording_text(self, text):
        """Replace recording transcription text in UI"""
        self.record_text.delete(1.0, tk.END)
        self.record_text.insert(1.0, text)
        self.record_text.see(tk.END)
        # Enable copy button
        self.record_copy_btn.config(state=tk.NORMAL)

    def update_recording_ui_after_stop(self):
        """Update UI after recording stops"""
        self.record_toggle_btn.config(text="🔴 Start Recording")
        self.record_save_btn.config(state=tk.NORMAL)

    def save_recording(self):
        """Save recording to disk as WAV file"""
        if not self.audio_frames:
            messagebox.showwarning("No Recording", "No audio recorded to save.")
            return

        # Ask user for filename
        filename = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("WAV Files", "*.wav"), ("All Files", "*.*")],
            initialfile=f"recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
        )

        if filename:
            try:
                # Calculate recording duration
                SAMPLE_RATE = 16000
                SAMPLE_WIDTH = 2  # 16-bit = 2 bytes
                audio_data = b''.join(self.audio_frames)
                audio_duration = len(audio_data) / (SAMPLE_RATE * SAMPLE_WIDTH)  # in seconds

                # Save as WAV
                with wave.open(filename, 'wb') as wf:
                    wf.setnchannels(1)  # Mono
                    wf.setsampwidth(SAMPLE_WIDTH)  # 16-bit
                    wf.setframerate(SAMPLE_RATE)  # 16kHz
                    wf.writeframes(audio_data)

                # Also save transcription if available
                transcription_text = self.record_text.get(1.0, tk.END).strip()
                if transcription_text:
                    txt_filename = filename.rsplit('.', 1)[0] + "_transcription.txt"
                    with open(txt_filename, 'w', encoding='utf-8') as f:
                        f.write(transcription_text)

                    # Add to history with audio file
                    recording_duration = time.time() - self.recording_start_time if self.recording_start_time else audio_duration

                    # Get language from record settings
                    lang_name = self.record_lang_var.get()
                    lang_code = self.languages.get(lang_name, "auto")

                    self.add_to_history(
                        filename=os.path.basename(filename),
                        text=transcription_text,
                        audio_duration=audio_duration,
                        transcription_time=recording_duration,
                        model_size=self.record_model_var.get(),
                        language=lang_code,
                        audio_file=filename  # Store the full path to the audio file
                    )

                    messagebox.showinfo("Saved", f"Recording and transcription saved!\n\nAudio: {os.path.basename(filename)}\nText: {os.path.basename(txt_filename)}\n\nAdded to history.")
                else:
                    messagebox.showinfo("Saved", f"Recording saved to {os.path.basename(filename)}")

            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save recording: {str(e)}")


def main():
    root = tk.Tk()
    app = TranscriptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
