"""Local single-profile authentication helpers for the Streamlit demo app.

This is device-local authentication, not a multi-user identity provider.
For public deployments, place the app behind an identity-aware gateway.
"""
from __future__ import annotations
import base64
import hashlib
import hmac
import json
import secrets
from pathlib import Path


def hash_password(password: str, salt: bytes | None = None):
    if not isinstance(password, str) or len(password) < 1:
        raise ValueError("Password must not be empty")
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return base64.b64encode(salt).decode(), base64.b64encode(digest).decode()


def verify_password(password: str, salt_b64: str, digest_b64: str):
    try:
        salt = base64.b64decode(salt_b64, validate=True)
        expected = base64.b64decode(digest_b64, validate=True)
    except (ValueError, TypeError):
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return hmac.compare_digest(actual, expected)


def save_auth_profile(profile_data, path):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(profile_data, indent=2), encoding="utf-8")
    try:
        target.chmod(0o600)
    except OSError:
        pass


def load_auth_profile(path):
    target = Path(path)
    if not target.exists():
        return None
    try:
        profile = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(profile, dict):
            return None
        # One-time migration away from legacy plaintext local profiles.
        if profile.get("password"):
            salt, digest = hash_password(profile.pop("password"))
            profile["password_salt"], profile["password_hash"] = salt, digest
            save_auth_profile(profile, target)
        return profile
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return None


def clear_auth_profile(path):
    try:
        Path(path).unlink(missing_ok=True)
    except OSError:
        pass


def get_user_initials(name_or_email):
    if not name_or_email:
        return "CL"
    parts = str(name_or_email).strip().split()
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    name = parts[0].split("@")[0]
    return name[:2].upper() if len(name) >= 2 else (name + "X")[:2].upper()
