"""
Hotkey Settings Window
Provides UI for users to customize their hotkey combination
"""

import rumps
from pynput import keyboard
import threading


class HotkeySettingsWindow:
    def __init__(self, settings_manager, on_hotkey_changed):
        self.settings_manager = settings_manager
        self.on_hotkey_changed = on_hotkey_changed
        self.recording = False
        self.current_keys = set()
        self.listener = None

    def show_settings(self):
        """Show settings dialog"""
        current_hotkey = self.settings_manager.get_hotkey_display()

        rumps.alert(
            title="Hotkey Settings",
            message=f"Current hotkey: {current_hotkey}\n\n"
                    "Click 'Change Hotkey' to record a new key combination.\n"
                    "Then press your desired hotkey combination.",
            ok="Change Hotkey",
            cancel="Cancel"
        )

        # If user clicked "Change Hotkey"
        self.start_recording()

    def start_recording(self):
        """Start recording new hotkey"""
        if self.recording:
            return

        self.recording = True
        self.current_keys = set()

        rumps.notification(
            title="Recording Hotkey",
            subtitle="Press your desired key combination now",
            message="Press and hold all keys together, then release"
        )

        # Start keyboard listener
        def on_press(key):
            if self.recording:
                try:
                    # Add key to current combination
                    if hasattr(key, 'char') and key.char:
                        self.current_keys.add(key.char)
                    else:
                        # Special keys
                        key_name = str(key).replace('Key.', '')
                        self.current_keys.add(key_name)
                except Exception as e:
                    print(f"Error recording key: {e}")

        def on_release(key):
            if self.recording and len(self.current_keys) > 0:
                # Stop recording after first release
                self.stop_recording()
                return False  # Stop listener

        self.listener = keyboard.Listener(on_press=on_press, on_release=on_release)
        self.listener.start()

        # Timeout after 10 seconds
        threading.Timer(10.0, self.cancel_recording).start()

    def stop_recording(self):
        """Stop recording and save new hotkey"""
        if not self.recording:
            return

        self.recording = False

        if self.listener:
            self.listener.stop()

        if len(self.current_keys) == 0:
            rumps.alert("No keys recorded", "Please try again")
            return

        # Convert recorded keys to pynput format
        hotkey_parts = []
        display_parts = []

        # Map of special keys
        modifier_map = {
            'ctrl': ('<ctrl>', 'Ctrl'),
            'cmd': ('<cmd>', '⌘'),
            'command': ('<cmd>', '⌘'),
            'alt': ('<alt>', 'Option'),
            'option': ('<alt>', 'Option'),
            'shift': ('<shift>', 'Shift'),
            'ctrl_l': ('<ctrl>', 'Ctrl'),
            'ctrl_r': ('<ctrl>', 'Ctrl'),
            'cmd_l': ('<cmd>', '⌘'),
            'cmd_r': ('<cmd>', '⌘'),
            'alt_l': ('<alt>', 'Option'),
            'alt_r': ('<alt>', 'Option'),
            'shift_l': ('<shift>', 'Shift'),
            'shift_r': ('<shift>', 'Shift'),
        }

        special_key_map = {
            'right': ('<right>', '→'),
            'left': ('<left>', '←'),
            'up': ('<up>', '↑'),
            'down': ('<down>', '↓'),
            'space': ('<space>', 'Space'),
            'enter': ('<enter>', 'Enter'),
            'return': ('<enter>', 'Return'),
            'tab': ('<tab>', 'Tab'),
            'esc': ('<esc>', 'Esc'),
            'escape': ('<esc>', 'Esc'),
        }

        modifiers_used = set()
        regular_keys = []

        for key in self.current_keys:
            key_lower = key.lower()

            if key_lower in modifier_map:
                pynput_key, display_key = modifier_map[key_lower]
                if pynput_key not in modifiers_used:
                    modifiers_used.add(pynput_key)
                    hotkey_parts.append(pynput_key)
                    display_parts.append(display_key)
            elif key_lower in special_key_map:
                pynput_key, display_key = special_key_map[key_lower]
                regular_keys.append((pynput_key, display_key))
            elif len(key) == 1:
                # Single character key
                if key.lower() == key:
                    regular_keys.append((key, key.upper()))
                else:
                    regular_keys.append((key.lower(), key.upper()))

        # Add regular keys to the combination
        for pynput_key, display_key in regular_keys:
            hotkey_parts.append(pynput_key)
            display_parts.append(display_key)

        if len(hotkey_parts) == 0:
            rumps.alert("Invalid hotkey", "Please use at least one modifier key")
            return

        # Build hotkey strings
        hotkey_string = '+'.join(hotkey_parts)
        display_string = '+'.join(display_parts)

        # Confirm with user
        response = rumps.alert(
            title="Confirm Hotkey",
            message=f"New hotkey: {display_string}\n\nDo you want to save this?",
            ok="Save",
            cancel="Cancel"
        )

        if response == 1:  # OK clicked
            # Save settings
            if self.settings_manager.set_hotkey(hotkey_string, display_string):
                rumps.notification(
                    title="Hotkey Saved",
                    subtitle=f"New hotkey: {display_string}",
                    message="Restart the app for changes to take effect"
                )

                # Notify parent to reload hotkey
                if self.on_hotkey_changed:
                    self.on_hotkey_changed()
            else:
                rumps.alert("Error", "Failed to save hotkey settings")

    def cancel_recording(self):
        """Cancel hotkey recording (timeout)"""
        if self.recording:
            self.recording = False
            if self.listener:
                self.listener.stop()
            rumps.alert("Timeout", "Hotkey recording timed out")
