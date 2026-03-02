"""
Setup script for building standalone Mac menubar app
"""
from setuptools import setup

APP = ['menubar_transcribe.py']
DATA_FILES = [('', ['mic_icon.png'])]
OPTIONS = {
    'argv_emulation': False,
    'iconfile': 'mic_icon.png',
    'plist': {
        'CFBundleName': 'Voice Transcription',
        'CFBundleDisplayName': 'Voice Transcription',
        'CFBundleGetInfoString': 'Offline Voice-to-Text Transcription',
        'CFBundleIdentifier': 'com.voicetranscription.menubar',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2025. All rights reserved.',
        'LSUIElement': True,  # This makes it a menubar-only app (no Dock icon)
    },
    'packages': ['rumps', 'faster_whisper', 'numpy', 'pyaudio', 'pyperclip', 'pyautogui', 'pynput', 'setproctitle', 'PIL'],
    'includes': ['AppKit', 'Foundation'],
}

setup(
    app=APP,
    name='Voice Transcription',
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
