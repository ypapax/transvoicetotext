"""
Setup script for building standalone Mac app
"""
from setuptools import setup

APP = ['transcribe_app.py']
DATA_FILES = []
OPTIONS = {
    'argv_emulation': False,
    'iconfile': None,  # Add icon file path here if you have one
    'plist': {
        'CFBundleName': 'Voice Transcription',
        'CFBundleDisplayName': 'Voice Transcription',
        'CFBundleGetInfoString': 'Offline Voice-to-Text Transcription',
        'CFBundleIdentifier': 'com.yourcompany.voicetranscription',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHumanReadableCopyright': 'Copyright © 2025. All rights reserved.'
    },
    'packages': ['whisper', 'torch', 'torchaudio', 'ffmpeg'],
    'includes': ['tkinter'],
}

setup(
    app=APP,
    name='Voice Transcription',
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
