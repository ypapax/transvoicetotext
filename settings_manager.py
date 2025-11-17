"""
Settings Manager for Voice Transcription App
Handles user preferences including custom hotkey configuration
"""

import os
import json
from pathlib import Path


class SettingsManager:
    def __init__(self):
        # Store settings in user's home directory
        self.settings_dir = Path.home() / '.voice_transcribe'
        self.settings_file = self.settings_dir / 'settings.json'

        # Default settings
        self.default_settings = {
            'hotkey': '<alt>+<right>',  # Default: Option+→
            'hotkey_display': 'Option+→'
        }

        # Ensure settings directory exists
        self.settings_dir.mkdir(exist_ok=True)

        # Load or create settings
        self.settings = self.load_settings()

    def load_settings(self):
        """Load settings from file, or create default if not exists"""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    return {**self.default_settings, **settings}
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self.default_settings.copy()
        else:
            # Create default settings file
            self.save_settings(self.default_settings)
            return self.default_settings.copy()

    def save_settings(self, settings=None):
        """Save settings to file"""
        if settings is None:
            settings = self.settings

        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=2)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False

    def get_hotkey(self):
        """Get the configured hotkey string (pynput format)"""
        return self.settings.get('hotkey', self.default_settings['hotkey'])

    def get_hotkey_display(self):
        """Get the hotkey display string (user-friendly format)"""
        return self.settings.get('hotkey_display', self.default_settings['hotkey_display'])

    def set_hotkey(self, hotkey, display_name):
        """Set custom hotkey"""
        self.settings['hotkey'] = hotkey
        self.settings['hotkey_display'] = display_name
        return self.save_settings()

    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self.settings = self.default_settings.copy()
        return self.save_settings()
