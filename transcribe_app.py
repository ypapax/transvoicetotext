#!/usr/bin/env python3
"""
Voice Transcription Desktop App
Offline voice-to-text using OpenAI's Whisper
"""

import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
import threading
import os
from faster_whisper import WhisperModel
from pathlib import Path


class TranscriptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Transcription - Offline")
        self.root.geometry("800x600")

        # Variables
        self.selected_file = None
        self.model = None
        self.is_transcribing = False

        # Setup UI
        self.setup_ui()

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # Title
        title_label = ttk.Label(
            main_frame,
            text="🎤 Voice Transcription",
            font=('Helvetica', 24, 'bold')
        )
        title_label.grid(row=0, column=0, pady=(0, 20))

        # File selection frame
        file_frame = ttk.LabelFrame(main_frame, text="Audio File", padding="10")
        file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(0, weight=1)

        self.file_label = ttk.Label(file_frame, text="No file selected")
        self.file_label.grid(row=0, column=0, sticky=tk.W, padx=5)

        select_btn = ttk.Button(file_frame, text="Choose Audio File", command=self.select_file)
        select_btn.grid(row=0, column=1, padx=5)

        # Settings frame
        settings_frame = ttk.LabelFrame(main_frame, text="Settings", padding="10")
        settings_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Model selection
        ttk.Label(settings_frame, text="Model Size:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.model_var = tk.StringVar(value="medium")
        model_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.model_var,
            values=["tiny", "base", "small", "medium", "large"],
            state="readonly",
            width=30
        )
        model_combo.grid(row=0, column=1, sticky=tk.W, padx=5)

        # Add model descriptions
        model_descriptions = {
            "tiny": "Tiny (~40MB) - Fastest, lowest accuracy",
            "base": "Base (~75MB) - Fast, good for English",
            "small": "Small (~150MB) - Good accuracy",
            "medium": "Medium (~1.5GB) - Best for Russian (RECOMMENDED)",
            "large": "Large (~3GB) - May not improve accuracy"
        }
        model_combo.set("medium")

        # Language selection
        ttk.Label(settings_frame, text="Language:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=(5, 0))
        self.lang_var = tk.StringVar(value="auto")
        lang_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.lang_var,
            values=["auto", "en", "ru"],
            state="readonly",
            width=30
        )
        lang_combo.grid(row=1, column=1, sticky=tk.W, padx=5, pady=(5, 0))

        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, pady=(0, 10))

        self.transcribe_btn = ttk.Button(
            button_frame,
            text="Start Transcription",
            command=self.start_transcription,
            state=tk.DISABLED
        )
        self.transcribe_btn.grid(row=0, column=0, padx=5)

        # Progress
        self.progress_var = tk.StringVar(value="")
        self.progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=4, column=0, sticky=tk.W, pady=(0, 5))

        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Results frame
        results_frame = ttk.LabelFrame(main_frame, text="Transcription Result", padding="10")
        results_frame.grid(row=6, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)

        # Action buttons for results
        result_buttons = ttk.Frame(results_frame)
        result_buttons.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))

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
            height=15,
            font=('Helvetica', 12)
        )
        self.result_text.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Info label
        info_label = ttk.Label(
            main_frame,
            text="Offline transcription using OpenAI's Whisper • 99+ languages supported",
            font=('Helvetica', 9),
            foreground='gray'
        )
        info_label.grid(row=7, column=0, pady=(5, 0))

    def select_file(self):
        filename = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio Files", "*.mp3 *.wav *.m4a *.ogg *.flac *.aac *.wma *.mp4 *.avi *.mkv"),
                ("All Files", "*.*")
            ]
        )
        if filename:
            self.selected_file = filename
            self.file_label.config(text=os.path.basename(filename))
            self.transcribe_btn.config(state=tk.NORMAL)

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

        thread = threading.Thread(target=self.transcribe)
        thread.daemon = True
        thread.start()

    def transcribe(self):
        try:
            model_size = self.model_var.get()
            language = self.lang_var.get() if self.lang_var.get() != "auto" else None

            # Update progress
            self.progress_var.set(f"Loading Whisper {model_size} model...")
            self.progress_bar.start()

            # Load model with faster-whisper (uses CTranslate2 for speed)
            # device="cpu" works on all Macs, "cuda" for NVIDIA GPUs
            self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

            # Update progress
            self.progress_var.set("Transcribing audio... This may take a few minutes.")

            # Transcribe
            segments, info = self.model.transcribe(
                self.selected_file,
                language=language,
                beam_size=5
            )

            # Collect all segments
            full_text = " ".join([segment.text for segment in segments])

            # Display results
            self.root.after(0, self.display_result, full_text)

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.root.after(0, self.show_error, error_msg)
        finally:
            self.root.after(0, self.transcription_complete)

    def display_result(self, text):
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(1.0, text)
        self.copy_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        self.progress_var.set("Transcription complete!")

    def show_error(self, error_msg):
        self.progress_var.set(error_msg)
        messagebox.showerror("Transcription Error", error_msg)

    def transcription_complete(self):
        self.progress_bar.stop()
        self.is_transcribing = False
        self.transcribe_btn.config(state=tk.NORMAL)

    def copy_to_clipboard(self):
        text = self.result_text.get(1.0, tk.END).strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("Copied", "Text copied to clipboard!")

    def save_to_file(self):
        text = self.result_text.get(1.0, tk.END).strip()
        if not text:
            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=f"{Path(self.selected_file).stem}_transcription.txt"
        )

        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(text)
                messagebox.showinfo("Saved", f"Transcription saved to {os.path.basename(filename)}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file: {str(e)}")


def main():
    root = tk.Tk()
    app = TranscriptionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
