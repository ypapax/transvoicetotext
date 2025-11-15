#!/usr/bin/env python3
"""
License and Install Date Manager
Handles grandfather clause verification with cryptographic protection
"""

import json
import hashlib
import hmac
from pathlib import Path
from datetime import datetime
import uuid
import subprocess


class LicenseManager:
    """Manages license validation and grandfather clause"""

    def __init__(self):
        self.config_dir = Path.home() / ".transcribe_app"
        self.config_dir.mkdir(exist_ok=True)

        self.install_file = self.config_dir / "install.json"
        self.license_file = self.config_dir / "license.key"

        # Secret key for signing (embedded in app)
        # In production, this would be different for each build
        # For now, use a constant (you'll change this later)
        self.SECRET_KEY = "voice_transcribe_secret_2024_v1"

        # Grandfather cutoff date (everyone before this = free forever)
        self.GRANDFATHER_DATE = datetime(2024, 12, 1)

    def get_machine_id(self):
        """Get unique machine identifier"""
        try:
            # Get hardware UUID (unique per Mac)
            result = subprocess.run(
                ['ioreg', '-rd1', '-c', 'IOPlatformExpertDevice'],
                capture_output=True,
                text=True
            )

            # Extract UUID
            for line in result.stdout.split('\n'):
                if 'IOPlatformUUID' in line:
                    uuid_str = line.split('"')[3]
                    return uuid_str

            # Fallback to network MAC address
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> i) & 0xff)
                           for i in range(0, 48, 8)][::-1])
            return mac

        except Exception as e:
            print(f"Warning: Could not get machine ID: {e}")
            # Fallback to a generated UUID (stored locally)
            fallback_file = self.config_dir / "machine_id.txt"
            if fallback_file.exists():
                return fallback_file.read_text().strip()
            else:
                fallback_id = str(uuid.uuid4())
                fallback_file.write_text(fallback_id)
                return fallback_id

    def sign_data(self, data: str) -> str:
        """Create cryptographic signature for data"""
        signature = hmac.new(
            self.SECRET_KEY.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature

    def verify_signature(self, data: str, signature: str) -> bool:
        """Verify cryptographic signature"""
        expected_signature = self.sign_data(data)
        return hmac.compare_digest(expected_signature, signature)

    def record_install(self) -> bool:
        """Record first install date with cryptographic protection"""

        # If already recorded, don't overwrite
        if self.install_file.exists():
            return False

        # Get current date and machine ID
        install_date = datetime.now().isoformat()
        machine_id = self.get_machine_id()

        # Create data to sign
        data_to_sign = f"{install_date}|{machine_id}"

        # Sign it
        signature = self.sign_data(data_to_sign)

        # Save
        install_data = {
            "install_date": install_date,
            "machine_id": machine_id,
            "signature": signature,
            "version": "1.0"
        }

        with open(self.install_file, 'w') as f:
            json.dump(install_data, f, indent=2)

        print(f"✅ Install date recorded and signed: {install_date}")
        return True

    def verify_install_date(self) -> tuple[bool, datetime | None]:
        """
        Verify install date is authentic

        Returns:
            (is_valid, install_date)
        """

        if not self.install_file.exists():
            return (False, None)

        try:
            with open(self.install_file, 'r') as f:
                install_data = json.load(f)

            install_date_str = install_data["install_date"]
            stored_machine_id = install_data["machine_id"]
            stored_signature = install_data["signature"]

            # Check signature
            data_to_verify = f"{install_date_str}|{stored_machine_id}"

            if not self.verify_signature(data_to_verify, stored_signature):
                print("⚠️  Install date signature invalid - may be tampered")
                return (False, None)

            # Check machine ID matches
            current_machine_id = self.get_machine_id()
            if stored_machine_id != current_machine_id:
                print("⚠️  Machine ID mismatch - file copied from another computer?")
                return (False, None)

            # Parse date
            install_date = datetime.fromisoformat(install_date_str)

            return (True, install_date)

        except Exception as e:
            print(f"⚠️  Error verifying install date: {e}")
            return (False, None)

    def is_grandfather(self) -> bool:
        """Check if user qualifies for grandfather clause (free forever)"""

        is_valid, install_date = self.verify_install_date()

        if not is_valid or install_date is None:
            return False

        # If installed before cutoff date = grandfather!
        if install_date < self.GRANDFATHER_DATE:
            return True

        return False

    def has_license(self) -> bool:
        """Check if user has valid Pro license"""

        if not self.license_file.exists():
            return False

        try:
            with open(self.license_file, 'r') as f:
                license_key = f.read().strip()

            # Validate license key
            return self.validate_license_key(license_key)

        except Exception as e:
            print(f"Error reading license: {e}")
            return False

    def validate_license_key(self, license_key: str) -> bool:
        """
        Validate license key format and signature

        Format: INSTALL_DATE:MACHINE_ID:SIGNATURE
        """

        try:
            parts = license_key.split(":")
            if len(parts) != 3:
                return False

            license_date, machine_id, signature = parts

            # Verify signature
            data = f"{license_date}|{machine_id}"
            if not self.verify_signature(data, signature):
                return False

            # Verify machine ID matches
            current_machine_id = self.get_machine_id()
            if machine_id != current_machine_id:
                print("⚠️  License key is for different machine")
                return False

            return True

        except Exception as e:
            print(f"License validation error: {e}")
            return False

    def save_license(self, license_key: str) -> bool:
        """Save license key to file"""

        if not self.validate_license_key(license_key):
            return False

        with open(self.license_file, 'w') as f:
            f.write(license_key)

        return True

    def get_access_level(self) -> str:
        """
        Get user's access level

        Returns:
            'grandfather' - Early adopter, free forever
            'pro' - Paid Pro license
            'free' - Free tier
        """

        # Check grandfather first
        if self.is_grandfather():
            return 'grandfather'

        # Check Pro license
        if self.has_license():
            return 'pro'

        # Default: free tier
        return 'free'

    def get_status_message(self) -> str:
        """Get user-friendly status message"""

        access_level = self.get_access_level()

        if access_level == 'grandfather':
            is_valid, install_date = self.verify_install_date()
            if is_valid:
                date_str = install_date.strftime("%B %d, %Y")
                return f"Early Adopter (since {date_str}) ⭐"
            return "Early Adopter ⭐"

        elif access_level == 'pro':
            return "Pro ✨"

        else:
            return "Free"


# Example usage and testing
if __name__ == "__main__":
    lm = LicenseManager()

    # Record install (only first time)
    lm.record_install()

    # Check status
    print(f"\nAccess level: {lm.get_access_level()}")
    print(f"Status: {lm.get_status_message()}")

    # Verify install date
    is_valid, install_date = lm.verify_install_date()
    if is_valid:
        print(f"Install date verified: {install_date}")
        print(f"Is grandfather: {lm.is_grandfather()}")

    # Show machine ID
    print(f"\nMachine ID: {lm.get_machine_id()}")
