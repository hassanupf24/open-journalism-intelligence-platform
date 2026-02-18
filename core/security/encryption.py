"""Encryption utilities using cryptography library."""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import hashlib
import os


def generate_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    """Generate encryption key from password."""
    salt = salt or os.urandom(16)
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=480000)
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt


def encrypt_data(data: bytes, key: bytes) -> bytes:
    """Encrypt data with Fernet symmetric encryption."""
    f = Fernet(key)
    return f.encrypt(data)


def decrypt_data(encrypted_data: bytes, key: bytes) -> bytes:
    """Decrypt Fernet-encrypted data."""
    f = Fernet(key)
    return f.decrypt(encrypted_data)


def hash_data(data: bytes, algorithm: str = "sha256") -> str:
    """Hash data with specified algorithm."""
    if algorithm == "sha256":
        return hashlib.sha256(data).hexdigest()
    elif algorithm == "sha512":
        return hashlib.sha512(data).hexdigest()
    elif algorithm == "blake2b":
        return hashlib.blake2b(data).hexdigest()
    raise ValueError(f"Unknown algorithm: {algorithm}")
